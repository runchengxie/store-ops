/** Real App and synthetic SSE; never uses a live model or store. */
import assert from 'node:assert/strict';
import { mkdtemp, rm } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { WsCDP, chromeArgs, evaluate, waitFor } from './cdp.mjs';

const base = new URL(process.env.IVYEA_HARNESS_URL || 'http://127.0.0.1:5199/');
assert.ok(base.protocol === 'http:' && ['127.0.0.1', 'localhost'].includes(base.hostname));
const profile = await mkdtemp(path.join(os.tmpdir(), 'ivyea-stream-error-'));
let cdp, chrome;
try {
  ({ cdp, chrome } = await WsCDP.launch(chromeArgs(profile)));
  const { targetId } = await cdp.send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await cdp.send('Target.attachToTarget', { targetId, flatten: true });
  const send = (method, params = {}) => cdp.send(method, params, sessionId);
  await send('Page.enable');
  await send('Runtime.enable');
  for (const width of [1440, 390]) {
   for (const replay of [false, true]) {
   for (const mode of ['close', 'disconnect', 'trailing']) {
    await send('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: width < 500 });
    const url = new URL(base);
    url.searchParams.set('r', '/console');
    url.searchParams.set('modelerror', mode);
    if (replay) { url.searchParams.set('live', '1'); url.searchParams.set('session', 's3'); }
    await send('Page.navigate', { url: url.href });
    await waitFor(send, '!!document.querySelector(".cc-input")', 'console input', 30000);
    if (!replay) {
    await evaluate(send, 'document.querySelector(".cc-input").focus()');
    await send('Input.insertText', { text: 'Synthetic error regression' });
    for (const type of ['keyDown', 'keyUp']) {
      await send('Input.dispatchKeyEvent', { type, key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13, text: type === 'keyDown' ? '\r' : undefined });
    }
    }
    await waitFor(send, 'document.body.textContent.includes("Synthetic quota exceeded")', 'visible failure');
    await new Promise(resolve => setTimeout(resolve, 250));
    const result = await evaluate(send, `(() => {
      const node = [...document.querySelectorAll('.cc-answer-error')].find(x => x.textContent.includes('Synthetic quota exceeded'));
      if (!node) return null;
      const style = getComputedStyle(node), box = node.getBoundingClientRect();
      return { text: node.textContent, display: style.display, visibility: style.visibility, width: box.width, height: box.height,
        evidence: document.body.textContent.includes('Synthetic evidence before failure'),
        table: [...document.querySelectorAll('.cc-narration table')].some(x => x.textContent.includes('Synthetic evidence before failure')),
        liveReads: window.__harnessLiveReads || 0, busy: !!document.querySelector('.cc-stop') };
    })()`);
    assert.ok(result && result.width > 0 && result.height > 0);
    assert.notEqual(result.display, 'none');
    assert.notEqual(result.visibility, 'hidden');
    assert.match(result.text, /Provider quota/);
    assert.match(result.text, /Check provider quota/);
    assert.equal(result.evidence, true);
    assert.equal(result.table, true);
    assert.equal(result.liveReads, replay ? 1 : 0);
    assert.equal(result.busy, false);
    console.log(JSON.stringify({ viewport: width, replay, mode, ...result }));
   }
   }
  }
} finally {
  if (cdp) { await cdp.send('Browser.close').catch(() => {}); cdp.ws.close(); }
  if (chrome && chrome.exitCode === null) {
    await Promise.race([new Promise(resolve => chrome.once('exit', resolve)), new Promise(resolve => setTimeout(resolve, 1500))]);
    if (chrome.exitCode === null) chrome.kill();
  }
  await rm(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 100 });
}
