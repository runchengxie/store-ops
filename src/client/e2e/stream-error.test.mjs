import test from 'node:test';
import assert from 'node:assert/strict';
import { build } from 'esbuild';

const bundle = await build({ entryPoints: ['src/lib/turnStream.ts'], bundle: true, write: false, format: 'esm' });
const { createTurnStream } = await import(`data:text/javascript;base64,${Buffer.from(bundle.outputFiles[0].text).toString('base64')}`);

test('model errors retain streamed evidence and mark the turn failed without followups', () => {
  let frame;
  globalThis.window = { requestAnimationFrame: cb => { frame = cb; return 1; }, cancelAnimationFrame: () => { frame = null; } };
  const turn = { text: '', segments: [] };
  const stream = createTurnStream({
    patch: p => Object.assign(turn, typeof p === 'function' ? p(turn) : p),
    notify() {}, setFileChanges() {}, setTodos() {}, setCtxUsage() {},
  });
  stream.handlers.onToken('Evidence already received');
  stream.handlers.onError?.({ error: 'quota exceeded', error_label: 'Quota', hint: 'Check provider quota' });
  stream.finish();
  assert.equal(turn.failed, true);
  assert.equal(turn.segments[0].text, 'Evidence already received');
  assert.match(turn.text, /Quota/);
  assert.match(turn.text, /Check provider quota/);
  assert.match(turn.text, /quota exceeded/);
  assert.equal(stream.text(), '');
  assert.equal(frame, null);
});

test('empty and string errors still produce readable failure text', () => {
  for (const error of ['', 'provider unavailable', { detail: 'invalid model' }]) {
    const turn = { text: '' };
    const stream = createTurnStream({ patch: p => Object.assign(turn, typeof p === 'function' ? p(turn) : p),
      notify() {}, setFileChanges() {}, setTodos() {}, setCtxUsage() {} });
    stream.handlers.onError?.(error);
    assert.equal(turn.failed, true);
    assert.ok(turn.text.length > 0);
    assert.equal(stream.text(), '');
  }
});

test('model errors remain terminal after trailing tokens, final text and replay boundaries', () => {
  const turn = { text: '' };
  const stream = createTurnStream({ patch: p => Object.assign(turn, typeof p === 'function' ? p(turn) : p),
    notify() {}, setFileChanges() {}, setTodos() {}, setCtxUsage() {} });
  stream.handlers.onError?.('terminal provider error');
  stream.handlers.onToken('trailing token');
  stream.handlers.onFinal({ text: 'trailing final' });
  stream.handlers.onLiveBegin?.({});
  stream.finish();
  assert.equal(turn.text, 'terminal provider error');
  assert.equal(turn.failed, true);
  assert.equal(stream.text(), '');
  assert.equal(stream.failed(), true);
});
