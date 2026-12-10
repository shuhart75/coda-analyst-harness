"""The harness adapter pins executable code and never mutates saved runs."""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
ADAPTER_ROOT = ROOT / 'tools' / 'sdd-adapter'


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, ADAPTER_ROOT / filename)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


adapter = module('sdd_adapter_under_test', 'adapter.py')
with patch.dict(sys.modules, {'adapter': adapter}):
    installer = module('sdd_installer_under_test', 'install.py')


class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='sdd adapter test ')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.source = self.root / 'source repo'
        self.source.mkdir()
        self.git('init', '-q', '-b', 'main')
        self.git('config', 'core.autocrlf', 'false')
        (self.source / '.gitignore').write_text('__pycache__/\nignored-*\n', encoding='utf-8')
        (self.source / 'bootstrap.py').write_text(
            'import json, os, sys\n'
            'print(json.dumps({"args":sys.argv[1:],"cwd":os.getcwd(),'
            '"harness":os.environ.get("SDD_HARNESS_ROOT")}))\n', encoding='utf-8')
        self.git('add', '.gitignore', 'bootstrap.py')
        self.git('-c', 'user.name=SDD Test', '-c', 'user.email=sdd-test@example.invalid',
                 'commit', '-qm', 'fixture')
        self.commit = self.git('rev-parse', 'HEAD')
        self.lock = self.root / 'runtime-lock.json'
        self.lock.write_text(json.dumps({'schema': 1, 'repository': str(self.source),
                                         'commit': self.commit}), encoding='utf-8')
        self.cache = self.root / 'user cache'
        environment = dict(os.environ)
        environment.pop('SDD_ORCHESTRATOR_HOME', None)
        environment['SDD_ORCHESTRATOR_CACHE'] = str(self.cache)
        self.env = patch.dict(os.environ, environment, clear=True)
        self.env.start()
        self.addCleanup(self.env.stop)

    def git(self, *args):
        result = subprocess.run(['git', '-C', str(self.source), *args], capture_output=True,
                                text=True, encoding='utf-8', timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def install(self):
        return installer.install(source=self.source, destination_root=self.cache, lock_path=self.lock)

    def test_missing_runtime_explains_explicit_install_without_creating_run_data(self):
        with self.assertRaisesRegex(adapter.AdapterError, 'install.py'):
            adapter.resolve_runtime(self.lock)
        self.assertFalse(self.cache.exists())

    def test_missing_runtime_quotes_python_path_with_spaces(self):
        with patch.object(adapter.sys, 'executable', '/Python installation/python3'):
            with self.assertRaises(adapter.AdapterError) as caught:
                adapter.resolve_runtime(self.lock)
        self.assertIn("'/Python installation/python3'", str(caught.exception))

    def test_custom_cache_install_explains_launch_setting(self):
        output = io.StringIO()
        with patch.object(installer, 'install', return_value=self.cache/'versions'/self.commit), contextlib.redirect_stdout(output):
            self.assertEqual(installer.main(['--cache-root', str(self.cache)]), 0)
        self.assertIn('SDD_ORCHESTRATOR_CACHE=' + str(self.cache.resolve()), output.getvalue())

    def test_pin_is_required_and_never_falls_back_to_main(self):
        self.lock.write_text(json.dumps({'schema': 1, 'repository': str(self.source), 'commit': '0'*40}))
        with self.assertRaises(adapter.AdapterError):
            installer.install(source=self.source, destination_root=self.cache, lock_path=self.lock)
        self.assertFalse(self.cache.exists())
        for value in ([], None, {'schema': 1, 'repository': str(self.source), 'commit': []}):
            self.lock.write_text(json.dumps(value))
            with self.assertRaises(adapter.AdapterError):
                adapter.load_lock(self.lock)

    def test_install_is_pinned_atomic_and_reusable(self):
        root = self.install()
        self.assertEqual(root, self.cache / 'versions' / self.commit)
        self.assertEqual(adapter.resolve_runtime(self.lock), root)
        with patch.object(installer.subprocess, 'run', wraps=subprocess.run) as execute:
            self.assertEqual(self.install(), root)
            self.assertFalse(any('clone' in call.args[0] for call in execute.call_args_list))
        self.assertEqual(list((self.cache / 'versions').iterdir()), [root])

    def test_install_fetches_committed_code_without_changing_dirty_source(self):
        source = self.source / 'bootstrap.py'
        committed = source.read_text()
        source.write_text('uncommitted and not executable')
        status = self.git('status', '--porcelain')
        installed = self.install()
        self.assertEqual((installed / 'bootstrap.py').read_text(), committed)
        self.assertEqual(source.read_text(), 'uncommitted and not executable')
        self.assertEqual(self.git('status', '--porcelain'), status)

    def test_wrong_revision_and_dirty_runtime_refuse_launch_without_repairing_files(self):
        installed = self.install()
        with patch.dict(os.environ, {'SDD_ORCHESTRATOR_HOME': str(self.source)}):
            wrong = adapter.load_lock(self.lock)
            wrong['commit'] = '1'*40
            with self.assertRaisesRegex(adapter.AdapterError, 'отличается'):
                adapter.validate_runtime(self.source, wrong)
        path = installed / 'bootstrap.py'
        path.write_text('changed')
        with self.assertRaisesRegex(adapter.AdapterError, 'изменены'):
            adapter.resolve_runtime(self.lock)
        with self.assertRaisesRegex(adapter.AdapterError, 'изменены'):
            self.install()
        self.assertEqual(path.read_text(), 'changed')

    def test_index_flags_cannot_hide_changed_executable_bytes(self):
        installed = self.install()
        adapter.git(installed, 'update-index', '--assume-unchanged', 'bootstrap.py')
        (installed / 'bootstrap.py').write_text('tampered behind assume-unchanged')
        self.assertEqual(adapter.git(installed, 'status', '--porcelain', '--untracked-files=no'), '')
        with self.assertRaisesRegex(adapter.AdapterError, 'Содержимое файла'):
            adapter.resolve_runtime(self.lock)

    def test_untracked_modules_cannot_shadow_imports_but_diagnostics_do_not_block(self):
        installed = self.install()
        (installed / 'diagnostics.txt').write_text('ordinary runtime output')
        cache = installed / '__pycache__'
        cache.mkdir()
        (cache / 'bootstrap.cpython-312.pyc').write_bytes(b'untrusted cache, never loaded')
        self.assertEqual(adapter.resolve_runtime(self.lock), installed)
        for name in ('rogue.py', 'ignored-rogue.py', 'rogue.pyc'):
            path = installed / name
            path.write_text('raise SystemExit(91)')
            with self.assertRaisesRegex(adapter.AdapterError, 'Незарегистрированный'):
                adapter.resolve_runtime(self.lock)
            path.unlink()

    def test_launch_preserves_arguments_cwd_exit_and_harness_discovery(self):
        installed = self.install()
        launcher = self.root / 'old launcher.py'
        launcher.write_text('import sys\nsys.path.insert(0, ' + repr(str(ADAPTER_ROOT)) + ')\n'
            'from adapter import main\nraise SystemExit(main("bootstrap.py", lock_path=' + repr(str(self.lock)) + '))\n')
        work = self.root / 'saved work'
        work.mkdir()
        sentinel = work / 'state.json'
        sentinel.write_text('{"saved": true}')
        result = subprocess.run([sys.executable, str(launcher), '--config', 'path with spaces', 'юникод'],
                                cwd=work, capture_output=True, text=True, encoding='utf-8', timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        value = json.loads(result.stdout)
        self.assertEqual(value['args'], ['--config', 'path with spaces', 'юникод'])
        self.assertEqual(Path(value['cwd']).resolve(), work.resolve())
        self.assertEqual(Path(value['harness']).resolve(), ROOT.resolve())
        self.assertEqual(sentinel.read_text(), '{"saved": true}')
        self.assertEqual(adapter.resolve_runtime(self.lock), installed)

    def test_launch_has_no_network_and_replaces_process_with_isolated_python(self):
        installed = self.install()
        with patch.object(adapter.subprocess, 'run', wraps=subprocess.run) as execute, \
                patch.object(adapter, 'launch', return_value=0) as replace:
            self.assertEqual(adapter.main('bootstrap.py', ['--help'], lock_path=self.lock), 0)
        self.assertFalse(any(any(word in call.args[0] for word in ('clone', 'fetch', 'pull'))
                             for call in execute.call_args_list))
        command, env = replace.call_args.args
        self.assertEqual(command[-2:], [str(installed / 'bootstrap.py'), '--help'])
        self.assertIn('-E', command)
        self.assertIn('-B', command)
        self.assertEqual(env['SDD_HARNESS_ROOT'], str(ROOT))
        self.assertEqual(env['PYTHONDONTWRITEBYTECODE'], '1')
        self.assertFalse(Path(env['PYTHONPYCACHEPREFIX']).exists())

    def test_windows_waits_for_controller_cleanup_after_console_interrupt(self):
        with patch.object(adapter.sys, 'platform', 'win32'), patch.object(adapter.subprocess, 'Popen') as create:
            create.return_value.wait.side_effect = [KeyboardInterrupt(), 17]
            self.assertEqual(adapter.launch(['python', 'controller.py'], {}), 17)
            create.return_value.kill.assert_not_called()
            create.return_value.terminate.assert_not_called()

    def test_failed_install_does_not_publish_partial_version(self):
        lock = adapter.load_lock(self.lock)
        lock['commit'] = '1'*40
        self.lock.write_text(json.dumps(lock))
        with self.assertRaises(adapter.AdapterError):
            self.install()
        self.assertEqual(list((self.cache / 'versions').iterdir()), [])
        self.assertEqual(self.git('rev-parse', 'HEAD'), self.commit)

    def test_missing_or_foreign_entrypoint_is_not_executed(self):
        self.install()
        for name in ('../bootstrap.py', 'missing.py', 'ignored-rogue.py'):
            with patch.object(adapter.os, 'execve') as replace, contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(adapter.main(name, lock_path=self.lock), 2)
                replace.assert_not_called()


class ReleaseProcedureTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='release procedure state ')
        self.addCleanup(temporary.cleanup)
        self.state = Path(temporary.name).resolve()
        self.script = ROOT/'tools/gigacode-sdd/release-procedure.py'
        self.env = {**os.environ, 'ANALYST_HARNESS_STATE_ROOT': str(self.state)}
        self.release = 'RSCON-8083'
        self.scope = ['--scope-kind', 'release', '--scope-provider', 'sbertrek',
                      '--scope-id', self.release, '--intent', 'update-planning']
        self.manifest = json.loads(self.script.with_suffix('.json').read_text(encoding='utf-8'))
        self.description, = self.manifest['aliases']
        self.config = self.state/'tracker-config.json'
        self.config.write_text(json.dumps({
            'schema_version': 5, 'primary_provider': 'sbertrek', 'setup_complete': True,
            'projects': {'sbertrek': ['RSCON']}, 'development_issue_types': ['story', 'task'],
            'participants': {'sbertrek': {}},
            'status_rules': {'sbertrek': {'completed': ['done'], 'excluded': ['cancelled']}},
        }), encoding='utf-8')

    def tracker(self, *args):
        process = subprocess.run([sys.executable, '-B', str(ROOT/'scripts/trackerctl.py'), *args],
                                 cwd=ROOT, env=self.env, capture_output=True, encoding='utf-8', timeout=30)
        self.assertEqual(process.returncode, 0, process.stdout + process.stderr)
        return json.loads(process.stdout)

    def operation(self, name, cursor=None, answer=None, method='execute'):
        mode = 'read' if method == 'reconcile' else self.manifest['operations'][name]['mode']
        request = dict(operation=name, cursor=cursor, answer=answer, method=method, mode=mode,
                       version=1, procedure=self.manifest['id'], operation_id='a'*32,
                       assignment={'description': self.description, 'project': str(ROOT)})
        process = subprocess.run([sys.executable, '-I', '-S', '-B', '-X', 'utf8', str(self.script)],
                                 input=json.dumps(request), cwd=ROOT, env=self.env,
                                 capture_output=True, encoding='utf-8', timeout=30)
        self.assertEqual(process.returncode, 0, process.stderr)
        return json.loads(process.stdout)

    def test_archive_allows_new_release_and_interrupted_begin_reuses_it(self):
        old = self.tracker('begin', *self.scope, '--label', self.release, '--scope-source', 'fixture')
        old_run_id = old['run_id']
        self.tracker('abandon-run', '--run-id', old_run_id, '--reason', 'fixture', '--analyst-confirmed')
        archive = self.state/'tracker-runs'/old_run_id/'run.json'
        original = archive.read_bytes()

        self.assertEqual(self.operation('config')['next'], 'scope')
        self.assertEqual(self.operation('scope')['next'], 'resume')
        missing = self.operation('resume', answer=self.release)
        self.assertEqual((missing['status'], missing['next']), ('advance', 'begin'))
        started = self.operation('begin', missing['cursor'])
        self.assertEqual(started['status'], 'complete', started)
        marker = json.loads((self.state/'tracker-active-run.json').read_text(encoding='utf-8'))
        current = marker['run_id']
        self.assertNotEqual(old_run_id, current)
        self.assertIn(current, started['message'])
        self.assertIn('collect-tracker-data', started['message'])
        recovered = self.operation('begin', missing['cursor'], method='reconcile')
        self.assertEqual(recovered['status'], 'complete', recovered)
        self.assertIn(current, recovered['message'])
        existing = self.operation('resume', answer=self.release)
        self.assertIn(current, existing['message'])
        self.assertEqual(len(list((self.state/'tracker-runs').iterdir())), 2)
        self.assertEqual(archive.read_bytes(), original)

    def test_active_run_for_another_release_blocks_without_abandoning_it(self):
        existing = self.tracker('begin', *self.scope, '--label', self.release, '--scope-source', 'fixture')
        other = self.operation('resume', answer='RSCON-9999')
        self.assertEqual(other['next'], 'begin')
        result = self.operation('begin', other['cursor'])
        self.assertEqual(result['status'], 'blocked', result)
        self.assertIn(existing['run_id'], result['message'])
        self.assertEqual(self.operation('begin', other['cursor'], method='reconcile')['status'], 'blocked')
        self.assertEqual(len(list((self.state/'tracker-runs').iterdir())), 1)

    def test_configuration_question_and_saved_answer_precede_scope(self):
        config = json.loads(self.config.read_text(encoding='utf-8'))
        config['setup_complete'] = False
        self.config.write_text(json.dumps(config), encoding='utf-8')
        stopped = self.operation('config')
        self.assertEqual(stopped['status'], 'question')
        self.assertEqual(stopped['message'], 'Подтверждаете сохранённую базовую настройку SberTrek?')
        self.assertEqual(self.operation('save-config', stopped['cursor'], 'да', 'reconcile')['status'], 'retry')
        saved = self.operation('save-config', stopped['cursor'], 'да')
        self.assertEqual(saved['next'], 'scope')
        recovered = self.operation('save-config', stopped['cursor'], 'да', 'reconcile')
        self.assertEqual(recovered['next'], 'scope')
        self.assertFalse((self.state/'tracker-runs').exists())


class ReleaseCollectionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='release collection ')
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name).resolve()
        script = ROOT/'tools/gigacode-sdd/release-collection.py'
        self.probe = runpy.run_path(str(script))
        self.manifest = json.loads(script.with_suffix('.json').read_text(encoding='utf-8'))
        self.release = 'TRACK-42'
        self.keys = ['TRACK-1', 'TRACK-2']

    def stream(self, kind, key, content, *, denied=False, error=False, change_args=False, trailing=()):
        operation, arguments = self.probe['call_spec'](kind, key)
        if change_args:
            arguments['key'] = 'OTHER-1'
        session = 'session-'+key
        call = dict(type='tool_use', id='call_x', name='tool_call',
                    input=dict(name=f'mcp__sbertrack-mcp-server__{operation}_dynamic', arguments=arguments))
        response = dict(type='tool_result', tool_use_id='call_x', is_error=error, content=content)
        records = [dict(type='system', session_id=session), dict(message=dict(content=[call])),
                   dict(message=dict(content=[response])),
                   *(dict(message=dict(content=[part])) for part in trailing),
                   dict(type='result', session_id=session, is_error=error,
                        subtype='error' if error else 'success', permission_denials=['x'] if denied else [])]
        return ''.join(json.dumps(row, ensure_ascii=False)+'\n' for row in records).encode('utf-8')

    def collect(self, kind, key, raw, **options):
        item_id = ('release-' if kind == 'members' else 'history-')+key
        folder = self.folder/item_id
        folder.mkdir()
        stream = self.stream(kind, key, raw, **options)
        invoked = []

        def run(command, **kwargs):
            self.assertEqual(command[1:5], ['--output-format', 'stream-json', '--approval-mode', 'plan'])
            self.assertNotIn('--resume', command)
            self.assertIn(key.encode(), kwargs['input'])
            kwargs['stdout'].write(stream)
            invoked.append(command)
            return subprocess.CompletedProcess(command, int(options.get('error', False)))

        function = self.probe['read_item']
        with patch.dict(function.__globals__, find_cli=lambda: 'fixture-gigacode'), patch.object(subprocess, 'run', run):
            result = function(dict(cursor=dict(key=key), item=item_id, work_dir=str(folder)), kind)
        self.assertEqual(len(invoked), 1)
        self.assertEqual((folder/'stdout.jsonl').read_bytes(), stream)
        return result, {'id': item_id, 'result': result.get('result'), 'work_dir': str(folder)}

    def members(self):
        exported = json.dumps([dict(key=key) for key in self.keys], indent=2)
        envelope = json.dumps({'result': [{'type': 'text', 'text': exported}]})
        raw = envelope + '\n' + exported + '\n'
        result, item = self.collect('members', self.release, [{'type': 'text', 'text': raw}])
        self.assertEqual(result['status'], 'collected')
        self.assertEqual((Path(item['work_dir'])/'response.raw').read_bytes(), raw.encode())
        return item

    def test_release_scope_and_join_use_exact_accepted_items(self):
        route = self.probe['route']
        invalid = route(dict(operation='scope', cursor=None, answer='TRACK-42 OR ALL'))
        self.assertEqual(invalid['status'], 'question')
        scoped = route(dict(operation='scope', cursor=None, answer='track-42'))
        self.assertEqual(scoped['items'][0]['cursor'], {'key': self.release})
        fan_out = route(dict(operation='fan-out', cursor=scoped['cursor'], items=[self.members()]))
        self.assertEqual([item['cursor']['key'] for item in fan_out['items']], self.keys)
        history = 'History (0 entries, page 0, has_next: False)\n'
        mcp = json.dumps({'result': [{'type': 'text', 'text': history}]}) + '\n' + history
        items = [self.collect('history', key, [{'type': 'text', 'text': mcp}])[1] for key in self.keys]
        self.assertEqual((Path(items[0]['work_dir'])/'response.raw').read_bytes(), mcp.encode())
        verified = route(dict(operation='verify', cursor=fan_out['cursor'], items=items))
        self.assertEqual(verified['status'], 'complete')
        self.assertIn('2 из 2', verified['message'])
        with self.assertRaisesRegex(ValueError, 'набор'):
            route(dict(operation='verify', cursor=fan_out['cursor'], items=items[:-1]))
        (Path(items[0]['work_dir'])/'response.raw').write_text(history, encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'исходные файлы'):
            route(dict(operation='verify', cursor=fan_out['cursor'], items=items))

    def test_gigacode_spilled_response_is_read_in_full_and_checked(self):
        data = b'{"result":[{"type":"text", "text":"History (0 entries, page 0, has_next: False)"}]}\n'
        path = self.folder/'.gigacode/tmp/project/tool-results/call_x.txt'
        path.parent.mkdir(parents=True)
        path.write_bytes(data)
        marker = ('<persisted-output>\nOutput too large. Full output saved to: '+str(path)
                  +'\nFull output sha256: '+self.probe['sha'](data)+'\n\nPreview: incomplete')
        with patch.object(Path, 'home', return_value=self.folder):
            result, item = self.collect('history', self.keys[0], marker)
            self.assertEqual(result['status'], 'collected')
            self.assertEqual((Path(item['work_dir'])/'response.raw').read_bytes(), data)
            path.write_bytes(data+b'tampered')
            with self.assertRaisesRegex(ValueError, 'Контрольная сумма'):
                self.probe['full_response'](marker, 'call_x')
            with self.assertRaisesRegex(ValueError, 'вне каталога'):
                self.probe['full_response'](marker, 'call_other')

    def test_rate_limit_only_retries_when_mcp_returns_delay(self):
        error = json.dumps({'status': 429, 'headers': {'Retry-After': '12'}})
        result, _ = self.collect('history', self.keys[0], error, error=True)
        self.assertEqual((result['status'], result['retry_after']), ('deferred', 12))
        with self.assertRaisesRegex(ValueError, 'завершил чтение с ошибкой'):
            self.collect('history', self.keys[1], '{"status":429}', error=True)

    def test_permission_denial_and_out_of_scope_call_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'отказе в доступе'):
            self.collect('history', self.keys[0], '{"status":429,"retry_after":0}', error=True, denied=True)
        with self.assertRaisesRegex(ValueError, 'вне заданной операции'):
            self.collect('history', self.keys[1], 'irrelevant', change_args=True)

    def test_no_active_goal_after_history_preserves_read(self):
        raw = 'History (0 entries, page 0, has_next: False)\n'
        call = dict(type='tool_use', name='update_goal', id='call_goal',
                    input=dict(status='complete', reason='Fixture finished'))
        denied = dict(type='tool_result', tool_use_id='call_goal', is_error=True,
                      content='No active Goal is available for this turn')
        result, _ = self.collect('history', self.keys[0], raw, trailing=(call, denied))
        self.assertEqual(result['status'], 'collected')

        operation, args = self.probe['call_spec']('history', self.keys[1])
        path = self.folder/'goal.jsonl'
        success = dict(denied, is_error=False, content='Goal updated')
        for trailing in ((call, success), (call,), (call, denied, denied)):
            with self.subTest(trailing=trailing):
                path.write_bytes(self.stream('history', self.keys[1], raw, trailing=trailing))
                with self.assertRaisesRegex(ValueError, 'update_goal'):
                    self.probe['source_result'](path, operation, args)

    def test_capped_membership_and_paginated_history_do_not_pass(self):
        validate = self.probe['validate_payload']
        with self.assertRaisesRegex(ValueError, 'границе выдачи'):
            validate(json.dumps([dict(key=f'TRACK-{index}') for index in range(1, 51)]).encode(), 'members')
        with self.assertRaisesRegex(ValueError, 'дополнительного чтения'):
            validate(b'History (0 entries, page 0, has_next: True)', 'history')

    def test_export_with_different_trailing_cards_is_rejected(self):
        cards = [{'key': key} for key in self.keys]
        envelope = json.dumps({'result': [{'type': 'text', 'text': json.dumps(cards)}]})
        cards[0]['key'] = 'OTHER-1'
        raw = (envelope + '\n' + json.dumps(cards)).encode()
        with self.assertRaisesRegex(ValueError, 'неподтверждённый остаток'):
            self.probe['validate_payload'](raw, 'members')


if __name__ == '__main__':
    unittest.main()
