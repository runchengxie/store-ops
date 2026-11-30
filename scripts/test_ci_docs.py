"""Regression tests for the dependency-free documentation/metadata CI gate."""
import json
from pathlib import Path
import runpy
import tempfile
import unittest

CHECK = runpy.run_path(str(Path(__file__).with_name('check-docs.py')))


class ReviewMetadataTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix='store-ops-ci-docs-')
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        (self.root / 'configs').mkdir()
        (self.root / 'docs').mkdir()
        for name in ('review.md', 'policy.md'):
            (self.root / 'docs' / name).write_text('Documentation', encoding='utf-8')
        self.metadata = {
            'schema_version': 1, 'upstream_repository': 'https://github.com/example/upstream.git',
            'upstream_ref': 'refs/heads/main', 'reviewed_through': 'a' * 40,
            'integration_commit': 'b' * 40, 'review_record': 'docs/review.md', 'policy': 'docs/policy.md',
        }

    def check(self):
        (self.root / 'configs/upstream-review.json').write_text(json.dumps(self.metadata), encoding='utf-8')
        return CHECK['check_review_metadata'](self.root)

    def test_valid_checkpoint_passes(self):
        self.assertEqual(self.check(), [])

    def test_missing_invalid_and_short_commit_values_fail(self):
        for field in ('reviewed_through', 'integration_commit'):
            for value in (None, 'e577721', 'z' * 40, ''):
                with self.subTest(field=field, value=value):
                    self.metadata[field] = value
                    self.assertTrue(self.check())

    def test_repository_credentials_and_non_branch_refs_fail(self):
        self.metadata['upstream_repository'] = 'https://token@github.com/example/upstream.git'
        self.assertTrue(self.check())
        self.metadata['upstream_repository'] = 'http://example.invalid/repo.git'
        self.assertTrue(self.check())
        self.metadata['upstream_repository'] = 'https://github.com/example/upstream.git'
        self.metadata['upstream_ref'] = 'refs/tags/v1'
        self.assertTrue(self.check())

    def test_missing_and_escaping_document_references_fail(self):
        for value in ('docs/missing.md', '../outside.md', '/absolute.md', '..\\outside.md'):
            with self.subTest(value=value):
                self.metadata['review_record'] = value
                self.assertTrue(self.check())

    def test_unsupported_schema_and_malformed_json_fail(self):
        self.metadata['schema_version'] = 2
        self.assertTrue(self.check())
        (self.root / 'configs/upstream-review.json').write_text('{broken', encoding='utf-8')
        self.assertTrue(CHECK['check_review_metadata'](self.root))


if __name__ == '__main__':
    unittest.main()
