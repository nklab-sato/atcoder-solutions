// ==UserScript==
// @name         AtCoder F8 Submit
// @namespace    stk.atcoder
// @version      3.0
// @description  VSCode の submit.sh から受け取ったコードを、開いている問題のタブから提出し、そのタブを提出一覧に切り替える
// @match        https://atcoder.jp/contests/*
// @run-at       document-idle
// @noframes
// @grant        GM_xmlhttpRequest
// @grant        unsafeWindow
// @connect      127.0.0.1
// ==/UserScript==

const SERVER = 'http://127.0.0.1:48917';
const CPP23_GCC = '6017'; // C++23 (GCC 15.2.0)
const LAST_KEY = 'f8-submit-last'; // 最後に提出したコード（二重提出の防止）
const TASK_KEY = 'f8-submit-task'; // このタブが受け持つ問題
const JOB_KEY = 'f8-submit-job'; // 提出ページに引き継ぐコード
const page = unsafeWindow;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const params = new URLSearchParams(location.search);

// ---------- このタブがどの問題のものか ----------
// 問題ページなら URL から決める。提出後に一覧へ切り替わった後も、同じ問題のタブとして扱う
function tabTask() {
  const path = location.pathname;
  const fromUrl =
    path.match(/^\/contests\/[^/]+\/tasks\/([^/]+)/)?.[1] ??
    (/\/submit$/.test(path) ? params.get('taskScreenName') : null);
  if (fromUrl) {
    sessionStorage.setItem(TASK_KEY, fromUrl);
    return fromUrl;
  }
  return /\/(submit|submissions)(\/|$)/.test(path) ? sessionStorage.getItem(TASK_KEY) ?? '' : '';
}
const myTask = tabTask();

// ---------- VSCode からの提出を待ち受ける ----------

const request = (method, path, data) =>
  new Promise((resolve) => {
    GM_xmlhttpRequest({
      method,
      url: SERVER + path,
      data,
      headers: { 'X-F8-Submit': '1', 'Content-Type': 'application/json' },
      timeout: 5000,
      onload: resolve,
      onerror: () => resolve(null),
      ontimeout: () => resolve(null),
      onabort: () => resolve(null),
    });
  });

const needPage = (message) => ({ status: 'open', message });

async function submitInBackground({ contest, task, code, hash }) {
  const current = `${task}:${hash}`;
  if (localStorage.getItem(LAST_KEY) === current) return needPage('前回と同じコードなので、自動では提出しません。');

  const url = `/contests/${contest}/submit`;
  const res = await fetch(url, { cache: 'no-store' });
  const doc = new DOMParser().parseFromString(await res.text(), 'text/html');
  const form = doc.querySelector('#submit')?.closest('form');
  const csrf = form?.querySelector('[name="csrf_token"]')?.getAttribute('value');
  if (!csrf) return needPage('提出フォームを開けません（ログイン切れ・参加登録前など）。');
  // ロボット確認があるときは提出せず、提出ページで本人に任せる
  if (form.querySelector('.cf-challenge, [name="cf-turnstile-response"]')) return needPage('ロボット確認が必要です。');
  const tasks = [...form.querySelectorAll('[name="data.TaskScreenName"] option')].map((o) => o.value);
  if (!tasks.includes(task)) return needPage(`問題 ${task} が見つかりません。`);
  if (!form.querySelector(`option[value="${CPP23_GCC}"]`)) return needPage('C++23 (GCC) が選べません。');

  localStorage.setItem(LAST_KEY, current);
  const posted = await fetch(url, {
    method: 'POST',
    body: new URLSearchParams({
      'data.TaskScreenName': task,
      'data.LanguageId': CPP23_GCC,
      sourceCode: code + '\n',
      csrf_token: csrf,
    }),
  });
  // 成功すると自分の提出一覧へ移動する
  if (posted.ok && new URL(posted.url).pathname === `/contests/${contest}/submissions/me`) {
    return { status: 'submitted', message: '提出しました。' };
  }
  return { status: 'unknown', message: '提出が受け付けられなかった可能性があります。' };
}

async function handle(job) {
  let result;
  try {
    result = await submitInBackground(job);
  } catch (e) {
    result = { status: 'unknown', message: `エラー: ${e.message}` };
  }
  // その問題のタブなら、このタブを切り替える。別の問題のタブなら、そのまま残す
  const switched = job.task === myTask;
  await request('POST', '/result', JSON.stringify({ ...result, switched }));
  if (!switched) return;
  if (result.status === 'open') {
    sessionStorage.setItem(JOB_KEY, JSON.stringify({ ...job, time: Date.now() }));
    location.assign(`/contests/${job.contest}/submit?taskScreenName=${job.task}`);
  } else {
    location.assign(`/contests/${job.contest}/submissions/me`);
  }
}

// 裏のタブでは通常のタイマーが間引かれるため、Worker に 1 秒ごとに起こしてもらう
function ticker() {
  let wake = () => {};
  try {
    const src = 'setInterval(() => postMessage(0), 1000)';
    const worker = new Worker(URL.createObjectURL(new Blob([src], { type: 'text/javascript' })));
    worker.onmessage = () => wake();
  } catch {
    setInterval(() => wake(), 1000);
  }
  return () => new Promise((r) => { wake = r; });
}

// ロックを持っている間は、裏のタブでも Chrome に凍結されにくい
navigator.locks.request(`f8-submit-${Math.random()}`, async () => {
  const tick = ticker();
  for (;;) {
    await tick();
    const res = await request('GET', `/job?task=${encodeURIComponent(myTask)}`);
    if (res?.status === 200) await handle(JSON.parse(res.responseText));
  }
});

// ---------- 提出ページで提出する（裏で提出できないとき） ----------

(async () => {
  if (!/\/submit$/.test(location.pathname)) return;
  const task = params.get('taskScreenName');

  // タブの切り替えで来たか（sessionStorage）、submit.sh が開いたか（#f8=ハッシュ）
  const saved = JSON.parse(sessionStorage.getItem(JOB_KEY) ?? 'null');
  sessionStorage.removeItem(JOB_KEY); // 「戻る」や再読み込みで二重提出しないよう、1回で消す
  const job = saved?.task === task && Date.now() - saved.time < 120000 ? saved : null;
  const hash = job?.hash ?? location.hash.match(/^#f8=([0-9a-f]{64})$/)?.[1];
  if (!hash) return;
  history.replaceState(null, '', location.pathname + location.search);

  const bar = document.createElement('div');
  bar.id = 'f8-submit-status';
  bar.style.cssText =
    'position:fixed;top:60px;left:50%;transform:translateX(-50%);z-index:99999;' +
    'padding:8px 16px;border-radius:6px;color:#fff;font-weight:bold;background:#286090';
  document.body.append(bar);
  const say = (text, error = false) => {
    bar.textContent = text;
    bar.style.background = error ? '#c9302c' : '#286090';
  };

  let code = job?.code ?? null;
  if (code === null) {
    // クリップボードから読む（ページにフォーカスがないと失敗するので、読めるまで待つ）
    while (code === null) {
      try {
        code = await navigator.clipboard.readText();
      } catch {
        say('クリップボードの読み取りを許可し、ページを1回クリックしてください', true);
        await sleep(500);
      }
    }
    code = code.replace(/^\uFEFF/, '').replace(/\r/g, '').replace(/\n+$/, '');
    const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(code));
    const actual = [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, '0')).join('');
    if (actual !== hash) {
      say('クリップボードの中身がファイルと違うため中止しました。もう一度 F8 を押してください', true);
      return;
    }
  }

  const taskSelect = document.querySelector('#select-task');
  const submit = document.querySelector('#submit');
  if (!taskSelect || !submit || !page.ace || taskSelect.value !== task) {
    say('提出フォームか問題が見つからないため中止しました', true);
    return;
  }
  const lang = document.querySelector('select[name="data.LanguageId"]');
  if (lang && !lang.selectedOptions[0]?.text.startsWith('C++')) {
    page.jQuery(lang).val(CPP23_GCC).trigger('change');
  }
  if (!lang?.selectedOptions[0]?.text.startsWith('C++')) {
    say('言語が C++ になっていないため中止しました', true);
    return;
  }
  page.ace.edit('editor').setValue(code + '\n', -1);
  submit.scrollIntoView({ block: 'center' });

  const current = `${task}:${hash}`;
  if (localStorage.getItem(LAST_KEY) === current) {
    submit.focus();
    say(`${task}: 前回と同じコードです。提出するなら Enter を押してください`, true);
    return;
  }

  // ロボット確認の欄があるときは、自分でチェックするまで待つ
  if (submit.form.querySelector('.cf-challenge, [name="cf-turnstile-response"]')) {
    say(`${task}: 「私はロボットではありません」にチェックすると提出します`);
    while (!submit.form.querySelector('[name="cf-turnstile-response"]')?.value) await sleep(200);
  }

  say(`${task}: 提出します`);
  localStorage.setItem(LAST_KEY, current);
  submit.click();
})();
