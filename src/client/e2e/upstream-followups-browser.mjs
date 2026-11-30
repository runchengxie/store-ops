/** Real App harness checks. Requires a running dev:harness and a Chromium binary. */
import assert from 'node:assert/strict';
import { mkdtemp, rm } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { WsCDP, chromeArgs, evaluate, waitFor } from './cdp.mjs';

const base = new URL(process.env.IVYEA_HARNESS_URL || 'http://127.0.0.1:5199/');
assert.ok(base.protocol === 'http:' && ['127.0.0.1', 'localhost'].includes(base.hostname),
  'Use an isolated localhost harness with synthetic data');
const profile = await mkdtemp(path.join(os.tmpdir(), 'ivyea-upstream-browser-'));
let chrome;
let cdp;
try {
  ({ cdp, chrome } = await WsCDP.launch(chromeArgs(profile)));
  const { targetId } = await cdp.send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await cdp.send('Target.attachToTarget', { targetId, flatten: true });
  const send = (method, params = {}) => cdp.send(method, params, sessionId);
  await send('Page.enable');
  await send('Runtime.enable');
  await send('Page.addScriptToEvaluateOnNewDocument', { source: `
    localStorage.setItem('ivyea-ops-terminal-current-session', 's-1');
    const NativeSocket = window.WebSocket;
    class TerminalSocket {
      static OPEN = 1;
      constructor(url) {
        if (!String(url).includes('/terminal/live/')) return new NativeSocket(url);
        this.readyState = 0;
        window.__terminalSockets = (window.__terminalSockets || 0) + 1;
        window.__lastTerminalSocket = this;
        window.__terminalFrames ||= [];
        setTimeout(() => {
          this.readyState = 1;
          this.onopen?.({});
          this.onmessage?.({data: JSON.stringify({type:'output',data:'Synthetic terminal ready\\r\\n'})});
        }, 0);
      }
      send(raw) { window.__terminalFrames.push(JSON.parse(raw)); }
      close() { this.readyState = 3; this.onclose?.({}); }
    }
    window.WebSocket = TerminalSocket;
  ` });
  const navigate = async (route, query = {}) => {
    const url = new URL(base);
    url.searchParams.set('r', route);
    for (const [key, value] of Object.entries(query)) url.searchParams.set(key, value);
    await send('Page.navigate', { url: url.href });
    await waitFor(send, '!!document.body', 'document');
  };
  const setEditor = async (value) => {
    await evaluate(send, `(() => {
      const field = document.querySelector('textarea[placeholder="# Markdown 内容"]');
      Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set.call(field, ${JSON.stringify(value)});
      field.dispatchEvent(new Event('input',{bubbles:true}));
    })()`);
  };
  const markdown = '---\nprivate_meta: example\n---\n# Preview heading\n\n**Rendered text**\n\n<script>window.__previewExecuted=true</script>\n\n[Unsafe](javascript:alert(1))';
  for (const width of [1440, 390]) {
    await send('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: width < 500 });
    await navigate('/login');
    await waitFor(send, 'location.pathname === "/workbench"', 'authenticated login redirect');
    for (const authcase of ['unauthorized', 'denied', 'network']) {
      await navigate('/login', { authcase });
      await waitFor(send, '!!document.querySelector("form.login-box")', 'usable login form');
      assert.equal(await evaluate(send, 'location.pathname'), '/login');
      assert.equal(await evaluate(send, 'document.querySelector("form.login-box input").disabled'), false);
    }
    await navigate('/login', { authcase: 'late' });
    await waitFor(send, '!!window.__harnessResolveAuth && !!document.querySelector("form.login-box")', 'pending login probe');
    await evaluate(send, `(() => {
      window.__pendingLoginAuth = window.__harnessResolveAuth;
      history.pushState(null, '', '/missing-route?authcase=late');
      window.dispatchEvent(new PopStateEvent('popstate'));
    })()`);
    await waitFor(send, '!document.querySelector("form.login-box")', 'login unmounted');
    await evaluate(send, 'window.__pendingLoginAuth(); Promise.resolve()');
    assert.equal(await evaluate(send, 'location.pathname'), '/missing-route');
    await navigate('/login', { authcase: 'late' });
    await waitFor(send, '!!window.__harnessRejectAuth && !!document.querySelector("form.login-box")', 'pending rejected login probe');
    await evaluate(send, `(() => {
      window.__pendingLoginReject = window.__harnessRejectAuth;
      history.pushState(null, '', '/missing-route?authcase=late');
      window.dispatchEvent(new PopStateEvent('popstate'));
    })()`);
    await waitFor(send, '!document.querySelector("form.login-box")', 'login unmounted before rejection');
    await evaluate(send, 'window.__pendingLoginReject(); new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))');
    assert.equal(await evaluate(send, 'location.pathname'), '/missing-route');
    await navigate('/login', { authcase: 'late' });
    await waitFor(send, '!!window.__harnessRejectAuth && !!document.querySelector("form.login-box")', 'login submission with pending probe');
    await evaluate(send, `(() => {
      window.__pendingLoginReject = window.__harnessRejectAuth;
      const inputs = document.querySelectorAll('form.login-box input');
      for (const [index, value] of ['synthetic-user', 'synthetic-password'].entries()) {
        Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(inputs[index], value);
        inputs[index].dispatchEvent(new Event('input',{bubbles:true}));
      }
    })()`);
    await waitFor(send, '!document.querySelector("form.login-box button[type=submit]").disabled', 'enabled synthetic login');
    await evaluate(send, 'document.querySelector("form.login-box").requestSubmit()');
    await waitFor(send, 'location.pathname === "/workbench"', 'submitted login redirect');
    await evaluate(send, 'window.__pendingLoginReject(); new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))');
    assert.equal(await evaluate(send, 'location.pathname'), '/workbench');
    await navigate('/brain', { tab: 'pages' });
    await waitFor(send, '!!document.querySelector(\'textarea[placeholder="# Markdown 内容"]\')', 'Markdown editor');
    await setEditor(markdown);
    await waitFor(send, 'document.querySelector(\'[aria-label="Markdown 预览"] strong\')?.textContent === "Rendered text"', 'rendered Markdown');
    assert.equal(await evaluate(send, 'document.querySelector(\'textarea[placeholder="# Markdown 内容"]\').value'), markdown);
    assert.equal(await evaluate(send, 'document.querySelector(\'[aria-label="Markdown 预览"]\').textContent.includes("private_meta")'), false);
    assert.equal(await evaluate(send, '!!document.querySelector(\'[aria-label="Markdown 预览"] script, [aria-label="Markdown 预览"] a[href^="javascript:"]\')'), false);
    assert.equal(await evaluate(send, '!!window.__previewExecuted'), false);
    await setEditor('');
    await waitFor(send, 'document.querySelector(\'[aria-label="Markdown 预览"]\').textContent.includes("暂无内容")', 'empty preview');

    await navigate('/terminal');
    await waitFor(send, '!!document.querySelector(".terminal-live-pane .xterm-helper-textarea") && window.__terminalFrames?.some(x => x.type === "resize" && x.cols > 0 && x.rows > 0)', 'scoped xterm and fit addon');
    await evaluate(send, 'document.querySelector(".xterm-helper-textarea").focus()');
    await send('Input.insertText', { text: 'pwd' });
    await waitFor(send, 'window.__terminalFrames.some(x => x.type === "input" && x.data.includes("pwd"))', 'terminal keyboard input');
    const count = await evaluate(send, 'window.__terminalSockets');
    await evaluate(send, 'window.__lastTerminalSocket.close()');
    await waitFor(send, 'Array.from(document.querySelectorAll("button")).some(x => x.textContent.includes("重连"))', 'disconnected terminal controls');
    await evaluate(send, 'Array.from(document.querySelectorAll("button")).find(x => x.textContent.includes("重连")).click()');
    await waitFor(send, `window.__terminalSockets > ${count}`, 'terminal reconnect');
    const rect = await evaluate(send, '(() => {const r=document.querySelector(".terminal-live-pane .xterm").getBoundingClientRect();return {width:r.width,height:r.height}})()');
    assert.ok(rect.width > 0 && rect.height > 0, 'Terminal must have a visible fitted viewport');
    console.log(`Real App follow-ups passed at ${width}px`);
  }
} finally {
  if (cdp) {
    await cdp.send('Browser.close').catch(() => {});
    cdp.ws.close();
  }
  if (chrome && chrome.exitCode === null) {
    await Promise.race([new Promise(resolve => chrome.once('exit', resolve)), new Promise(resolve => setTimeout(resolve, 1500))]);
    if (chrome.exitCode === null) chrome.kill();
  }
  await rm(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 100 });
}
