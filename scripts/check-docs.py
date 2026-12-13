"""Check maintained document entry points and their local file links."""
import json
from pathlib import Path, PurePosixPath
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT=Path(__file__).resolve().parents[1]
PRIORITY=['README.md','docs/changelog.md','AGENTS.md','docs/architecture.md','docs/installation.md','docs/configuration.md','docs/usage.md','docs/operations.md','docs/contributing.md','docs/security.md','docs/repository-layout.md','docs/maintenance-audit.md']
PRIORITY += ['docs/platform-adapters.md','docs/zh-CN/platform-adapters.md']
PRIORITY += ['docs/store-status-home.md','docs/zh-CN/store-status-home.md']
PRIORITY += ['docs/emag-playbooks.md','docs/zh-CN/emag-playbooks.md','docs/emag-market-research.md','docs/zh-CN/emag-market-research.md']
PRIORITY += [f'docs/zh-CN/{name}.md' for name in ('readme','architecture','installation','configuration','usage','operations')]
PRIORITY += ['docs/upstream-sync.md', 'docs/zh-CN/upstream-sync.md',
             'docs/upstream-review-20261201.md', 'docs/zh-CN/upstream-review-20261201.md',
             'docs/upstream-review-20261214.md', 'docs/zh-CN/upstream-review-20261214.md',
             'docs/ci.md', 'docs/zh-CN/ci.md', 'docs/source-workflows.md', 'docs/zh-CN/source-workflows.md']


def check_review_metadata(root=ROOT):
    errors=[]
    try:
        value=json.loads((root/'configs/upstream-review.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return ['Review checkpoint is missing or invalid JSON']
    if not isinstance(value, dict) or type(value.get('schema_version')) is not int or value['schema_version'] != 1:
        return ['Unsupported review checkpoint schema']
    for key in ('reviewed_through', 'integration_commit'):
        if not isinstance(value.get(key), str) or not re.fullmatch(r'[0-9a-f]{40}', value[key]):
            errors.append(f'Review checkpoint requires a full commit SHA: {key}')
    try:
        repository=urlsplit(value.get('upstream_repository', ''))
        valid=(repository.scheme == 'https' and repository.hostname and repository.path.strip('/')
               and not repository.username and not repository.password and not repository.query and not repository.fragment)
    except (ValueError, TypeError):
        valid=False
    if not valid:
        errors.append('Review repository must be an HTTPS URL without credentials')
    ref=value.get('upstream_ref')
    if not isinstance(ref, str) or not re.fullmatch(r'refs/heads/[A-Za-z0-9_./-]+', ref):
        errors.append('Review checkpoint must reference an upstream branch')
    for key in ('review_record', 'policy'):
        name=value.get(key)
        if (not isinstance(name, str) or '\\' in name or PurePosixPath(name).is_absolute()
                or '..' in PurePosixPath(name).parts or not name.endswith('.md')
                or not (root/name).resolve().is_relative_to(root.resolve()) or not (root/name).is_file()):
            errors.append(f'Review checkpoint document must exist within the repository: {key}')
    return errors


def check():
    errors=[]
    for name in PRIORITY:
        path=ROOT/name
        if not path.is_file():errors.append(f'Missing document: {name}');continue
        text=re.sub(r'```.*?```','',path.read_text('utf-8'),flags=re.S)
        for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)',text):
            target=target.strip().split('#',1)[0]
            if not target or '://' in target or target.startswith(('mailto:','data:')):continue
            if not (path.parent/unquote(target)).is_file():errors.append(f'{name}: missing link target {target}')
    return errors + check_review_metadata()


if __name__=='__main__':
    issues=check()
    for issue in issues:print(issue,file=sys.stderr)
    if issues:raise SystemExit(1)
    print(f'Document links and review metadata passed for {len(PRIORITY)} maintained entry points.')
