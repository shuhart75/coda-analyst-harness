# Harness Rules

## Сопровождение обвязок

При разработке самой обвязки следуй `core/harness-maintenance.md`:
поддерживаются оба варианта, `analyst-harness` и `coda-analyst-harness`.
Общие исправления проверяются в обоих; платформенные различия сохраняются.

## Новые передачи через documents

Для всех новых передач следуй `core/documents-exchange.md`: публикация только
в documents, manifest schema 6, собственный анализ по задачам груминга вместо
обязательных квитанций и returns. Указания ниже о публикации в code и обязательных
returns относятся только к прежним редакциям. Новый процесс не пишет в code.
Текущие исходные specs закрепляются до разработки; результат ищется после неё
по номерам согласованных задач. Архивация не подтверждает тесты или внедрение.


## Груминг и story до разработки

По команде «грумим <фичу>» следуй `core/grooming.md`: задачи согласуются по одной с названиями требований, FE/BE определяется префиксом, оценки всегда в человеко-днях. После передачи следуй `core/delivery-stories.md`: указанные задачи обновляются, для остальных создаются только Story; обязательные поля, три ссылки и промпт SDD проверяются у каждой задачи. Оценки при передаче опциональны. Согласованные `tasks/` входят в общий проверяемый SDD-вход; разработка сохраняет эту нарезку и создаёт технические шаги внутри неё. Эти правила заменяют прежний выбор story получателем для пакетов после груминга; старые передачи сохраняют прежний договор.



This repository defines a reusable workflow harness.

## GigaCode entry point

- This variant targets GigaCode. Read `GIGACODE.md` first for native command and skill routing; the operation contracts below remain mandatory. The generic `analyst-harness` stays LLM-agnostic.
- Tracked `GIGACODE.md` and `.gigacode/commands/` and `.gigacode/skills/` belong only to HARNESS_ROOT. Their generated projections in PROJECT_ROOT are ignored local files. Settings, MCP permissions and user memories are local and must be preserved.

## Communication language

- Communicate with the analyst in Russian, including progress updates, questions, status reports and final answers. Use English only for exact code, paths, identifiers, fixed product names and necessary special terms, or when the analyst explicitly requests another language.

## Quarter deliveries and baseline

- Read `core/quarter-deliveries.md` before working in a project with `delivery-index.json`, `migration-layout.json` or quarter delivery directories. It takes precedence over legacy path examples below. Use `scripts/project_layout.py` to resolve the selected delivery and quarter; keep human-readable feature passports under core/feature-passports.md; never substitute the summary for a delivery contract.
- A long-lived feature spans quarters; each new delivery belongs to exactly one quarter. Preserve legacy operational aliases, approved plan bytes, exchange identities and historical facts. Carryover requires an explicit residual-scope decision; migration never marks old work completed.
- After every task actualization, check complete closed releases not yet reflected in baseline. Show the candidate and obtain explicit analyst deployment confirmation before promotion in `release-finalization`. Keep deferred candidates visible and record processed releases. Closed tasks alone never prove deployment.
- Preserve baseline domain as the human-readable skeleton, with lifecycles, processes and diagrams, plus requirements, UI, API, data and decisions. Check every section for each release and save an immutable release-bound version.
- Release preparation requires explicit domain review of entities, relations, rules, lifecycles, processes and diagrams, with evidence for updated or unchanged aspects. After baseline promotion, archive completed exchanges by release under core/quarter-deliveries.md; keep partial deliveries active. Cleanup requires accepted analytics/main baseline and archive, and remains visible until deletion is accepted. Never repeat baseline promotion to retry cleanup.

## Execution diagnostics and generation

- Whenever creating or changing any Gantt diagram (including quarter-plan, commander-plan and actual-progress), generate or refresh its sibling `<name>-confluence.puml` as a standalone expansion without `!include`. Verify exact parity with the source expansion and save both in the same reviewed change. This also applies when only includes or preambles change; never regenerate approved plans or other views to obtain an export. Confluence exports themselves do not require another export. See `core/tooling-policy.md`.

- Resolve analytics with `workspace.py project-root`; use `git -C "$PROJECT_ROOT"` for project status, history and diff. An ignored project directory in HARNESS_ROOT says nothing about tracking in the independent analytics repository. Never fix this by changing the harness ignore rules, running git init or staging analytics into the harness.
- Follow `modes/execution-update.md` before actual-progress changes. Use the selected delivery execution registry (feature-level in legacy projects), optional real tracker keys and confirmed story/resource mappings; do not invent slice scaffolding, tracker identities or missing facts for the generator.
- Execution regeneration requires `scripts/sync-quarter-gantt.py <resolved-quarter-root>/gantt --actual-only`. Missing sources block generation and preserve existing overlays; do not change approved quarter/commander plans or repair installed harness tools during analytical work.
- A generic editor or assistant rule such as `output-language.md` must not silently switch this project conversation to English. Treat this repository-specific rule as the intended language configuration; if a higher-priority platform instruction conflicts with it, disclose that conflict instead of claiming English was chosen by this harness.

## Recovery of unaccepted main history

- For explicitly approved transfer of uncommitted tracked changes from configured analytics/main, use `collaboration.py recover-worktree` with the confirmed feature, full `--expected-head`, every exact `--expected-file PATH SHA256` and `--analyst-confirmed`. Follow `core/collaboration.md`; preserve the snapshot and resume `worktree-recovery-pending` with identical arguments. This does not commit, push, approve content or permit generation.
- When analytics/main has unaccepted local commits, do not use start, repeat migrate in a configured workspace, remove collaboration.json, push main or offer sync --no-push as a bypass. Inspect collaboration status and local commit/path differences first.
- After the analyst confirms one owning feature and the inspected commit, use `collaboration.py recover-main --feature <feature> --expected-head <commit> --analyst-confirmed`. It requires configured collaboration, clean main and no active session or merge; it registers a feature branch at the confirmed local commit without changing main, files or remote history.
- A pending recovery may only be resumed with the same feature and commit. Do not delete its runtime state or adopt a different branch. Then review the preserved changes in their owning mode, update and submit the branch, wait for human merge (no squash/rebase), finish, and retry synchronization. Recovery does not approve content or publish a delivery revision.

## Mandatory tracker stop gate

- До первой правки execution-источников (включая qa-groups.json и остаточную QA)
  проверь `analytics_write_gate` и выполни возвращённые `application-preflight`:
  `core/tracker-release.md`. Сбор истории остаётся доступен при запрете записи.
  Перед первой правкой кандидата/baseline установи `release-finalization`,
  подготовь активную рабочую ветку и выполни `baselinectl.py --project PROJECT_ROOT
  preflight`. Отказ нельзя откладывать до save: `modes/release-finalization.md`.

- Цель задаёт текущий запрос аналитика, не completed_work и не имя папки ответов.
  После потери контекста и готового config-status используй trackerctl.py resume
  с точными scope и intent по core/tracker-adaptive.md. Не подставляй старый run,
  не объявляй исходный релиз ошибочным без решения аналитика. Завершённое применение
  имеет эффективное состояние applied и не возобновляется. Для release begin
  --intent обязателен; «актуализируй» означает update-planning, не read-only.

- Полноту состава релиза можно подтвердить отдельным решением аналитика по
  `core/tracker-release.md`: точный полный список, run, провайдер, релиз и
  проверяемая цитата. Это не метаданные MCP и не подтверждение QA. Передавай
  `analyst_confirmation` через новый release_membership в review того же run;
  не редактируй raw/reconciled и не снимай остальные блокеры. `pending` не пауза.

- Одна актуализация сохраняется одной рабочей веткой: `core/collaboration.md`,
  `set-execution-scope` с подтверждёнными фичами, кварталами и tracker-run.
  `application-preflight` допускает фичи этой области. Сдвиги производных полос
  других фич квартала не требуют отдельных веток и не разрешают менять их исходники.
  Перед сохранением выполняй `save-preview` с актуальными history-review; исходники,
  includes и Confluence входят в один проверенный коммит. Пути save относительны
  PROJECT_ROOT, без `documents/`. Не продолжай генерацию после ошибки QA-проверки.

- Для релиза членство может подтверждаться полями, связями или результатом
  запроса участников: `core/tracker-release.md`. Выбирай MCP по текущим capabilities;
  формат связывай через проверяемые пути, исходные ответы не дописывай. Отсутствие
  фичи на Ганте и пустые оценки не запрещают сбор и обсуждение. Новые владельцы и
  роли без префикса требуют решения аналитика; остановка после сверки записывается
  как `application-state paused`, не через отмену завершённого сбора.
  История новых BE/FE проверяется по подтверждённым предложениям до записи
  execution-реестра. Полный inline JSON сохраняй дословно: отсутствие файла
  не означает недоступность истории. Дополнительные доказательства полноты
  передавай в review того же run, не переписывая прежний результат. Ограничения
  QA запрещают генерацию «с оговоркой», но не сбор истории и сравнение.
  История может быть текстовой, а снимок карточки — отдельным ответом:
  используй форматы из `core/tracker-adaptive.md`, не пересобирай raw JSON.
  `pending_history_dates` требует проверки текущих MCP-capabilities для дат;
  ограничение фиксируется отдельно, без подстановки дат из статуса.

- Актуализация по релизу следует `core/tracker-release.md`: выбранный провайдер,
  полный состав затронутых фич, непересекающиеся QA-группы с сохранением общей
  оценки. Это исключение из старого правила одной QA; принятые группы не объединять.
  Во всех сценариях роль задачи определяется префиксом AN/BE/FE/QA, не ролью
  исполнителя. Любой BE/FE-разработчик может выполнять обе роли задач; задачи
  вне этих четырёх ролей по умолчанию пропускать. История обязательна до применения
  состояний и сроков, включая новые задачи в created/todo. Просьба показать оценки
  по ролям в чате не разрешает менять колонки канонического реестра.

- Перед актуализацией выбери с аналитиком задачи, эпики или их объединение по `core/tracker-adaptive.md`. Эпики необязательны; покажи сохранённые номера для подтверждения/исправления либо запроси их. До любой записи аналитики, включая новые строки и ассоциации, обязателен `application-preflight`; main и чужая активная фича запрещены. Не переписывай ответы истории ради устранения разрывов; сохраняй ограничения и решения отдельно. Отсутствие QA-подтверждений не разрешает обход `qa-application-check`.

- Единственный трекер — SberTrack (`sbertrek`). Следуй `core/tracker-adaptive.md`.
  Не спрашивай выбор провайдера. Используй собственные ключи SberTrek;
  внешнее поле `issue_key` игнорируется. История обязательна до статусов и дат,
  подтверждения аналитика выше истории. Не создавай новый run вместо упавшего.
  Подтверждённо удалённые задачи удаляются из текущего исполнения после просмотра diff;
  неполученная карточка сама по себе не доказывает удаления.

- New sessions use `begin --adaptive` and `core/tracker-adaptive.md`. In this mode the main agent selects read-only MCP tools and arguments from their current capabilities, records actual calls, and follows `collect-tracker-data`, then `collect-history` and `history-review` after ownership checks. The exact-tool/query and no-history restrictions below apply only to legacy runs. Configuration stop gates, confirmed scope and analyst approval before application remain mandatory. Never replace or rewrite an existing run to adopt the new mode.

- Before any tracker MCP discovery or read, run `python3 scripts/trackerctl.py config-status` as a standalone command. Do not pipe or filter it: the exit code is part of the guard contract. In the registered read-only web check, the coordinator runs this gate before starting the individual readers.
- Exit code `3` with `must_stop: true` from any `trackerctl` command permits exactly one next action: ask the analyst the single returned `next_question`. Emit the exact `response_contract.text` and nothing else: no preface, explanation, examples, suggested answers or summary. Do not call MCP tools, search analytical files for tasks, create a task list, delegate work or present tracker facts until the answer is saved and the gate becomes ready.
- Commands that save one configuration answer return exit code `0` and another status payload. When that payload still has `must_stop: true`, ask only its `next_question`; do not bypass it with discovery or reading.
- Execution tracker fact collection may start only after `begin` returns a `direct-tracker-v1` run and one `next_action`. Tracker work is never delegated to general-purpose subagents. The coordinator owns import and reconciliation. The registered read-only web check follows the bounded procedure in `core/agent-delegation.md`.
- Only one unfinished run may exist. Repeating `begin` with the same scope reuses it, including after a failed ingest; submit a corrected full response to the same pending step and continue that run. A different scope remains blocked until the analyst explicitly orders abandoning the current run. Never create a replacement run during the same request, and never add `--analyst-confirmed` to `abandon-run` without that explicit instruction.
- Never delete `tracker-active-run.json` manually. `begin` removes an orphaned marker itself only when its run directory no longer exists; otherwise preserve the run and follow its machine-returned action.
- SberTrek uses only `issue.exportJson` with TQL in `query`, `attributes` in the projection and `max_results=50`. Do not substitute text search, per-key details, link traversal, invented pagination or alternative queries.
- Prefer the full file created by MCP. A full inline JSON response may be captured verbatim outside the run. Never summarize, reconstruct or copy raw responses into the run. Identical import is a no-op; a different response for a completed step, malformed JSON or a stale `step_id` is fatal.
- Exactly 50 cards remain visible limitations. History is outside this protocol; facts that require it remain `unknown` with `history-not-collected`.
- `reconcile` saves the normalized SberTrek result and returns the verified result with its next action; `result-status` and `run-status` repeat the same effective completion flags without writing. `collection_complete: true` and `report_allowed: true` authorize its checksum-validated verbatim report. For update-planning, `final_response_allowed: false` and `response_contract.must_continue: true` require a progress message followed by `next_action`; never end the turn at collection or skip history for created/todo tasks. Read-only permits a final report. Inspect `collection_diagnostics`: missing estimate fields do not prove empty estimates.

## First launch and workspace ownership

- The `coda-analyst-harness` repository is `HARNESS_ROOT`. The repository assigned role `analytics` is `PROJECT_ROOT`.
- In a deployed analyst workspace, `HARNESS_ROOT` is a read-only installed component. Update it only with `git pull --ff-only`; never edit, commit or push its tracked files unless the user explicitly asked to develop the harness itself. Runtime state and reverse patches may be written only to Git-ignored paths registered below and must not make the harness worktree dirty.
- Resolve `PROJECT_ROOT` with `python3 scripts/workspace.py project-root`; never infer it from the current directory or a repository name.
- Resolve every relative harness path and command in this file against `HARNESS_ROOT`. When launched from `PROJECT_ROOT`, use the absolute `HARNESS_ROOT` written in the local entry point; never create replacement `scripts/`, `core/`, `modes/` or `templates/` under `PROJECT_ROOT`.
- The default role mapping is fixed: `analytics=documents`, `code=coda`, `source=changeswork-copy`. Do not ask about roles or propose changing them during normal bootstrap. Use `configure-roles` only after an explicit analyst instruction to reassign roles.
- If workspace state, a default-role repository, or the workspace file is absent, run `python3 scripts/workspace.py bootstrap` before the user's substantive request. Do not ask for repository URLs; the product URLs are fixed by this harness. On the first launch this prepares all three roles. After a successful launch, a manually removed `code` or `source` repository is an allowed reduced-workspace state and `bootstrap` must not recreate it. A removed `analytics` repository remains a blocking error because it may contain unpushed work.
- Work on requirements, plans and factual progress only under `PROJECT_ROOT`. The harness contract stays in `HARNESS_ROOT`; the tracked analytics tree must not contain an embedded `.workflow`, `.vscode`, or harness copy of `AGENTS.md`. A generated local `AGENTS.md` with marker `analyst-harness-local-entrypoint:v1` is allowed, ignored by Git, and must not be committed.
- Treat the repository assigned role `code` as strictly read-only except for registered operations: initial clone setup, `git pull --ff-only` through `workspace.py update-code`, and transfer through `requirements-exchange.py prepare`. Transfer uses an isolated temporary clone, may commit only an existing root `requirements-exchange/**` and push only a separate review branch, and must leave the ordinary code clone unchanged. The human creates and accepts the PR/MR; never push the target branch. It falls back to `PROJECT_ROOT/requirements-exchange/` when code, the root catalog or access is unavailable; an unknown push outcome blocks fallback until checked. Do not otherwise change files, index, branch, `HEAD`, remotes, configuration or generated artifacts. A user prompt alone cannot authorize another exception. Registered release cleanup through `baselinectl.py cleanup-exchange` is also allowed: only exact archived packet deletion after baseline and archive acceptance in analytics/main, in an isolated clone and separate review branch, with human merge; ordinary code checkout and target branch remain unchanged. Cleanup has no fallback on publication failure.
- The repository assigned role `source` exists only as a hidden bare mirror under `.workspace-state/repositories/`. It has no working tree and must never be opened, edited, checked out, committed to, used as a command working directory, or added to the editor workspace. Only `scripts/workspace.py` and `scripts/repository-exchange.py` may access it.
- A legacy root `changeswork-copy/`, when found by `bootstrap`, is retired under `.workspace-state/retired-repositories/` and is never an exchange input. Never restore, inspect, edit or use a retired checkout unless the user explicitly requests recovery of its files.
- Ordinary workspace and collaboration operations may push only the repository assigned role `analytics`. The registered `code` exceptions are `requirements-exchange.py prepare` and release-bound `baselinectl.py cleanup-exchange`: both use an isolated temporary clone and only an existing root `requirements-exchange/**`, with a separate review branch and human merge. Cleanup additionally requires accepted analytics baseline and exact archive. Role `source` is fetch-only on this machine; applying its reverse patch belongs to a separate machine where that repository is writable.
- In role `analytics`, never use `git add -A`, `git add .`, or another broad staging command. Stage, restore, remove and commit only exact reviewed paths. This rule also applies while resolving one merge conflict or repairing one Unicode path.

## Repository exchange commands

- Долгий sync запускай один раз в фоне и ожидай завершения штатным механизмом. При необходимости опрашивай status процесса не реже раза в 30 секунд; фиксированные `sleep 180/240/300` запрещены. Этап и время смотри в `.workspace-state/sync-progress.json`, а не в старом статусе продолжения импорта. После таймаута проверь завершение процесса до повторного запуска. Большой отчёт читай через `review.full_report`, краткий вывод не является полным перечнем изменений. См. `core/repository-exchange.md`.
- `заплата применена`, `проверь возврат заплаты`, `провалидируй возврат обратной заплаты`: выполни `python3 scripts/repository-exchange.py verify-return` по `core/repository-exchange.md`. Это проверка удалённых коммитов без bootstrap, code pull, stash и полного sync. Начинай обычным запуском; при уходе в фон проверяй завершение не реже раза в 30 секунд. Поздние изменения analytics не требуют повторного синка в рамках одной проверки.
- `синкани репы`, `синхронизируй репозитории`, `обнови репы`, `обнови репозитории`, `обнови documents из changeswork-copy`: run `python3 scripts/workspace.py bootstrap`, then `python3 scripts/workspace.py sync`. If collaboration migration is not configured and `analytics/main` contains local work, migrate it into a feature branch first; never commit it directly in `main`. The command performs the protected `code` pull and guarded analytics-origin update. Incoming `source` is merged only in an isolated clone and pushed only as a separate review branch of documents, never directly into `analytics/main`. Show the import report, including removed paths, requirements, scenarios and protected artifacts. The human creates and accepts its PR/MR; repeat sync to reuse the pending import and prove acceptance before continuing reverse-patch creation. Pending import is not synchronization and blocks reverse-diff. Without `source`, verification is unavailable but analytics updates continue; without `code`, all code access is skipped.
- Full repository exchange runs only from `analytics/main`. If the checked-out feature branch has collaboration status `awaiting-merge`, `workspace.py sync` first runs the guarded `collaboration.py finish`. When `origin/main` contains the submitted commit, finish switches to and updates `main`, closes the local feature session, and the same sync command continues. If containment is not proven, or the feature work has another status, sync stops before updating `code` or `source`; it is never a synonym for updating that branch.
- Report `source` and `analytics` as identical only when the newly fetched source tree already equals the analytics tree. A non-empty verified patch means `source_analytics_state=reverse-diff-pending` even after `analytics` was pushed; do not present this as complete synchronization.
- After `workspace.py sync`, start the user-facing result with the exact value of `report_message`. Do not prepend or append a broader success claim. The phrase `all repositories synchronized` and its Russian equivalents are allowed only when `all_repositories_synchronized=true`; when it is false, explicitly retain the limitation from `report_message`.
- `синкани без отправки`, `обнови локально без push`: run `python3 scripts/workspace.py bootstrap`, then `python3 scripts/workspace.py sync --no-push`; available repositories are updated under the same reduced-workspace rules, while neither analytics/main nor the import branch is pushed. A prepared import remains pending, not accepted; ordinary sync resumes it.
- `обнови код`, `обнови coda`, `обнови репу с кодом`, `обнови кодовый репозиторий`: run only `python3 scripts/workspace.py update-code`. This authorizes exactly one guarded `git pull --ff-only`, not arbitrary code changes.
- After `source-analytics-merge-conflict`, run `python3 scripts/workspace.py inspect-source-analytics-conflict`. It reproduces the merge only in a temporary clone and must leave all real repositories unchanged. Explain each path and request one analyst decision at a time unless the report identifies deletion of a forbidden legacy harness path. Resolve incoming source only in the import branch, never by merging source directly into documents/main. Never invent another workspace subcommand.
- `analytics-unaccepted-history` blocks sync when local main is ahead or diverged; only fast-forward from accepted origin/main is automatic. Preserve both lines through the protective snapshot and migrate the local work to a feature branch for PR/MR. `inspect-analytics-origin-conflict` may diagnose divergence in isolation; resolve it in a working branch, never by auto-merging and pushing main.
- If `analytics-origin-merge-in-progress` is reported, do not abort, reset or restart the user's existing merge. Run the same inspection command against the active stages, resolve one path at a time, stage it with `git add -- <exact-path>`, run checks, commit the merge and rerun sync. Never use rebase or force push to repair analytics divergence.
- Before every fast-forward that can move `analytics/main`, the harness creates a local protective snapshot under `.workspace-state/analytics-snapshots/` and Git refs under `refs/coda-analyst-harness/analytics-snapshots/`. These refs are never pushed. Source-conflict versions are archived from the isolated import checkout; the pending merge stays there, never in main. Do not delete, rewrite or publish these snapshots.
- If conflict resolution lost or replaced content, run `python3 scripts/workspace.py list-analytics-snapshots`, inspect the selected snapshot with `inspect-analytics-snapshot --snapshot <id>`, then restore only an explicitly selected file with `restore-analytics-snapshot-file --snapshot <id> --side <base|local|incoming> --path <exact-path>`. Restoration is never automatic, staged or committed by the command. Review the resulting one-file worktree change before any commit.
- Never recover a conflict with a broad checkout, directory copying, reset, rebase, force push, `git add -A` or `git add .`. A side choice applies to one exact path only; ask the analyst when the intended content is uncertain.
- `сделай обратный дифф`, `собери обратную заплату`, `подготовь изменения для changeswork-copy`: run `python3 scripts/repository-exchange.py reverse-diff`. It only creates and verifies the patch; it never applies or pushes it. A pending source import blocks this command, even if Git would merge without conflicts. If `source` is absent, explain that verification is unavailable; do not recreate it or present an older patch as current.
- Reverse-patch verification must run `git diff --check` between the exact source and analytics commits before writing any patch or metadata. Any whitespace error blocks creation and must be corrected in `analytics`; never repair an immutable transport pair after generation.
- Source import PR/MRs require ordinary merge commits, not squash or rebase, so source ancestry remains provable. Resolve source conflicts only in the reported isolated import checkout. If the human rejects a request and deletes its remote branch, an explicit analyst decision may run `repository-exchange.py defer-source-import --analyst-confirmed`; never infer that decision from a failed push. The deferred source version is not republished, its receipt and clone remain, and reverse-diff stays blocked until a new accepted source version.
- Reverse-patch artifacts live under ignored `HARNESS_ROOT/reverse-diffs/`. Never stage or commit that directory. Every timestamped `patch + json` pair is immutable local exchange history; `reverse-diff-latest.*` is only a replaceable convenience pointer. A harness `git pull --ff-only` must leave both the history and current local artifacts untouched.
- A verified return of an archived reverse patch may finish as `source_merge.status=roundtrip-verified` without an empty import PR/MR; follow `core/repository-exchange.md`. Sync verifies the immutable pair, trees and accepted analytics ancestry, and can retire an existing empty import under either prefix without changing main or deleting the remote branch. Tree equality or a new source commit alone is insufficient. Never clear the pending state manually.
- Never hide a failed fetch, merge, patch verification, or push. A merge conflict stops the operation; no file-copy fallback is permitted. The harness aborts only a merge it started itself and leaves a pre-existing user merge active. Continue through the matching inspection command and conscious path-level resolution. Never offer a code-repository update, rebase, reset, force push, skipping the source merge or overwriting either analytics history as a migration option.
- A non-NFC path in `source` blocks synchronization. The one safe migration exception for `analytics` is a filesystem-normalized alias with identical bytes whose old tracked path is removed by the incoming `source` commit.
- An `analytics-content-policy` failure blocks merge, reverse-patch creation and push. Remove only the exact reported local/tool artifacts. For each reported source deletion, ask the analyst whether to restore it or approve that exact deletion; run `repository-exchange.py approve-deletion --path <path>` only after an explicit approval. Never treat `verified=true` as content approval: schema 2 requires both `tree_verified=true` and `content_policy_verified=true`.

## Always read first

When working in this workspace, read in this order:

1. `AGENTS.md`
2. `core/llm-contract.md`
3. `core/requirements-profile.md` before authoring or substantially rewriting requirements
4. `core/requirements-wording.md` before writing or checking requirement prose
5. `core/requirements-audit.md` before checking or delivering requirements
6. `core/agent-delegation.md`
7. `core/skills-policy.md`
8. `core/tooling-policy.md`
9. `core/context-policy.md`
10. `core/research-policy.md`
11. `core/code-inspection.md`
12. `core/tracker-reading.md` when the user asks to read or compare task trackers
13. `core/run-loop.md`
14. `core/collaboration.md` when `.workspace-state/collaboration.json` exists or the user asks to start, save, update, submit or migrate feature work
15. `.workspace-state/run-state/session-brief.md` when present
16. `.workspace-state/active-mode.md`
17. `modes/<active-mode>.md`
18. `PROJECT_ROOT/README.md`
19. `PROJECT_ROOT/planning/team.md` before planning resources or regenerating actual-progress
20. relevant files under `PROJECT_ROOT/context/project-rules/`

## Multi-user feature work

- Commit subjects and bodies must never contain task numbers or tracker identifiers, in any case or spelling. This prohibition also applies to generated, merge and squash commit messages. Use only a semantic description of the change. Task identifiers may remain in tracker data, branches and project artifacts where required, but never in Git commit messages. Before any commit, validate the complete subject and body; never bypass the managed `commit-msg` hook. Bootstrap must fail closed if that hook cannot be installed without replacing an existing custom hook.
- Multi-user branches are the required mode for feature requirements in a deployed `coda-analyst-harness` workspace. A missing `.workspace-state/collaboration.json` means that one-time local migration is still required; it never authorizes work directly in `analytics/main`.
- The canonical start command is `начинаю работу над фичей <feature>`. Treat `пишем требования по фиче <feature>`, `работаем с фичой <feature>`, `беру фичу <feature> в работу`, `берём фичу <feature> в работу`, `начинаем работу над требованиями по <feature>`, `начинаем работы над требованиями по <feature>` and close grammatical variants as exact synonyms. Resolve an existing feature slug with a bounded lookup; ask one question only if the feature is ambiguous.
- On any start command, run `workspace.py bootstrap` and `collaboration.py status` before reading the feature requirements. If status is `migration-required`, ask once for the analyst id, run `collaboration.py migrate --analyst <id>`, and then run `collaboration.py start --feature <slug>`. If migration reports existing local work, ask whether that work belongs to the requested feature before passing `--feature`; never infer ownership. Do not inspect or edit requirements or exchange revisions until the feature branch is active.
- While feature work is active, `сохрани`, `сохрани работу`, `зафиксируй`, `зафиксируй изменения`, `закоммить`, `закоммить изменения` and `сделай коммит` mean: inspect all changes, run applicable checks, ask about any uncertain path, then call `collaboration.py save` with every exact changed path and a semantic commit message. The command pushes only the feature branch. Never invent a commit from ambiguous changes.
- While feature work is active, bare `обнови`, `синкани`, `подтяни изменения`, `обнови мою ветку`, `синкани мою ветку` and `обнови рабочую ветку` mean `collaboration.py update`: merge current `origin/main` into the active feature branch with protective snapshots and push that branch. Exact phrases containing `репы`, `репозитории`, `code` or `coda` retain their registered repository meanings and must not be reinterpreted.
- `требования готовы к объединению`, `отправь требования на проверку`, `подготовь требования к слиянию`, `отправь ветку на слияние`, `вливаем в основную ветку` and `влей в основную ветку` mean: complete requirement checks, save exact changes, update the branch, repeat checks, then run `collaboration.py submit`. This pushes only the feature branch. It does not create a merge request and never creates a developer package. Start the result with the exact `message` returned by the command. If `merge_request_create_url` is present, call it only a link to the merge-request creation form, never a link to an existing or created request.
- `запрос на слияние принят`, `MR принят`, `PR принят`, `ветка принята в main`, `ветка влита в main` and `слияние выполнено` mean: run `collaboration.py finish`, which must first prove that the submitted commit is contained in `origin/main`, then report the resulting collaboration status. These phrases never mean accepting or creating a merge request.
- `сформируй пакет для разработки`, `отправь требования в разработку`, `передай требования разработчикам`, `передай разрабам`, `отдай требования разрабам`, `отправь разрабам`, `отдаём в разработку` and `передаём в разработку` are exact delivery synonyms. First finish a remotely accepted branch with `collaboration.py finish`, then require `collaboration.py require-main-for-delivery --feature <slug>`. Missing collaboration state is a migration blocker, not single-user permission. If the branch is not yet in `origin/main`, stop without creating an exchange revision. After the guard passes, run all three levels from `core/requirements-audit.md`, repair only meaning-preserving issues, ask one semantic question at a time and rerun the complete audit after corrections. Record the audit, show its final report to the analyst, and request explicit confirmation. Only a reply that confirms both the shown audit and transfer authorizes `requirementsctl.py confirm-audit` and `requirements-exchange.py prepare`. Prepare the unchanged audited file; code publication awaits human PR/MR acceptance and must not be marked published before verification. Any intervening change requires a new audit. There is no package state `ready`.
- `включи совместную работу`, `включи многопользовательский режим`, `мигрируй на веточную работу` and `переведи documents на работу через ветки` mean the migration procedure in `core/collaboration.md`. Ask for a short analyst id once. If local work exists, ask for exactly one feature before calling `collaboration.py migrate`; never guess its ownership.

## Primary workflow rule

Treat workflow mode as a hard guardrail.

- Do not change artifacts outside the active mode unless the user explicitly asks for a mode switch.
- If the requested change belongs to another mode, switch mode first or ask the user to confirm the switch.

## Canonical distinctions

Intake templates live in `templates/intake/`. Use them before scaffolding a new feature from an external folder or an unstructured initiative.

Requirement templates live in `templates/requirements/`. Use them as the active template source when writing or updating requirement packs.

- `planning story` is a planning and estimation unit only.
- `implementation task` is an execution tracking unit only.
- They are related, but they are not the same artifact.

## Delivery stages

- Read `core/delivery-stages.md` before authoring, reviewing, delivering or closing a business delivery stage: accepted feature -> business delivery stage -> revision. Only the analyst approves scope; stages target sequential useful outcomes, never technical slices or BE/FE contours.
- Keep one authored `features/<feature>/requirements.md` for the current approved scope, with one plain `Этап поставки: stage-1` line in `Границы` using the current `stage_id`. Keep the stage registry in `requirements-state.json`, without requirement text copies; future scope is tentative backlog or archive, not a second normative target document.
- Publish only the current stage. The `Границы` section must contain the registered one-line `title` and `goal` verbatim. Preserve global `revisions/NNN` and stable `return_id`; revisions carry `stage_id`, `stage_revision`, the identity snapshot `stage` and `stage_sha256`. Audit binds both the file and stage snapshot. A correction stays in the same stage; a next stage requires an explicit analyst decision after the previous stage is closed. Never include residual scope automatically.
- Closing requires the current detailed `reviewed` summary covering every input `REQ-*` and explicit disposition of all residual scope; `unknown` or `investigate` blocks closure. Zero implementation may be closed only with an explicit decision on the entire scope. `completed` summary, acceptance, deployment and stage closure are distinct.
- Verify next-stage dependencies against previous implementation, verification and deployment facts. Omitted requirements do not repeal deployed behavior; any change or removal must be explicit. Preserve old inputs and returns; never rebind legacy to a stage automatically. Parallel stages are unsupported.
- Authoring review is allowed in the feature branch. Delivery audit requires accepted current `main`, finished collaboration and `require-main-for-delivery`, followed by all three audit levels and explicit confirmation. A pending publication branch is not delivery; PR/MR creation and acceptance remain human actions.
- Interpret `готовим первый этап`, `готовим следующий этап` and `закрыть этап` through the command catalog and `core/delivery-stages.md`. The agent runs internal `stage-status`, `start-stage` and `close-stage`; required `--analyst-confirmed` for start/close records only an explicit analyst decision. Registration preserves scope intent, but does not approve the whole document or confirm its audit. Follow the fail-closed legacy rule; never invent a migration command.
- Older clients must not use the new requirements state; update the harness before continuing. Never downgrade the state schema to bypass stage gates.

## Requirements

- Author requirements in Russian. Keep English only for exact code, paths, API and database identifiers, enum values, formats, fixed product names, and necessary technical terms.
- Root requirements are authored in the resolved delivery `requirements.md`. For OpenSpec, also derive the single `sdd/` bundle under `core/sdd-input.md`; do not create independent slices, contour detail packs, preliminary developer tasks or exchange revisions during authoring.
- On an explicit one-time migration from the superseded ISO-shaped document, rename the former root to `requirements_iso.md`, create the new root from the compact template, and then treat the archive as immutable history. Never send `requirements_iso.md` or use it as the authored source.
- Before editing an existing feature, run `requirementsctl.py status`. If it reports an unrecorded divergence from the last published revision, do not guess its origin: ask whether it came from analyst initiative or a registered developer result and record that answer first.
- After every root requirement change, record its origin with `scripts/requirementsctl.py record-change`: `analyst` for an analyst-initiated change or `developer-result` with the stable `return_id` for accepted developer feedback.
- A `developer-result` change never creates or offers an exchange revision. An analyst-initiated change after an existing publication may produce one offer to prepare a new revision. Record the offer before asking; if declined, persist the refusal and do not ask again until an explicit preparation command.
- New root documents follow the readable system specification contract in `core/requirements-profile.md`; the ISO-shaped and former sequential profiles are no longer used for new delivery revisions.
- Compact `requirements.md` must not contain `Статус`. Use `requirements-state.json` for authoring and audit state and exchange `manifest.json` for delivery state.
- Requirement prose follows `core/requirements-wording.md`. Use explicit quantities and named referents; every scenario must identify a concrete state, event and observable result. Run `validate-requirements-wording.py` after substantive edits and before showing the document as checked.
- Keep the authored business contract in requirements.md with stable REQ identifiers and Russian scenarios. For OpenSpec delivery follow core/sdd-input.md: the analyst derives proposal and delta specs in the selected delivery's sdd/ from requirements and verified code/main specs; developers own design/tasks. Never write into working code OpenSpec roots from the analyst workspace.
- Detect impact on neighboring features, include required neighboring work in the current requirements, and record deferred propagation in `planning/consistency-backlog.md` inside the analytical project.
- Never invent a business rule from code. Code observations are commit-bound technical evidence.
- Only the user-owner may approve requirements or plans.

## Developer handoff

- Analyst-side return review must independently inspect available code under core/code-inspection.md and follow the self-service review procedure in core/developer-handoff.md. Preserve developer returns; keep our evidence, scenario assessments and analyst decisions separately. A return on another branch and later target-branch changes are normal. Ask development only for evidence unavailable locally, never for cosmetic report corrections; analyst decisions govern behavior and residual scope.

- Read core/sdd-input.md for OpenSpec input preparation. The requirements mode may write derived sdd/ before accepted-main audit, in the owning feature branch. Record SDD-only changes with record-change too. Audit and confirmation bind the entire bundle; any change invalidates them. Registered code read access is required to verify the source even for analytics fallback. Receiver --apply belongs only to the developer workspace.

- The analyst with product-owner authority approves the current delivery scope; developer SDD owns technical decomposition and must not silently reduce that scope.
- Review final results per `REQ-*` under `core/developer-handoff.md`, separating implementation, verification, analyst acceptance and deployment. Record detailed decisions with `record-processed --decision reviewed --review-file ...`; receipt and report completion are not business acceptance. Baseline records deployed facts, including rejected deviations with limitations; accepted scope and residual follow-up are independent decisions.
- Treat every documented delivery synonym as a two-stage action. First run all three audit levels in `core/requirements-audit.md`: individual rules, cross-requirement system reasoning and delivery readiness. Repair only meaning-preserving issues, ask one semantic question at a time, recheck affected relations after each answer, then rerun all three levels over the complete document. Show the final audit report and request explicit confirmation. Do not create or publish a revision before that confirmation.
- Record the completed audit with `requirementsctl.py record-audit`. Only an analyst reply that explicitly confirms both the shown audit and transfer authorizes `requirementsctl.py confirm-audit`; silence, an earlier transfer command, or approval of the requirements document itself is not confirmation of the audit.
- After confirmation, prepare the unchanged audited requirements and SDD input with manifest state `sent`. For code, push only a separate review branch, never the target branch; `awaiting-merge` is not delivery. The human creates and accepts the PR/MR. Repeat `prepare` after acceptance and call `mark-published` only with `publication_confirmed=true`; analytics fallback records local placement instead. If requirements or any SDD input changes after the audit, repeat the audit and confirmation.
- Use only registered `requirements-exchange.py prepare` for publication. New review branch aliases are bounded to 48 ASCII bytes under `core/naming.md`; full packet identity remains in the manifest. Never construct a branch name manually or push/merge the target branch to work around server rejection. Resume existing legacy branches without duplication.
- Send one immutable requirements.md plus the audited sdd/ proposal/spec bundle under the same requirements-exchange revision; manifest schema 5 binds all files. Use begin-preparation --input-profile openspec-spec-driven-v1 for new OpenSpec handoffs. Legacy requirements-only inputs remain readable; do not downgrade an SDD delivery. Do not create developer design/tasks.
- The receiver compares the exact input with its code and main specs, accepts analyst proposal/spec unchanged, then creates design/tasks in the appropriate backend/frontend OpenSpec roots. New receipts use schema 2 with sdd_sha256. Legacy inputs retain their original receipt and decomposition process. Mixed backend/frontend tasks are forbidden; one REQ may map to multiple contour tasks.
- Developers first acknowledge the exact revision and checksum with immutable `returns/receipt.json`, then return their already agreed decomposition in `returns/tasks.md`, per-task factual results in `returns/tasks/<task-id>.md`, and final `REQ-*` coverage in `returns/summary.md`. A new revision always requires its own receipt; analyst review never gates development.
- Preserve every sent input revision and its returns as immutable history.
- Always report the actual destination: remote code branch and repository path, or the absolute reserve path in role `analytics`, plus the revision number.
- Never create a ZIP unless the user explicitly requests it. A requested transport ZIP belongs only in `~/Downloads`, never in a repository.

## Prototype stack

Use React + MUI without a build step unless a project override explicitly says otherwise.

## LLM contract

`core/llm-contract.md` is the canonical CLI-neutral contract for Codex, Claude, Qwen, VSCodium agents, and similar assistants. Follow it before applying mode-specific rules.

## Companion policies

Files `core/agent-delegation.md`, `core/skills-policy.md` and `core/tooling-policy.md` define how an LLM should use delegation, reusable skills, and tools within this workflow.

## Consistency backlog

When a local change affects neighboring requirements, baseline artifacts, or prototypes and cannot be fully propagated immediately, record it in `PROJECT_ROOT/planning/consistency-backlog.md`.

## Command catalog

Use `templates/workflow/command-catalog.template.md` to interpret short workflow commands like `делаем требования`, `обнови реальный прогресс`, `актуализируй прототипы`, or `промоуть в baseline`.

Use `templates/workflow/command-cheatsheet.template.md` as the preferred quick-reference list of ready-to-send Russian prompt phrasings.

## Context and research

Context summaries, checkpoints and research files are internal harness operations, not extra commands the user must remember.

- Use `core/context-policy.md` to decide when to create or refresh context summaries and checkpoints.
- Use `core/research-policy.md` to run role-based research for large features, prototypes, development handoff, implementation planning and QA checks.
- Treat `.research/`, context summaries and external memory as auxiliary. Accepted findings must be transferred into the authoritative planning, requirements, prototype, execution, release or baseline artifacts.

## Analyst code inspection

- Use `core/code-inspection.md` when the analyst asks to inspect code or when current implementation facts are needed for planning or requirements.
- Start every product-code question with `workspace.py project-root`, then `code-inspect.py route PROJECT_ROOT` (scripts under HARNESS_ROOT). Use its registered absolute root and choose one contour before begin/locate/verify. Never infer code absence from a harness search or guess a clone path. Zero matches mean only no match for this query in this contour at this commit. Answer in Russian with the inspected commit and file references. An ad hoc code question does not start feature work.
- Resolve role `code` through `.workspace-state/code-repos.json`; never require the user to provide a path in each prompt.
- Treat role `code` as strictly read-only during inspection. Record its branch, commit, configuration and worktree state before inspection and verify that they are unchanged afterward. Do not fetch, pull, switch, build, format, generate, install, edit, commit or push there; protected pull is a separate workspace operation completed before inspection.
- Inspect one contour at a time. Read that contour's local instructions, locate exact identifiers, then open only matched modules and nearby tests, contracts or migrations.
- Code observations are commit-bound auxiliary evidence, not automatic business requirements or baseline updates.

## Task tracker reading

- `прочитай задачи из трекеров`, `проверь задачи в трекерах`, `покажи текущее состояние по трекерам` and close equivalents mean the read-only workflow in `core/tracker-reading.md`.
- `актуализируй задачи`, `актуализируй Гант` and close equivalents use the same collection workflow with intent `update-planning`; no plan change is allowed before successful reconciliation returns `planning_application_allowed: true`.
- For actualization, emit the verified tracker report as a separate verbatim message, then continue through `planning_update.next_action` and `core/tracker-actualization.md` to execution review, confirmed updates and `--actual-only` verification. Read-only requests have no such continuation. MCP availability is installation-specific, never inferred from the operating system.
- Before editing execution registries, run `execution-preview` for that same run and confirmed feature/quarter. It scans all root and legacy registries for exact external-key ownership, including outside the selection. Resolve every blocker; never infer owners from key ranges, invent slices, or remove duplicates by repeated generation. Dirty registry approval requires the analyst to review the exact version, then `--reviewed-registry PATH SHA256 --expected-head COMMIT --analyst-confirmed`; it never bypasses ownership or role conflicts.
- The analyst-specified provider is always read first. The main agent follows the current machine-returned `next_action` and performs tracker MCP calls itself in this protocol. The separate registered read-only check in `core/agent-delegation.md` has its own bounded scope.
- Normalize `SP`, story points and person-days to `story-points` using `1 SP = 1 person-day`. Use only SberTrek estimates. Infer AN/BE/FE from one unambiguous prefix only when no role estimate exists; never count a general estimate again after role decomposition.
- Treat epic and release as independent grouping dimensions. Never infer that an epic equals an analytical feature without an explicit mapping.
- Current completed and excluded statuses remain authoritative. This protocol does not read history, so any lifecycle fact requiring an assignment handoff remains `unknown` and is disclosed as `history-not-collected`.
- Run the linear collection protocol `config-status -> begin -> (next_action MCP call -> ingest)* -> reconcile`, then follow its next action. Use `result-status` to reread the verified result. One user request owns one run. Never create another run, choose another query or use a subagent while it is unfinished.
- Pass each full MCP JSON to `ingest` with its returned `step_id`; never reconstruct cards or edit raw responses. A missing card does not prove deletion.
- A failed ingest remains active and retryable. Correct the full response and retry the same `step_id`; do not abandon the run, start another run or present tracker facts manually. Missing `created_at` or `updated_at` is a visible limitation, not a collection failure.
- The tracker report exposes every populated role estimate as a source work item `<tracker-key>/<role>`. Application first maps it to confirmed execution work: AN and QA belong to the feature, and an FE card's QA estimate must not duplicate existing QA. Preserve internal IDs and independent QA facts; never create per-card AN work merely because development is still assigned to an analyst. A base tracker-key reference in actualization expands to its mapped role work items.
- Follow `core/tracker-lifecycle.md` for agreed assignment/status history semantics. Developer-to-QA handoff closes development; QA-to-developer return continues QA without reopening development. Feature QA closes when every confirmed QA member is complete or the analyst explicitly confirms completion. The pure calculation module is not a verified SberTrek history adapter and does not authorize collecting history or changing saved runs.
- Strip square brackets from role prefixes before generating a work item label: `[FE] Name` becomes `FE Name`.
- Present only the exact `response_contract.text` from `result-status`; never recount from MCP responses or result files. Its final list must expose every populated role estimate as a separate `<tracker-key>/<role>` task, so a QA estimate is visibly a separate QA task. The read command may write only ignored runtime artifacts under `.workspace-state/tracker-runs/` and must not change trackers, `PROJECT_ROOT`, requirements, plans, actual-progress or Git state.

## Repository exchange policy

- Follow `core/repository-exchange.md` for all operations between `changeswork-copy` and `documents`.
- Do not use `rsync`, file copying, force push, automatic conflict resolution, or destructive cleanup as a substitute for Git merge.

## Executable harness

- Run `python3 scripts/harnessctl.py doctor "$PROJECT_ROOT"` before broad workflow changes.
- Use `python3 scripts/harnessctl.py session-brief "$PROJECT_ROOT"` for progressive context disclosure.
- Approved quarter and commander plans are immutable planning baselines.
- Route later scope into task candidates and actual-progress instead of rewriting an approved plan.

## Requirements language

- Write requirement prose in Russian.
- Keep English only for exact code, paths, API/database identifiers, enum values, and fixed external-system names.
- Prefer a Russian explanation before an unavoidable special term.
- Run `python3 scripts/validate-language.py "$PROJECT_ROOT"` for changed requirements before completion.
- Run `python3 scripts/validate-requirements-profile.py "$PROJECT_ROOT"` for changed root documents that use the profile marker.
- Run `python3 scripts/validate-requirements-wording.py "$PROJECT_ROOT"` for changed profiled requirements. A successful script result never replaces the isolated-reader review from `core/requirements-wording.md`.

## Передача по явному решению аналитика

Если аналитик явно просит передать текущий пакет без аудита и сверки с кодом,
приоритет имеет `core/analyst-decision-delivery.md`: одна команда
`requirements-exchange.py send-by-decision`, без предварительных main gate,
record-change, аудитов и отмены прежнего кандидата. Разрешение повторно не
запрашивать. Обычный маршрут остаётся для передачи без такого решения.

## Заказчики и трудозатраты

Следуй `core/customer-accounting.md`: у каждой поставки явно указан заказчик в
`planning/customers.json` и паспорте. Неизвестные связи не угадывай. Разделяй оценки
и фактические человеко-дни; для отчёта по заказчикам сохраняй проверяемую выборку,
основание периода и покрытие. Не приписывай разработку владельцу карточки QA/AN.

## Product knowledge and future directions

- For product overviews, presentations and ontology updates, follow `core/ontology.md`; read the project ontology index and a bounded topic bundle before opening primary sources.
- Maintain future directions under `planning/roadmap/` by `core/roadmap.md`. A prototype decision is not a release, approved budget or committed date. Keep deferred/cancelled/replaced plans and decision history explicit.
- After requirements, prototype or release changes, review affected ontology cards and sources. Never refresh hashes in place of substantive review or promote baseline through a summary update.

## Связь коммитов с задачами

Правило задач коммитов: `core/analysis-task-traceability.md` и `core/commit-task-resolution.md`.
Аналитик выбирает эпик владельца; GigaCode через MCP находит или создаёт `suit="task"`
с префиксом `[SA][PR]`, `[PLANNING_QUARTER]`, `[BASELINE]` или `[CONTEXT] по виду работы.
Квартал имеет свой эпик планирования, который запрашивается при начале планирования
текущего или будущего квартала. Baseline/context поставки относятся к её эпику,
вне поставок относятся к квартальному. Без разрешённой задачи коммит запрещён.
Ключи обязательны в коммитах, но не в заголовках PR. Отдельная обвязка исключена.

PR/MR связывается со всеми задачами из его коммитов. Ключи в заголовке и описании PR необязательны; используй смысловой заголовок.

При «синкани репы» следуй `core/repository-exchange.md`: source-импорт также требует
подтверждённых задач поставок и квартального планирования. Переноси согласованные
связи из source; при `awaiting-analysis-task` выполни `resolve-commit-task` на Mac,
разреши задачу через MCP по core/commit-task-resolution.md и повтори sync. До ответа не коммить и не push.

Поиск и создание задач коммитов выполняются после config-status по `core/commit-task-resolution.md`, отдельно от read-only протокола сбора исполнения; новый execution-run для них не нужен.

## Дефекты и уточнённые правила актуализации

Исключение из отбора по префиксам: `suit="bug"` с подтверждённым назначением
разработчику учитывается по `core/defect-tracking.md`, только в estimates-only.
Состояние разработки определяется по `core/tracker-lifecycle.md`: назначение
не начинает работу, «В работе» начинает, ревью завершает разработку на 100%.
Разбиение QA считается от полного состава фичи по `core/tracker-release.md`,
а дробная загрузка и зависимости прогноза по `core/tooling-policy.md`.

## Запрос задачи при синхронизации

При `awaiting-analysis-task` учитывай `task_requests` по `core/receiver-tasks.md` и продолжай штатный `resolve-commit-task` по `core/commit-task-resolution.md`. Запрос из source сохраняет поручение и идентичность работы, но не заменяет подтверждённый эпик и проверенную связь задачи схемы 2.
