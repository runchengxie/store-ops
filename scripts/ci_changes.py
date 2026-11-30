"""Select CI jobs from a complete local Git diff and validate their results."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import subprocess
import sys

GROUPS = ('backend', 'frontend', 'migration', 'powershell', 'supervisor')
JOBS = {
    'lint': 'backend', 'server': 'backend', 'app-tests': 'backend',
    'migrate-cross-platform': 'migration', 'migrate-restore-windows': 'migration',
    'powershell-syntax': 'powershell', 'client': 'frontend', 'supervisor': 'supervisor',
}
BRIDGE_PATHS = {
    'src/server/app/supervisor_bridge.py',
    'src/server/app/services/supervisor_bridge.py',
    'src/server/app/services/automation_control.py',
    'src/server/tests/test_supervisor_bridge.py',
}


def classify(paths: list[str], force_full: bool = False) -> dict:
    selected = dict.fromkeys(GROUPS, False)
    full = force_full
    for path in paths:
        dependency = (path.startswith('src/server/requirements')
                      or Path(path).name in {'package.json', 'package-lock.json', 'pnpm-lock.yaml', 'yarn.lock',
                                            '.npmrc', 'pyproject.toml', 'poetry.lock', 'uv.lock',
                                            'Pipfile', 'Pipfile.lock', 'go.mod', 'go.sum'})
        if dependency or path.startswith('.github/workflows/') or path == 'docs/version':
            full = True
        elif (path in {'README.md', 'AGENTS.md', 'configs/upstream-review.json',
                       'scripts/check-docs.py', 'scripts/test_ci_docs.py'}
              or (path.startswith('docs/') and Path(path).suffix.lower() in
                  {'.md', '.png', '.jpg', '.jpeg', '.svg', '.webp', '.gif'})
              or (path.startswith('.github/') and path.endswith('.md'))):
            continue
        elif path.startswith('src/client/'):
            selected['frontend'] = True
        elif path.startswith('src/server/') and not path.endswith('.md'):
            selected['backend'] = True
            selected['migration'] |= (path.startswith(('src/server/app/core/', 'src/server/app/services/'))
                                      or any(word in path for word in ('backup', 'migrat', 'layout', 'config')))
            selected['supervisor'] |= path in BRIDGE_PATHS
        elif path.startswith('src/supervisor/'):
            selected['supervisor'] = True
        elif path == 'configs/server-ruff.toml':
            selected['backend'] = True
        else:
            # New/unclassified paths must never silently turn off checks.
            full = True
    if full:
        selected = dict.fromkeys(GROUPS, True)
    matrix = ([{'os': runner, 'python': version}
               for runner in ('ubuntu-latest', 'windows-latest') for version in ('3.11', '3.12')]
              if full else [{'os': 'ubuntu-latest', 'python': '3.11'},
                            {'os': 'windows-latest', 'python': '3.12'}])
    return {**selected, 'full_matrix': full, 'server_matrix': {'include': matrix}}


def changed_paths(event_name: str, event: dict, root: Path) -> list[str]:
    def git(*args):
        return subprocess.check_output(['git', '-C', str(root), *args])
    if event_name == 'pull_request':
        before = event['pull_request']['base']['sha']
        after = event['pull_request']['head']['sha']
    elif event_name == 'push':
        before, after = event['before'], event['after']
    else:
        raise ValueError('No incremental diff is defined for this event')
    for revision in (before, after):
        if not re.fullmatch(r'[0-9a-fA-F]{40}', revision) or revision == '0' * 40:
            raise ValueError('Missing or invalid comparison revision')
    if event_name == 'pull_request':
        before = git('merge-base', before, after).decode('ascii').strip()
    raw = git('diff', '--no-renames', '--name-only', '-z', before, after, '--')
    return [os.fsdecode(path) for path in raw.split(b'\0') if path]


def result_errors(needs: dict) -> list[str]:
    errors = []
    changes = needs.get('changes', {})
    if changes.get('result') != 'success':
        errors.append('Change selection did not succeed')
    outputs = changes.get('outputs', {})
    for group in GROUPS:
        if outputs.get(group) not in {'true', 'false'}:
            errors.append(f'Missing or invalid selection: {group}')
    if needs.get('docs', {}).get('result') != 'success':
        errors.append('Documentation and metadata checks did not succeed')
    for job, group in JOBS.items():
        actual = needs.get(job, {}).get('result')
        if outputs.get(group) == 'true' and actual != 'success':
            errors.append(f'Selected job {job}: {actual}')
        elif actual not in {'success', 'skipped'}:
            errors.append(f'Job {job}: {actual}')
    return errors


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in {'select', 'result'}:
        raise SystemExit('Usage: ci_changes.py select|result')
    if sys.argv[1] == 'result':
        errors = result_errors(json.loads(os.environ['NEEDS_JSON']))
        print('\n'.join(errors) if errors else 'All selected CI checks passed')
        return int(bool(errors))
    event_name = os.environ['GITHUB_EVENT_NAME']
    force = os.environ.get('FORCE_FULL', '').lower() == 'true' or event_name in {'schedule', 'workflow_dispatch'}
    paths = []
    if not force:
        try:
            event = json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text(encoding='utf-8'))
            paths = changed_paths(event_name, event, Path.cwd())
        except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
            print(f'::warning::Cannot derive the complete diff; running full CI ({type(exc).__name__})')
            force = True
    selected = classify(paths, force)
    with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as output:
        for key, value in selected.items():
            output.write(f'{key}={json.dumps(value, separators=(",", ":"))}\n')
    summary = f'## CI selection\n\nChanged paths: {len(paths)}; full matrix: {selected["full_matrix"]}\n\n'
    summary += '| Check family | Selected |\n| --- | --- |\n'
    summary += ''.join(f'| {group} | {selected[group]} |\n' for group in GROUPS)
    with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as report:
        report.write(summary)
    print(json.dumps(selected, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
