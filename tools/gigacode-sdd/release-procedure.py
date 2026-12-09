"""SDD procedure adapter for the verified start of a release actualization."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys


RELEASE = re.compile(r'[A-Z][A-Z0-9_]*-[1-9][0-9]*')
RUN_ID = re.compile(r'[0-9]{8}T[0-9]{6}Z-[a-f0-9]{8}')
PROTOCOL = 'direct-tracker-v1'
ROOT = Path.cwd().resolve()
STATE = Path(os.environ.get('ANALYST_HARNESS_STATE_ROOT') or ROOT/'.workspace-state').expanduser().resolve()


def blocked(message):
    return {'status': 'blocked', 'message': message}


def transition(status, message, following, cursor=None):
    return {'status': status, 'message': message, 'next': following, 'cursor': cursor}


def tracker(*args):
    script = ROOT/'scripts/trackerctl.py'
    if not script.is_file():
        raise ValueError(f'Не найдена штатная команда {script}.')
    result = subprocess.run(
        [sys.executable, '-E', '-s', '-B', '-X', 'utf8', str(script), *args],
        env={**os.environ, 'ANALYST_HARNESS_STATE_ROOT': str(STATE)}, cwd=ROOT,
        stdin=subprocess.DEVNULL, capture_output=True, encoding='utf-8', timeout=45,
    )
    try:
        report = json.loads(result.stdout)
    except ValueError:
        report = {}
    if not isinstance(report, dict):
        report = {}
    if report.get('status') == 'error' or not report:
        detail = report.get('error') or result.stderr.strip() or 'Ожидался JSON-отчёт.'
        raise ValueError(f'trackerctl {args[0]}, код {result.returncode}. {str(detail)[:1600]}')
    return result.returncode, report


def config_reply(code, report):
    if (code == 0 and report.get('status') == 'tracker-config-ready'
            and report.get('must_stop') is False and report.get('gaps') == []):
        return None
    question = report.get('next_question')
    gaps = report.get('gaps')
    if (code == 3 and report.get('must_stop') is True and isinstance(question, str)
            and report.get('response_contract') == {
                'type': 'exact-single-question', 'text': question, 'additional_text_forbidden': True}
            and isinstance(gaps, list) and gaps):
        return transition('question', question, 'save-config', {'gap': gaps[0]})
    raise ValueError(f'Не подтверждён результат проверки конфигурации, код {code}.')


def config_status():
    return config_reply(*tracker('config-status'))


def save_config_args(gap, answer):
    # Configuration values are data, never arguments supplied by a model or the shell.
    if gap == 'setup_complete':
        if answer.strip().casefold() == 'да':
            return ('complete-config',)
        raise ValueError('Базовая настройка не подтверждена. Для подтверждения ответьте «да».')
    values = [part.strip() for part in re.split(r'[,\n]', answer) if part.strip()]
    if any(value.startswith('-') or any(ord(char) < 32 for char in value) for value in values):
        raise ValueError('Укажите значения через запятую или по одному в строке.')
    if gap == 'projects.sbertrek' and values and all(re.fullmatch(r'[A-Z][A-Z0-9_]*', p) for p in values):
        return ('set-projects', '--provider', 'sbertrek', *values)
    if gap == 'development_issue_types' and values:
        return ('set-issue-types', *values)
    if gap in ('status_rules.sbertrek.completed', 'status_rules.sbertrek.excluded') and values:
        kind = gap.rsplit('.', 1)[1]
        selected = ('--none',) if values == ['нет'] else tuple(values)
        return ('set-statuses', '--provider', 'sbertrek', '--kind', kind, *selected)
    raise ValueError('Ответ не соответствует текущему пункту настройки SberTrack.')


def configure(request):
    if request['method'] == 'reconcile':
        # Check the config on disk first. Running trackerctl here could migrate it.
        config = json.loads((STATE/'tracker-config.json').read_text(encoding='utf-8'))
        if config.get('schema_version') != 5:
            if request['operation'] == 'config':
                return {'status': 'retry', 'message': 'Ещё требуется штатная проверка конфигурации.'}
            return blocked('Версия конфигурации изменилась. Проверьте настройку SberTrack.')
    reply = config_status()
    if request['operation'] == 'save-config' and reply and reply['cursor'] == request['cursor']:
        if request['method'] == 'reconcile':
            return {'status': 'retry', 'message': 'Ответ ещё не закрывает текущий пункт настройки.'}
        try:
            args = save_config_args(request['cursor']['gap'], request['answer'] or '')
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return reply
        reply = config_reply(*tracker(*args))
    return reply or transition('advance', 'Конфигурация SberTrack готова.', 'scope')


def scope_args(release):
    return ('--scope-kind', 'release', '--scope-provider', 'sbertrek', '--scope-id', release,
            '--intent', 'update-planning')


def same_scope(scope, release):
    return (isinstance(scope, dict) and scope.get('kind') == 'release' and scope.get('provider') == 'sbertrek'
            and scope.get('ids') == [release] and scope.get('intent') == 'update-planning'
            and not scope.get('include_history') and not scope.get('epic_ids')
            and scope.get('tracker_mode', 'single') == 'single')


def confirmed_run(report, release, *, started=False):
    run_id = report.get('run_id')
    if (report.get('protocol') != PROTOCOL or not isinstance(run_id, str) or not RUN_ID.fullmatch(run_id)
            or not same_scope(report.get('scope'), release)):
        raise ValueError('Отчёт trackerctl относится к другой области или не подтверждает запуск.')
    path = STATE/'tracker-runs'/run_id/'run.json'
    run = json.loads(path.read_text(encoding='utf-8'))
    if (run.get('run_id') != run_id or run.get('protocol') != PROTOCOL
            or run.get('collection_mode') != 'adaptive' or not same_scope(run.get('scope'), release)):
        raise ValueError('Сохранённый запуск не подтверждает адаптивную актуализацию выбранного релиза.')
    next_action = report.get('next_action')
    if (report.get('application_state') or {}).get('state') == 'paused':
        raise ValueError(f'Применение запуска {run_id} поставлено на паузу. Для продолжения нужно решение аналитика.')
    if not isinstance(next_action, dict) or not isinstance(next_action.get('type'), str) or next_action['type'] == 'stop':
        raise ValueError(f'У запуска {run_id} нет подтверждённого действия для продолжения.')
    marker_path = STATE/'tracker-active-run.json'
    if started or next_action['type'] == 'collect-tracker-data':
        marker = json.loads(marker_path.read_text(encoding='utf-8')) if marker_path.exists() else {}
        if marker.get('run_id') != run_id:
            raise ValueError(f'Активный маркер не подтверждает запуск {run_id}.')
    if started and next_action['type'] != 'collect-tracker-data':
        raise ValueError(f'Новый запуск {run_id} не вернул collect-tracker-data.')
    verb = 'Подготовлен запуск' if started else 'Найден сохранённый запуск'
    return {'status': 'complete', 'message':
            f'{verb} {run_id} для {release} (update-planning).\n'
            f'run.json: {path}\nСледующее действие: {next_action["type"]}.\n'
            'Продолжите актуализацию в GigaCode с этим run_id по trackerctl resume.'}


def route(request):
    operation = request['operation']
    cursor = request['cursor']
    answer = (request.get('answer') or '').strip()
    if operation in ('config', 'save-config'):
        return configure(request)
    if operation == 'scope':
        return transition('question', 'Какой точный ключ релиза SberTrack нужно актуализировать?', 'resume')
    if operation == 'resume':
        release = answer.upper()
        if not RELEASE.fullmatch(release):
            return transition('question', 'Укажите точный ключ релиза SberTrack в формате PROJECT-123.', 'resume')
    else:
        release = cursor['release']

    # A completed config-status can be followed by an external change of settings.
    # Check the schema without invoking a migration from a read operation.
    config = json.loads((STATE/'tracker-config.json').read_text(encoding='utf-8'))
    if config.get('schema_version') != 5:
        return blocked('Изменилась версия настройки SberTrack. Выполните штатную проверку config-status.')
    extra = ()
    if operation == 'choose-run':
        if answer not in cursor['candidates']:
            return transition('question', 'Укажите один из предложенных run_id: ' + ', '.join(cursor['candidates']),
                              'choose-run', cursor)
        extra = ('--run-id', answer)
    code, report = tracker('resume', *scope_args(release), *extra)
    if code == 3:
        return config_reply(code, report)
    if code == 0:
        return confirmed_run(report, release)
    if code == 2 and report.get('status') == 'tracker-resume-ambiguous':
        candidates = [item['run_id'] for item in report.get('candidates', []) if RUN_ID.fullmatch(item['run_id'])]
        if not 2 <= len(candidates) <= 50:
            return blocked('Не удалось получить список кандидатов для выбора запуска.')
        return transition('question', f'Какой запуск для {release} продолжить? ' + ', '.join(candidates),
                          'choose-run', {'release': release, 'candidates': candidates})
    if code == 2 and report.get('status') == 'tracker-resume-not-found':
        if operation == 'choose-run':
            return blocked('Выбранный запуск больше недоступен для продолжения.')
        if operation == 'begin' and request['method'] == 'execute':
            code, report = tracker('begin', '--adaptive', *scope_args(release), '--label', release,
                                   '--scope-source', f'{request["assignment"]["description"]}\nОтвет аналитика: {cursor["quote"]}')
            if code == 3:
                return config_reply(code, report)
            if code != 0:
                return blocked(f'trackerctl begin, код {code}. {report.get("status")}')
            return confirmed_run(report, release, started=True)
        if operation == 'begin':
            if (STATE/'tracker-active-run.json').exists():
                return blocked('Результат begin не подтверждён. Проверьте существующий активный запуск SberTrack.')
            return {'status': 'retry', 'message': 'Подходящий запуск и активный маркер отсутствуют.'}
        archived = len(report.get('archived', []))
        return transition('advance', f'Незавершённый запуск для {release} не найден. Архивных: {archived}.',
                          'begin', {'release': release, 'quote': answer})
    return blocked(f'trackerctl resume, код {code}. {report.get("status")}')


def main():
    try:
        request = json.load(sys.stdin)
        brief = request['assignment']
        if any(brief.get(field) for field in ('criteria', 'constraints', 'references', 'attachments')):
            result = blocked('Для подготовки запуска отправьте отдельное поручение с фразой процедуры.')
        else:
            result = route(request)
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
        result = blocked(str(exc)[:3500])
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
