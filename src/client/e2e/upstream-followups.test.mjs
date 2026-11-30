import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import ts from 'typescript';

async function load(file) {
  const source = readFileSync(new URL(file, import.meta.url), 'utf8');
  const { outputText } = ts.transpileModule(source, { compilerOptions: {
    module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022,
  } });
  return import(`data:text/javascript;base64,${Buffer.from(outputText).toString('base64')}`);
}

test('preview strips only complete leading frontmatter and preserves the source', async () => {
  const { markdownPreview } = await load('../src/lib/markdownPreview.ts');
  const source = '---\nprivate: example\n---\n# Heading\n\n**Text**';
  assert.equal(markdownPreview(source), '# Heading\n\n**Text**');
  assert.equal(source, '---\nprivate: example\n---\n# Heading\n\n**Text**');
  assert.equal(markdownPreview('---\r\nkey: value\r\n---\r\nBody'), 'Body');
  assert.equal(markdownPreview('---\nkey: value\n---'), '');
  assert.equal(markdownPreview('---\n---\nBody\n---\nMore'), 'Body\n---\nMore');
  assert.equal(markdownPreview('---\r\n---\r\nBody\r\nNext'), 'Body\r\nNext');
  for (const raw of ['', '# Plain', '---\nunclosed', '---\nkey: value\n---suffix\nBody', '# Intro\n---\ntext']) {
    assert.equal(markdownPreview(raw), raw);
  }
});

test('terminal dates stay readable for empty, invalid, current and past years', async () => {
  const { formatTerminalTime } = await load('../src/lib/terminalTime.ts');
  const now = new Date(2026, 10, 30);
  assert.equal(formatTerminalTime(null, now), '-');
  assert.equal(formatTerminalTime('', now), '-');
  assert.equal(formatTerminalTime('not-a-timestamp', now), 'not-a-timestamp');
  assert.equal(formatTerminalTime(new Date(2026, 0, 2, 3, 4).toISOString(), now), '01-02 03:04');
  assert.equal(formatTerminalTime(new Date(2025, 0, 2, 3, 4).toISOString(), now), '2025-01-02 03:04');
});
