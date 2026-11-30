"""Routing and result-gate regressions; no application services are started."""
from pathlib import Path
import os
import subprocess
import tempfile
import unittest

from ci_changes import changed_paths, classify, result_errors


class RoutingTests(unittest.TestCase):
    def test_docs_only_keeps_application_jobs_off(self):
        selected = classify(['README.md', 'docs/zh-CN/usage.md', 'configs/upstream-review.json'])
        self.assertFalse(any(selected[key] for key in ('backend', 'frontend', 'migration', 'powershell', 'supervisor')))

    def test_frontend_only_keeps_backend_off(self):
        selected = classify(['src/client/src/App.tsx'])
        self.assertTrue(selected['frontend'])
        self.assertFalse(selected['backend'])
        self.assertFalse(selected['migration'])

    def test_backend_default_matrix_covers_both_platforms_and_version_endpoints(self):
        selected = classify(['src/server/app/routers/health.py'])
        self.assertTrue(selected['backend'])
        self.assertFalse(selected['frontend'])
        self.assertEqual(selected['server_matrix']['include'], [
            {'os': 'ubuntu-latest', 'python': '3.11'},
            {'os': 'windows-latest', 'python': '3.12'},
        ])

    def test_data_and_layout_code_also_runs_migration(self):
        for path in ['src/server/app/core/backup.py', 'src/server/app/core/layout.py',
                     'src/server/app/services/console_sessions.py', 'src/server/tests/test_backup.py']:
            with self.subTest(path=path):
                selected = classify([path])
                self.assertTrue(selected['backend'])
                self.assertTrue(selected['migration'])

    def test_supervisor_and_bridge_consumers_are_covered(self):
        for path in ['src/supervisor/internal/runner/runner.go',
                     'src/server/app/services/supervisor_bridge.py',
                     'src/server/app/services/automation_control.py',
                     'src/server/app/supervisor_bridge.py', 'src/server/tests/test_supervisor_bridge.py']:
            with self.subTest(path=path):
                self.assertTrue(classify([path])['supervisor'])

    def test_ci_dependencies_unknown_and_runtime_metadata_use_full_checks(self):
        for path in ['.github/workflows/ci.yml', 'scripts/ci_changes.py',
                     'src/client/package-lock.json', 'src/server/requirements.txt',
                     'src/supervisor/go.mod', 'docs/version', 'new-runtime-tool.txt',
                     'src/server/app/skills/instructions.md', 'scripts/install.ps1']:
            with self.subTest(path=path):
                selected = classify([path])
                for key in ('backend', 'frontend', 'migration', 'powershell', 'supervisor', 'full_matrix'):
                    self.assertTrue(selected[key], key)
                self.assertEqual(len(selected['server_matrix']['include']), 4)

    def test_full_mode_and_large_change_sets_have_no_path_limit(self):
        self.assertTrue(classify(['README.md'], force_full=True)['backend'])
        paths = [f'docs/note-{i}.md' for i in range(350)] + ['src/client/src/App.tsx']
        self.assertTrue(classify(paths)['frontend'])

    def test_new_dependency_formats_use_the_complete_suite(self):
        for path in ['src/server/pyproject.toml', 'src/client/pnpm-lock.yaml', 'src/client/.npmrc']:
            with self.subTest(path=path):
                self.assertTrue(classify([path])['full_matrix'])


class SelectionCliTests(unittest.TestCase):
    def select(self, event_name, event, force='false'):
        import json
        import sys
        with tempfile.TemporaryDirectory(prefix='store-ops-ci-event-') as directory:
            root = Path(directory)
            (root/'event.json').write_text(json.dumps(event), encoding='utf-8')
            env = {**os.environ, 'GITHUB_EVENT_NAME': event_name, 'FORCE_FULL': force,
                   'GITHUB_EVENT_PATH': str(root/'event.json'), 'GITHUB_OUTPUT': str(root/'output'),
                   'GITHUB_STEP_SUMMARY': str(root/'summary')}
            subprocess.run([sys.executable, str(Path(__file__).with_name('ci_changes.py')), 'select'],
                           env=env, check=True, capture_output=True)
            return dict(line.split('=', 1) for line in (root/'output').read_text(encoding='utf-8').splitlines())

    def test_scheduled_manual_and_release_modes_select_everything(self):
        for event, force in [('schedule', 'false'), ('workflow_dispatch', 'false'), ('push', 'true')]:
            selected = self.select(event, {}, force)
            self.assertEqual(selected['backend'], 'true')
            self.assertEqual(selected['full_matrix'], 'true')

    def test_missing_comparison_defaults_to_full_checks(self):
        selected = self.select('push', {'before': '0' * 40, 'after': 'a' * 40})
        self.assertEqual(selected['full_matrix'], 'true')


def needs_for(paths):
    selected = classify(paths)
    needs = {'changes': {'result': 'success', 'outputs': {
        key: str(selected[key]).lower() for key in ('backend', 'frontend', 'migration', 'powershell', 'supervisor')
    }}, 'docs': {'result': 'success'}}
    for job, group in [('lint', 'backend'), ('server', 'backend'), ('app-tests', 'backend'),
                       ('migrate-cross-platform', 'migration'), ('migrate-restore-windows', 'migration'),
                       ('powershell-syntax', 'powershell'), ('client', 'frontend'), ('supervisor', 'supervisor')]:
        needs[job] = {'result': 'success' if selected[group] else 'skipped'}
    return needs


class ResultTests(unittest.TestCase):
    def test_intentionally_skipped_jobs_pass(self):
        self.assertEqual(result_errors(needs_for(['README.md'])), [])

    def test_selected_job_skipped_failed_or_cancelled_fails(self):
        for state in ['skipped', 'failure', 'cancelled']:
            needs = needs_for(['src/server/app/routers/health.py'])
            needs['server']['result'] = state
            self.assertTrue(result_errors(needs), state)

    def test_classifier_failure_missing_outputs_and_unexpected_failures_fail(self):
        needs = needs_for(['README.md'])
        needs['changes']['result'] = 'failure'
        self.assertTrue(result_errors(needs))
        needs = needs_for(['README.md'])
        del needs['changes']['outputs']['frontend']
        self.assertTrue(result_errors(needs))
        needs = needs_for(['README.md'])
        needs['client']['result'] = 'failure'
        self.assertTrue(result_errors(needs))


class GitRangeTests(unittest.TestCase):
    def test_multi_commit_push_and_pr_ranges_include_both_sides_of_rename(self):
        with tempfile.TemporaryDirectory(prefix='store-ops-ci-git-') as directory:
            root = Path(directory)
            def git(*args):
                return subprocess.check_output(['git', '-C', directory, *args], text=True).strip()
            git('init', '-q')
            git('config', 'user.email', 'test@example.invalid')
            git('config', 'user.name', 'CI Test')
            (root / 'README.md').write_text('base', encoding='utf-8')
            (root / 'old name.txt').write_text('old', encoding='utf-8')
            git('add', '.')
            git('commit', '-qm', 'base')
            base = git('rev-parse', 'HEAD')
            git('mv', 'old name.txt', 'new name.txt')
            git('commit', '-qm', 'rename')
            (root / 'README.md').unlink()
            git('add', '-A')
            git('commit', '-qm', 'delete')
            head = git('rev-parse', 'HEAD')
            expected = {'README.md', 'old name.txt', 'new name.txt'}
            push = {'before': base, 'after': head}
            pr = {'pull_request': {'base': {'sha': base}, 'head': {'sha': head}}}
            self.assertEqual(set(changed_paths('push', push, root)), expected)
            self.assertEqual(set(changed_paths('pull_request', pr, root)), expected)


if __name__ == '__main__':
    unittest.main()
