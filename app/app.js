(() => {
'use strict';

const { cases, questions, domains, standards, advisories, principles } = window.__KB_DATA__;
const { core, groups, gates } = standards;
const { pr_reviews: reviews, incidents, labs, ops_playbooks: playbooks } = window.__KB_DATA__;
const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
const main = $('#main');
const esc = value => String(value).replace(/[&<>"']/g, c => ({
  '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
})[c]);

const paths = {
  pr: 'M6 8v8m12 0v-5a6 6 0 0 0-6-6h-1m3-3-3 3 3 3M9 5a3 3 0 1 1-6 0 3 3 0 1 1 6 0M9 19a3 3 0 1 1-6 0 3 3 0 1 1 6 0M21 19a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
  ops: 'M2 12h5l3-8 4 16 3-8h5',
  dojo: 'M8 5 2 12l6 7m8-14 6 7-6 7M14 3l-4 18',
  cases: 'M4 4h5v16H4zM9 4h5v16H9zM14 6l4-1 4 14-4 1z',
  standards: 'M9 5H5v16h14V5h-4M9 3h6v4H9zM8 13l3 3 5-6',
  dashboard: 'M3 3v18h18M8 16v-6m5 6V4m5 12v-4',
  moon: 'M20.8 14.2A9 9 0 0 1 9.8 3.1 9 9 0 1 0 20.8 14.2Z',
  sun: 'M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5',
  backup: 'M4 6c0-5 16-5 16 0S4 11 4 6v12c0 5 16 5 16 0V6M4 12c0 5 16 5 16 0',
  copy: 'M8 8h12v13H8zM4 16H3V3h12v1',
  left: 'm14.5 6-6 6 6 6', right: 'm9 6 6 6-6 6', down: 'm6 9 6 6 6-6',
  close: 'm6 6 12 12M6 18 18 6', check: 'm4 12 5 5L20 6',
  sequence: 'M4 6h1m-1 6h1m-1 6h1m5-12h10m-10 6h10m-10 6h10',
  random: 'M3 6h2c6 0 7 12 13 12h3m-3-3 3 3-3 3M3 18h2c2 0 4-2 5-3.5m4-5C15 8 16 6 18 6h3m-3-3 3 3-3 3',
  review: 'M3 11a9 9 0 1 1 2 7M3 5v6h6m3-4v5l3 2',
  flag: 'M5 21V4c5-4 9 3 15 0v10c-6 3-10-4-15 0',
  memo: 'M13 4H5a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2h13a2 2 0 0 0 2-2v-7M9 15l1-4 9-9 3 3-9 9Z',
  search: 'M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0m-2 5 6 6',
  bookmark: 'M5 21V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16l-7-5Z',
  book: 'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14',
  reset: 'M3 11a9 9 0 1 1 2 7M3 5v6h6',
  circle: 'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0',
  done: 'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0m-13 0 3 3 5-6',
  plus: 'M4 12h16M12 4v16', link: 'M10 14a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-2 2m3 4a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l2-2',
  filter: 'M3 6h6m4 0h8M3 17h10m4 0h4M9 4h4v4H9zM13 15h4v4h-4z',
  oss: 'm12 2 9 5v10l-9 5-9-5V7Zm0 20V12M3 7l9 5 9-5',
};
function icon(name) {
  return `<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="${paths[name]}"/></svg>`;
}


// A deliberately small Markdown dialect for the offline handbook. Only this
// renderer creates tags. Prose, code, link labels and destinations are escaped
// independently, so generated attributes never go through another substitution.
const markdown = (() => {
  const languages = {
    ts: 'TypeScript', typescript: 'TypeScript', js: 'JavaScript', javascript: 'JavaScript',
    python: 'Python', sql: 'SQL', swift: 'Swift', go: 'Go', ruby: 'Ruby',
    sh: 'Shell', yaml: 'YAML', regexp: 'RegExp', diff: 'Diff',
  };
  const keywords = /^(?:const|let|var|func|function|class|def|if|elif|else|then|end|for|in|of|do|while|switch|case|try|except|catch|finally|raise|throw|new|return|async|await|go|defer|guard|break|continue|yield|with|as|import|from|export|type|not|and|or|is|true|false|null|none|nil|self|this|assert|begin|select|update|insert|into|values|create|where|alter|table|join|on|order|by|set|grant|to|rollback|commit)$/i;
  function highlight(line, lang) {
    if (!lang || lang === 'diff' || lang === 'regexp') return esc(line);
    const hashComments = ['python', 'ruby', 'sh', 'yaml'].includes(lang);
    const comment = hashComments ? /#.*/ : lang === 'sql' ? /--.*/ : /\/\/.*|\/\*.*?\*\//;
    const literal = /"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`|\b\d+(?:\.\d+)?\b|[a-zA-Z_$][\w$]*/;
    const tokens = new RegExp(comment.source + '|' + literal.source, 'g');
    let result = '', start = 0;
    for (const token of line.matchAll(tokens)) {
      const word = token[0], end = token.index + word.length;
      const kind = /^[#/-]/.test(word) ? 'comment' : /^["'`]/.test(word) ? 'str'
        : /^\d/.test(word) ? 'num' : keywords.test(word) ? 'kw'
        : line[end] === '(' ? 'fn' : '';
      result += esc(line.slice(start, token.index));
      result += kind ? `<span class="tok-${kind}">${esc(word)}</span>` : esc(word);
      start = end;
    }
    return result + esc(line.slice(start));
  }

  function codeBlock(lines, lang) {
    const code = lines.map((line, i) => {
      const change = lang !== 'diff' ? '' : line.startsWith('+') ? ' add' : line.startsWith('-') ? ' del' : '';
      return `<span class="line${change}" data-line="${i + 1}">${highlight(line, lang)}</span>`;
    }).join('\n');
    const title = Object.hasOwn(languages, lang) ? languages[lang] : lang || 'コード';
    return `<div class="code-block"><div class="code-head"><span>${esc(title)}</span><button type="button" data-action="copy-code" aria-label="コードをコピー" title="コードをコピー">${icon('copy')}</button></div><pre><code>${code}</code></pre></div>`;
  }

  const subheading = /^(?:gate-summary|gate-money|special-tests|suite-(?:mobile|ai|rls|voice)|offline-time)$/;
  function link(label, url) {
    if (/^https?:\/\/[^\s<>"'\\]+$/i.test(url)) {
      return `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${label}</a>`;
    }
    if (url === '../records/discourse_security_cache_10.md') {
      return `<a href="#ops/discourse">${label}</a>`;
    }
    if (/^\.\.\/bible\/production_engineering_bible_v3\.0\.md(?:#limits)?$/.test(url)) {
      return `<a href="#ops/limits">${label}</a>`;
    }
    if (url.startsWith('../../knowledge/')) {
      const id = url.split('#')[1]?.match(/^pe-\d{4}/i)?.[0] || label.match(/PE-\d{4}/)?.[0];
      if (id && byCase.has(id.toUpperCase())) return `<a href="#case/${id.toUpperCase()}">${label}</a>`;
    }
    const ref = url.match(/^(?:(?:\.\.\/)?(?:bible|drills|standards)\/[\w.-]+\.md)?#([\w-]+)$/i);
    if (!ref) return label;
    const id = ref[1].toLowerCase();
    let route;
    if (/^pe-\d{4}$/.test(id)) route = 'case/' + id.toUpperCase();
    else if (/^q\d{2}$/.test(id)) route = 'question/' + id.toUpperCase();
    else if (/^domain-\d{2}$/.test(id)) route = 'domain/' + id.slice(-2);
    else if (id === 'offline-time') route = 'case/PE-0134';
    else if (/^(gate-money|special-tests|suite-)/.test(id)) route = 'standard/gate-tests';
    else if (/^(check-|gate-|layer-)/.test(id)) route = 'standard/' + id;
    else return label;
    const anchor = subheading.test(id) ? ` data-anchor="${id}"` : '';
    return `<a href="#${route}"${anchor}>${label}</a>`;
  }

  function inline(text, depth = 0) {
    if (depth > 2) return esc(text);
    const tokens = /`([^`\n]+)`|\[([^\]\n]+)\]\(([^)\s]+)\)|\*\*(.+?)\*\*|<br\s*\/?>|https?:\/\/[a-zA-Z0-9./_~%?#&=:+@,-]+/g;
    let html = '', start = 0;
    for (const token of text.matchAll(tokens)) {
      html += esc(text.slice(start, token.index));
      const [raw, code, label, url, strong] = token;
      if (code) html += `<code>${esc(code)}</code>`;
      else if (label) html += link(inline(label, depth + 1), url);
      else if (strong) html += `<strong>${inline(strong, depth + 1)}</strong>`;
      else if (raw.startsWith('<')) html += '<br>';
      else html += depth ? esc(raw) : link(esc(raw), raw);
      start = token.index + raw.length;
    }
    return html + esc(text.slice(start));
  }

  const marker = /^([-*+]|\d+\.) +(.*)$/;
  const cells = row => row.trim().slice(1, -1).split(/(?<!\\)\|/).map(s => s.trim().replace(/\\\|/g, '|'));
  function tableRow(row, tag) {
    return '<tr>' + cells(row).map(s => `<${tag}>${inline(s)}</${tag}>`).join('') + '</tr>';
  }

  function render(source) {
    const lines = source.replace(/\r\n?/g, '\n').split('\n');
    let html = '', paragraph = [];
    function flush() {
      if (!paragraph.length) return;
      html += '<p>' + paragraph.map((s, i) => {
        const join = i === 0 ? '' : /  $/.test(paragraph[i - 1]) ? '<br>' : ' ';
        return join + inline(s.trim());
      }).join('') + '</p>';
      paragraph = [];
    }
    let i = 0;
    while (i < lines.length) {
      const line = lines[i++], text = line.trim();
      const fence = line.match(/^( *)```\s*([\w+-]*)/);
      const heading = text.match(/^(#{1,6}) +(.+)$/);
      const item = marker.exec(line);
      const anchor = text.match(/^<a id="([\w-]+)"><\/a>$/);
      const summary = text.match(/^<summary>(.*)<\/summary>$/);
      if (!text) {
        flush();
      } else if (fence) {
        flush();
        const code = [];
        while (i < lines.length && lines[i].trim() !== '```') {
          const raw = lines[i++];
          code.push(raw.startsWith(fence[1]) ? raw.slice(fence[1].length) : raw);
        }
        i++;
        html += codeBlock(code, fence[2].toLowerCase());
      } else if (heading) {
        flush();
        const level = Math.max(3, heading[1].length);
        html += `<h${level}>${inline(heading[2])}</h${level}>`;
      } else if (item) {
        flush();
        const ordered = /^\d/.test(item[1]), tag = ordered ? 'ol' : 'ul';
        html += ordered ? `<ol start="${parseInt(item[1], 10)}">` : '<ul>';
        let entry = item;
        while (entry) {
          const block = [entry[2]];
          while (i < lines.length && (!lines[i].trim() || lines[i].startsWith('  '))) {
            block.push(lines[i++].slice(2));
          }
          html += `<li>${render(block.join('\n'))}</li>`;
          entry = marker.exec(lines[i] || '');
          if (!entry || /^\d/.test(entry[1]) !== ordered) break;
          i++;
        }
        html += `</${tag}>`;
      } else if (text.startsWith('|') && /^\|(?:\s*:?-+:?\s*\|)+\s*$/.test(lines[i] || '')) {
        flush();
        html += '<div class="table-wrap"><table><thead>' + tableRow(text, 'th') + '</thead><tbody>';
        i++;
        while (i < lines.length && /^\|.*\|\s*$/.test(lines[i])) html += tableRow(lines[i++], 'td');
        html += '</tbody></table></div>';
      } else if (/^---+$/.test(text)) {
        flush();
        html += '<hr>';
      } else if (text.startsWith('>')) {
        flush();
        html += '<blockquote>' + inline(text.slice(1).trim()) + '</blockquote>';
      } else if (anchor) {
        flush();
        if (subheading.test(anchor[1])) html += `<span id="md-${anchor[1]}"></span>`;
      } else if (text === '<details>' || text === '</details>' || summary) {
        flush();
        if (summary) html += `<summary>${inline(summary[1])}</summary>`;
        else html += text === '<details>' ? '<details>' : '</details>';
      } else {
        paragraph.push(line);
      }
    }
    flush();
    return html;
  }

  render.inline = inline;
  return render;
})();


const byQuestion = new Map(questions.map(q => [q.id, q]));
const byCase = new Map(cases.map(c => [c.id, c]));
const byDomain = new Map(domains.map(d => [d.id, d]));
const products = [...new Set(cases.map(c => c.oss))].sort();
const options = values => values.map(v => [v, v]);
const percent = (n, total) => total ? Math.round(n / total * 100) + '%' : '—';
const normalize = text => text.normalize('NFKC').toLowerCase().trim();
const searchText = new Map(cases.map(c => [c.id, normalize([
  c.id, c.repo, c.oss, c.priority, c.title, c.summary, c.body, c.sources, c.file,
  ...c.domains.map(id => byDomain.get(id).name),
  ...principles.filter(p => p.includes(c.id))
].join('\n'))]));
const domainName = d => d.name.match(/（(.+)）$/)?.[1] ?? ({
  '26': 'モバイル課金・オフライン', '27': 'AIアプリ・AISVS',
  '28': 'Supabase・RLS', '29': 'リアルタイム音声・WebSocket'
}[d.id] ?? d.name);
const domainOptions = domains.map(d => [d.id, `${d.id}  ${domainName(d)}`]);
const questionDomains = new Map(domains.map(d =>
  [d.id, questions.filter(q => q.domains.includes(d.id))]));
const statuses = ['未回答', '習得済み', '要復習', '見落とし'];
const grades = ['', '完全に見抜けた', '惜しい・要復習', '見落とした'];
const marks = ['circle', 'done', 'review', 'flag'];
const key = 'production-engineering-dojo.v1';
const newSession = name => ({ name, checked: {}, evidence: {} });
const initial = () => ({
  version: 1, theme: 'light', explanation: 'easy', history: [], notes: {}, read: {}, bookmarks: {},
  sessions: [newSession('最初のレビュー')], session: 0, question: 'Q01'
});
const checkIds = new Set(groups.flatMap(g => g.items.map((_, i) => `${g.id}-${i}`)));
const isText = value => typeof value === 'string';
const object = value => value && typeof value === 'object' && !Array.isArray(value);
const validMap = (map, ids, valid) => object(map) &&
  Object.entries(map).every(([id, value]) => ids.has(id) && valid(value));
function validBackup(s) {
  return object(s) && s.version === 1 && ['light', 'dark'].includes(s.theme) &&
    (s.explanation === undefined || ['easy', 'technical'].includes(s.explanation)) &&
    Array.isArray(s.history) && s.history.every(row => object(row) && byQuestion.has(row.id) &&
      [1, 2, 3].includes(row.grade) && Number.isSafeInteger(row.time)) &&
    validMap(s.notes, byQuestion, isText) && byQuestion.has(s.question) &&
    [s.read, s.bookmarks].every(map => validMap(map, byCase, v => v === true)) &&
    Number.isInteger(s.session) && s.session >= 0 && Array.isArray(s.sessions) &&
    s.session < s.sessions.length && s.sessions.every(item => object(item) &&
      isText(item.name) && item.name.trim() && !/[\r\n]/.test(item.name) &&
      validMap(item.checked, checkIds, v => v === true) && validMap(item.evidence, checkIds, isText));
}
function warn(message) {
  $('#warning').hidden = !message;
  $('#warning').textContent = message;
}
function loadState() {
  try {
    const data = localStorage.getItem(key);
    if (data === null) return initial();
    const s = JSON.parse(data);
    if (validBackup(s)) return s;
  } catch { /* Some browsers restrict storage for file: URLs. */ }
  warn('保存データを読み込めません。消失を防ぐため、終了前に学習データをエクスポートしてください。');
  return initial();
}
let state = loadState();
let latest, stats, learning;
function computeStats() {
  learning = schedule(state.history);
  latest = new Map(state.history.map(row => [row.id, row.grade]));
  const mastered = [...latest.values()].filter(n => n === 1).length;
  const weakness = {};
  for (const [id, qs] of questionDomains) {
    const results = qs.map(q => latest.get(q.id)).filter(Boolean);
    const near = results.filter(n => n === 2).length;
    const misses = results.filter(n => n === 3).length;
    weakness[id] = { near, misses, answered: results.length, score: near + 2 * misses };
  }
  stats = { answered: latest.size, mastered, accuracy: percent(mastered, latest.size), weakness };
}
computeStats();
function save() {
  try {
    state.metrics = stats;
    localStorage.setItem(key, JSON.stringify(state));
    warn('');
    return true;
  } catch {
    warn('ブラウザに保存できません。終了前に「学習データ」から JSON をエクスポートしてください。');
    return false;
  }
}
function setTheme() {
  const dark = state.theme === 'dark';
  document.documentElement.dataset.theme = state.theme;
  const button = $('#theme');
  button.innerHTML = icon(dark ? 'sun' : 'moon');
  button.title = dark ? 'ライトモードに切替' : 'ダークモードに切替';
  button.setAttribute('aria-label', button.title);
}
let toastTimer;
function notify(text) {
  const toast = $('#toast');
  toast.textContent = text;
  toast.classList.add('visible');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove('visible'), 2400);
}
async function copy(text) {
  try {
    await navigator.clipboard.writeText(text);
  } catch {
    const field = document.createElement('textarea');
    field.className = 'clipboard';
    field.value = text;
    document.body.append(field);
    field.select();
    const copied = document.execCommand('copy');
    field.remove();
    if (!copied) return notify('コピーできません。ブラウザの権限を確認してください。');
  }
  notify('クリップボードにコピーしました');
}
let pending = null;
function resetImport() {
  pending = null;
  $('#restore').value = '';
  $('#preview').textContent = 'ファイルを選ぶと復元内容を確認できます。';
  $('[data-action="import"]').disabled = true;
}
$('#restore').addEventListener('change', async event => {
  const file = event.target.files[0];
  if (!file) return resetImport();
  const action = $('[data-action="import"]');
  action.disabled = true;
  pending = null;
  try {
    const content = JSON.parse(await file.text());
    if (file !== event.target.files[0]) return;
    if (!validBackup(content)) throw new Error();
    pending = content;
    $('#preview').textContent = `評価 ${content.history.length} 回、メモ ${Object.keys(content.notes).length} 件、レビュー ${content.sessions.length} 件を復元します。現在の記録は上書きされます。`;
    action.disabled = false;
  } catch {
    $('#preview').textContent = '読み込めません。道場から書き出した JSON ファイルを選んでください。';
  }
});
function exportBackup() {
  const blob = new Blob([JSON.stringify({...state, metrics: stats}, null, 2)], {type: 'application/json'});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `dojo-${new Date().toISOString().slice(0, 10)}.json`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 30000);
}

const tabs = { dojo: 'レビュー道場', pr: '間違い探しPR道場', ops: '障害対応RPG ＆ 本番運用', cases: '事例検索', standards: '本番開発標準', dashboard: 'ダッシュボード' };
const easyMode = () => state.explanation !== 'technical';
const modeLabels = { sequence: '順番に解く', random: 'ランダム出題', review: '苦手だけ復習' };
let tab = 'dojo', mode = 'sequence', order = questions, revealed = false;
let questionId = state.question, caseId = cases[0].id;
let qFilter = {}, cFilter = {}, layer = 1, group = groups[0], gate = gates[0], coreFilter = '';
let showList = false;
const session = () => state.sessions[state.session];

function select(id, label, items, value, all = label) {
  return `<label class="select"><select id="${id}" aria-label="${label}" title="${label}">${
    (all ? [['', all], ...items] : items).map(([k, text]) =>
      `<option value="${esc(k)}" ${String(k) === String(value ?? '') ? 'selected' : ''}>${esc(text)}</option>`
    ).join('')
  }</select>${icon('down')}</label>`;
}
function segments(labels, selected, action) {
  return `<div class="segments">${Object.entries(labels).map(([id, label]) =>
    `<button data-action="${action}" data-value="${id}" aria-pressed="${String(selected) === id}">${paths[id] ? icon(id) : ''}${label}</button>`
  ).join('')}</div>`;
}
function searchBox(id, text, value) {
  return `<label class="search">${icon('search')}<input id="${id}" type="search" autocomplete="off" placeholder="${text}" aria-label="${text}" value="${esc(value)}"></label>`;
}
function meter(n, total) {
  return `<span class="track"><span style="width:${100*n/total}%"></span></span>`;
}
function empty(title, action = 'reset') {
  return `<div class="empty">${icon('search')}<h2>${title}</h2><button data-action="${action}">${action === 'sequence' ? '順番に解く' : '絞り込みを解除'}</button></div>`;
}
function listToggle(count) {
  return `<button class="mobile-list" data-action="toggle-list" aria-expanded="${showList}">${icon('filter')}${tab === 'dojo' ? '問題一覧' : '事例一覧'}・絞り込み（${count}）${icon('down')}</button>`;
}
function caseLinks(ids) {
  return `<div class="links">${ids.map(id => `<a class="chip" title="${esc(byCase.get(id).title)}" href="#case/${id}">${id}${icon('right')}</a>`).join('')}</div>`;
}
function progress() {
  return `<div class="progress"><span>回答 <b>${stats.answered}</b> / ${questions.length} 問</span>${meter(stats.answered, questions.length)}<span>正答率 <b>${stats.accuracy}</b></span></div>`;
}


// Use local calendar days so a daylight saving transition never skips a review.
function studyDay(time = Date.now()) {
  const date = new Date(time);
  return Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()) / 86400000;
}
function dayLabel(day) {
  const date = new Date(day * 86400000);
  return date.getUTCFullYear() + '/' + (date.getUTCMonth() + 1) + '/' + date.getUTCDate();
}
function schedule(history) {
  const cards = new Map(), days = new Set();
  for (const {id, grade, time} of history) {
    const day = studyDay(time);
    if (!Number.isFinite(day)) continue;
    days.add(day);
    // Map the existing three self-ratings onto the SM-2 quality scale.
    const quality = [0, 5, 3, 1][grade];
    const card = cards.get(id) || {repetitions: 0, interval: 0, ease: 2.5};
    if (quality < 3) card.repetitions = 0;
    else card.repetitions++;
    if (card.repetitions <= 1) card.interval = 1;
    else if (card.repetitions === 2) card.interval = 6;
    else card.interval = Math.min(36500, Math.round(card.interval * card.ease));
    const penalty = 5 - quality;
    card.ease = Math.max(1.3, card.ease + 0.1 - penalty * (0.08 + penalty * 0.02));
    card.due = day + card.interval;
    cards.set(id, card);
  }
  return {cards, days};
}
function dueQuestions() {
  const today = studyDay();
  return questions.filter(q => learning.cards.get(q.id)?.due <= today)
    .sort((a, b) => learning.cards.get(a.id).due - learning.cards.get(b.id).due);
}
function reviewInfo(q) {
  const today = studyDay();
  let last = learning.days.has(today) ? today : today - 1;
  let streak = 0;
  while (learning.days.has(last - streak)) streak++;
  const card = learning.cards.get(q?.id);
  return `<div class="review-info row wrap-row">
    <button data-action="mode" data-value="due" aria-pressed="${mode === 'due'}">${icon('review')}今日の復習 <b>${dueQuestions().length}問</b></button>
    <span>連続学習 <b>${streak}日</b></span>
    ${card ? `<span>${card.due <= today ? '復習予定' : '次回出題'} <b>${dayLabel(card.due)}</b></span>` : ''}
  </div>`;
}

const svgTags = new Set(['svg', 'title', 'desc', 'g', 'path', 'rect', 'circle', 'text', 'line', 'polygon', 'polyline', 'ellipse', 'tspan']);
const svgAttrs = new Set(('xmlns viewBox role aria-label x y width height rx ry cx cy r d points x1 y1 x2 y2 ' +
  'fill stroke stroke-width stroke-dasharray stroke-linecap stroke-linejoin font-family font-size font-weight text-anchor transform').split(' '));
function diagram(item) {
  const source = item.svg_diagram;
  const ns = 'http://www.w3.org/2000/svg';
  if (!source || /<!|<\?/.test(source)) return '';
  const doc = new DOMParser().parseFromString(source, 'image/svg+xml');
  const root = doc.documentElement;
  if (root.localName !== 'svg') return '';
  for (const el of doc.querySelectorAll('*')) {
    if (el.namespaceURI !== ns || !svgTags.has(el.tagName)) return '';
    for (const {name, value} of el.attributes) {
      if (name === 'xmlns' && value === ns) continue;
      if (!svgAttrs.has(name) || /url\s*\(|[:\\]/i.test(value)) return '';
    }
  }
  // Keep the verified XML in an isolated image document, outside the page DOM.
  const alt = $('title', doc)?.textContent || root.getAttribute('aria-label') || item.diagram_caption || item.memory_hook;
  return `<figure class="diagram"><img alt="${esc(alt)}" src="data:image/svg+xml;charset=utf-8,${encodeURIComponent(source)}">
    ${item.diagram_caption ? `<figcaption>${esc(item.diagram_caption)}</figcaption>` : ''}</figure>`;
}
function glossary(items) {
  return `<details class="terms"><summary>ミニ用語集（${items.length}語）</summary><dl>${items.map(item =>
    `<dt>${esc(item.term)}</dt><dd>${esc(item.meaning)}</dd>`).join('')}</dl></details>`;
}
function caseIntro(f) {
  return `<section class="prose friendly">
    <p class="lead">${esc(f.tldr_one_liner)}</p>
    <h3>そもそも何の話？</h3><p>${esc(f.background_for_beginners)}</p>
    <h3>日常にたとえると</h3><p>${esc(f.analogy)}</p>
    <h3>Vibe Coder の思い込み</h3><p>${esc(f.vibe_coder_thought)}</p>
    <h3>何が起きた？</h3><ol>${f.crash_story_3steps.map(step => `<li>${esc(step)}</li>`).join('')}</ol>
    ${diagram(f)}<h3>どう直した？</h3><p>${esc(f.fix_in_plain_japanese)}</p>
    ${glossary(f.glossary)}<p class="lead"><b>先輩の確認フレーズ</b><br>${esc(f.senior_check_phrase)}</p>
    <hr><h3>技術仕様</h3></section>`;
}
function questionExplanation(f) {
  return `<div class="friendly"><h3>やさしい解説</h3><p>${esc(f.plain_explanation)}</p>
    ${diagram(f)}<h3>よくある勘違い</h3><p>${esc(f.common_trap)}</p>
    <p class="lead">${esc(f.memory_hook)}</p>${glossary(f.glossary)}</div>`;
}
function hints(q) {
  return `<div class="hints" aria-live="polite">${q.friendly.hints.map((hint, i) =>
    `<p hidden><b>ヒント${i+1}</b> ${esc(hint)}</p>`).join('')}
    <button data-action="hint">ヒント1を見る</button></div>`;
}
function showHint(button) {
  const remaining = $$('.hints p[hidden]');
  if (!remaining.length) return;
  remaining[0].hidden = false;
  if (remaining.length === 1) button.hidden = true;
  else button.textContent = remaining[1].querySelector('b').textContent + 'を見る';
}

function filteredQuestions() {
  const { level, domain, oss, status } = qFilter;
  const pool = mode === 'due' ? dueQuestions() : order;
  return pool.filter(q => {
    const score = latest.get(q.id) || 0;
    return (mode !== 'review' || score >= 2) &&
      (!level || level === q.difficulty) && (!domain || q.domains.includes(domain)) &&
      (!oss || q.oss.includes(oss)) && (!status || (status === 'review' ? score >= 2 : +status === score));
  });
}
function shuffle() {
  const result = [...questions];
  for (let i = result.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [result[i], result[j]] = [result[j], result[i]];
  }
  return result;
}
function difficulty(level) {
  const n = ['初級', '中級', '上級'].indexOf(level) + 1;
  return `<span class="level l${n}"><i></i><i></i><i></i>${level}</span>`;
}
function filterHead(title, count) {
  return `<div class="row spread"><h2>${title} <span class="count">${count}</span></h2>
    <button data-action="reset" class="subtle" title="絞り込みを解除">${icon('reset')}リセット</button></div>`;
}
function qList(list) {
  return `<aside class="rail panel ${showList ? 'expanded' : ''}">
    <div class="filters">${filterHead('問題一覧', list.length)}
      <div class="grid2">
        ${select('q-level', '難易度', options(['初級','中級','上級']), qFilter.level)}
        ${select('q-domain', '領域', domainOptions, qFilter.domain)}
        ${select('q-oss', 'OSS', options(products), qFilter.oss)}
        ${select('q-status', 'ステータス', [['0', '未回答'], ['review','要復習・見落とし'], ['1','習得済み']], qFilter.status, '全ステータス')}
      </div>
    </div>
    <div class="list">${list.map(q => {
      const grade = latest.get(q.id) || 0;
      return `<a href="#question/${q.id}" class="q-item" aria-current="${q.id === questionId}">
        <span class="index">${q.id}</span><span>${esc(q.title)}</span>
        <span class="grade g${grade}" title="${statuses[grade]}" aria-label="${statuses[grade]}">${icon(marks[grade])}</span></a>`;
    }).join('')}</div></aside>`;
}
function answer(q) {
  return `<section id="answer">
    ${easyMode() ? questionExplanation(q.friendly) : ''}
    <h3>レビュー判断</h3>${markdown(q.answer)}
    <h3>一次出典</h3>${markdown(q.sources)}
    <h3>回帰テストの合格条件</h3>${markdown(q.criteria)}
    <h3>関連事例</h3>${caseLinks(q.cases)}
    <div class="evaluate">
      <h3>自己評価 <small>選ぶと次の問題へ進みます</small></h3>
      <div>${grades.map((label, n) => n ? `<button class="g${n}" data-action="grade" data-value="${n}"><kbd>${n}</kbd>${label}</button>` : '').join('')}</div>
    </div></section>`;
}
function renderDojo() {
  const list = filteredQuestions();
  const q = list.find(item => item.id === questionId) || list[0];
  let body;
  if (!q) {
    const none = mode === 'review' && stats.answered === stats.mastered;
    body = none ? empty('要復習・見落としの問題はありません', 'sequence') : empty('条件に合う問題がありません');
    if (mode === 'due' && !dueQuestions().length) body = empty('今日の復習はありません', 'sequence');
  } else {
    questionId = q.id;
    if (state.question !== q.id) { state.question = q.id; save(); }
    const grade = latest.get(q.id) || 0;
    const before = markdown(q.before).replace('<div class="code-head">',
      `<div class="code-head"><strong>${icon('dojo')}Before</strong>`);
    body = `<div class="row spread">
        <div class="row meta"><b class="q-id">${q.id}</b>${difficulty(q.difficulty)}
        <span class="product">${icon('oss')}${esc(q.oss.join('・'))}</span>
        ${grade ? `<span class="g${grade}">${statuses[grade]}</span>` : ''}</div>
        <div class="row arrows">
          <button class="icon-btn" data-action="prev" title="前の問題" aria-label="前の問題" ${list.length < 2 ? 'disabled' : ''}>${icon('left')}</button>
          <button class="icon-btn" data-action="next" title="次の問題" aria-label="次の問題" ${list.length < 2 ? 'disabled' : ''}>${icon('right')}</button>
        </div>
      </div>
      <h2 class="title">${esc(q.title)}</h2>
      <div class="topics">${q.topic.split('／').map(t => `<span>${esc(t)}</span>`).join('')}</div>
      ${easyMode() ? `<div class="lead">${esc(q.friendly.warm_intro)}</div>` : ''}
      <div class="prose prompt">${markdown(q.prompt)}</div>
      ${before}
      ${hints(q)}
      <div class="row spread note-title">
        <label for="note">${icon('memo')}レビューメモ</label><span id="saved">${icon('done')}${state.notes[q.id] ? '保存済み' : '自動保存'}</span>
      </div>
      <div class="guides" id="guide"><span>① 何が壊れるか</span><span>② どの層で直すか</span><span>③ 何で証明するか</span></div>
      <textarea id="note" aria-describedby="guide" rows="3" placeholder="気づいた点や修正案を書いてみましょう…" spellcheck="false">
${esc(state.notes[q.id] || '')}</textarea>
      <button class="primary reveal" data-action="reveal" aria-expanded="${revealed}">${icon('book')}${revealed ? '解答を閉じる' : '解答と一次出典を開く'}<kbd>Space</kbd></button>
      <div class="prose" id="solution">${revealed ? answer(q) : ''}</div>`;
  }
  return `<div class="heading"><div class="row heading-group"><h1>コードレビュー道場</h1>${progress()}</div>${segments(modeLabels, mode, 'mode')}</div>
    ${reviewInfo(q)}
    <details class="terms panel"><summary>CS基礎演習　集合・キュー・計算量を実装から学ぶ</summary>
      <div class="prose">${markdown(window.__KB_DATA__.cs_fundamentals)}</div>
    </details>
    ${listToggle(list.length)}<div class="workspace">${qList(list)}<article class="panel exercise">${body}</article></div>`;
}
function switchMode(value) {
  mode = value;
  if (mode === 'due') qFilter = {};
  order = mode === 'random' ? shuffle() : questions;
  if (value === 'review' || qFilter.status === 'review') qFilter.status = '';
  chooseQuestion(filteredQuestions()[0]?.id);
}
function chooseQuestion(id) {
  questionId = id;
  revealed = false;
  showList = false;
  render();
  replaceHash(questionId ? '#question/' + questionId : '#dojo');
}
function step(amount, grade) {
  const list = filteredQuestions(), index = list.findIndex(q => q.id === questionId);
  if (index < 0) return;
  if (grade) {
    if (!revealed) return;
    state.history.push({id: questionId, grade, time: Date.now()});
    computeStats();
    save();
    notify(`${questionId} を「${statuses[grade]}」に記録しました。次回 ${dayLabel(learning.cards.get(questionId).due)}`);
  }
  chooseQuestion(list[(index + amount + list.length) % list.length].id);
}
function toggleAnswer() {
  const q = byQuestion.get(questionId);
  if (!q || !$('#solution')) return;
  revealed = !revealed;
  const button = $('.reveal');
  button.setAttribute('aria-expanded', String(revealed));
  button.innerHTML = `${icon('book')}${revealed ? '解答を閉じる' : '解答と一次出典を開く'}<kbd>Space</kbd>`;
  $('#solution').innerHTML = revealed ? answer(q) : '';
  (revealed ? button : $('.note-title')).scrollIntoView({ block: 'start' });
}

// The search index includes every record, not only the fields shown in the list.
function filteredCases() {
  const { text = '', domain, oss, wave, priority, bookmarked } = cFilter;
  const words = normalize(text).split(/\s+/);
  const matches = cases.filter(c => (!domain || c.domains.includes(domain)) && (!oss || oss === c.oss) &&
    (!wave || +wave === c.wave) && (!priority || c.priority === priority) &&
    (!bookmarked || state.bookmarks[c.id]) && words.every(word => searchText.get(c.id).includes(word)));
  // A PE ID can also appear in the references of another record.
  const exact = matches.findIndex(c => words.includes(c.id.toLowerCase()));
  if (exact > 0) matches.unshift(matches.splice(exact, 1)[0]);
  return matches;
}
function caseList(list) {
  return `<aside class="rail panel ${showList ? 'expanded' : ''}">
    <div class="filters">${filterHead('事例一覧', list.length)}
      <div class="grid2">
        ${select('c-domain', '領域', domainOptions, cFilter.domain)}
        ${select('c-oss', 'OSS', options(products), cFilter.oss)}
        ${select('c-wave', 'Wave', [1,2,3,4].map(i => [i, 'Wave ' + i]), cFilter.wave)}
        ${select('c-priority', '必須度', options(['P0','P1']), cFilter.priority)}
      </div>
      <label class="favorite"><input type="checkbox" id="c-bookmarked" ${cFilter.bookmarked ? 'checked' : ''}>お気に入りのみ（${Object.keys(state.bookmarks).length}）</label>
    </div>
    <div class="list">${list.map(c => `<a class="case-item" href="#case/${c.id}" aria-current="${c.id === caseId}">
      <span class="row"><span class="index">${c.id}</span>${esc(c.repo)}${state.read[c.id] ? icon('done') : ''}${state.bookmarks[c.id] ? icon('bookmark') : ''}</span>
      ${esc(c.title)}</a>`).join('')}</div>
  </aside>`;
}
function relatedDrills(c) {
  const direct = questions.filter(q => q.cases.includes(c.id));
  const overlap = q => q.domains.filter(id => c.domains.includes(id)).length;
  const score = q => overlap(q) + (q.oss.includes(c.oss) ? 2 : 0);
  const related = direct.length ? direct : questions.filter(q => overlap(q) > 0)
    .sort((a, b) => score(b) - score(a)).slice(0, 2);
  return `<div class="related"><strong>${direct.length ? '関連演習' : '同じ領域の演習'}</strong>${
    related.map(q => `<a href="#question/${q.id}">${q.id}　${esc(q.title)} ${icon('right')}</a>`).join('')
  }</div>`;
}
function renderCases() {
  const list = filteredCases(), c = list.find(item => item.id === caseId) || list[0];
  caseId = c?.id;
  const common = principles.filter(p => p.includes(caseId));
  return `<div class="heading"><h1>事例エクスプローラー</h1>
      ${searchBox('case-search', '178事例を全文検索（ID・コード・出典など）', cFilter.text || '')}</div>
    ${listToggle(list.length)}<div class="workspace">${caseList(list)}
    <article class="panel detail">${!c ? empty('条件に合う事例がありません') : `
      <div class="row spread wrap-row">
        <div class="row meta"><b class="q-id">${c.id}</b> ${esc(c.repo)} <span>Wave ${c.wave}</span><b>${c.priority}</b></div>
        <div class="row actions">
          <button data-action="read" aria-pressed="${!!state.read[c.id]}">${icon('done')}${state.read[c.id] ? '読了済み' : '読了'}</button>
          <button data-action="bookmark" aria-pressed="${!!state.bookmarks[c.id]}">${icon('bookmark')}お気に入り</button>
        </div>
      </div>
      <h2 class="title">${esc(c.title)}</h2>
      <div class="topics">${c.domains.map(id => `<a href="#domain/${id}">${esc(domainName(byDomain.get(id)))}</a>`).join('')}</div>
      ${easyMode() ? caseIntro(c.friendly) : ''}
      <div class="prose">
        ${markdown(c.summary)}
        <div class="references"><strong>一次出典</strong> ${markdown.inline(c.sources.replaceAll('\n', ' '))}</div>
        ${relatedDrills(c)}
        <hr>${markdown(c.body)}
        ${common.length ? `<h3>横断原則</h3>${common.map(p => markdown(p)).join('')}` : ''}
        <hr><small>収録元　${esc(c.file)}</small>
      </div>
      <button class="bottom-action" data-action="read" aria-pressed="${!!state.read[c.id]}">${icon('done')}${state.read[c.id] ? '読了済み' : '読了にする'}</button>
    `}</article></div>`;
}


function coreMatches() {
  return core.map((text, i) => ({ text, number: i + 1 }))
    .filter(rule => normalize(rule.text).includes(normalize(coreFilter)));
}
function coreView() {
  const rules = coreMatches();
  return `<section class="panel reading"><div class="row spread wrap-row">
    ${searchBox('core-search', 'コア22原則を検索', coreFilter)}
    <button data-action="copy-core" ${rules.length ? '' : 'disabled'}>${icon('copy')}Markdownをコピー（${rules.length}件）</button></div>
    ${rules.length ? `<ol class="prose core">${rules.map(rule => `<li value="${rule.number}">${markdown.inline(rule.text)}</li>`).join('')}</ol>` : empty('一致する原則はありません')}
  </section>`;
}
function groupCount(g) {
  return g.items.filter((_, i) => session().checked[`${g.id}-${i}`]).length;
}
function listSections(sections, active) {
  const label = active.items ? '全14領域' : '共通判定・6ゲート';
  return `<div class="section-picker"><span>${label}</span>${
    select('section-choice', label, sections.map(g => [g.id, g.title]), active.id, '')
  }</div><aside class="panel rail sections"><div class="list">${sections.map(item =>
    `<a href="#standard/${item.id}" aria-current="${item.id === active.id}">
      ${esc(item.title)} ${item.items ? `<span data-group="${item.id}">${groupCount(item)} / 6</span>` : icon('right')}</a>`
  ).join('')}</div></aside>`;
}
function checksView() {
  const s = session();
  return `<div class="panel session">
    <div class="row wrap-row"><b>レビュー</b>
    ${select('session', 'チェックセッション', state.sessions.map((s, i) => [i,s.name]), state.session, '')}
    <button data-action="add-session">${icon('plus')}新規作成</button></div>
    <div class="row wrap-row"><span id="checked-total">${Object.keys(s.checked).length} / 84 項目</span>
    <button data-action="copy-pr" title="記録のある全領域と表示中の領域をコピー">${icon('copy')}PR用Markdownをコピー</button></div>
    <form id="make-session" hidden><input id="name" maxlength="100" required placeholder="PR番号やプロジェクト名" aria-label="レビュー名"><button class="primary">作成</button></form>
  </div>
  <div class="workspace">${listSections(groups, group)}
    <article class="panel detail checklist">
      <h2>${esc(group.title)}</h2>
      <p class="muted">合格を確認した項目にチェックし、試験結果などのURLを残せます。</p>
      ${group.items.map((item, i) => {
        const id = `${group.id}-${i}`;
        return `<div class="check-row">
          <input type="checkbox" data-check="${id}" id="${id}" ${s.checked[id] ? 'checked' : ''}>
          <div><label class="prose" for="${id}">${markdown.inline(item)}</label>
          <label class="evidence">${icon('link')}<input type="url" aria-label="項目${i+1}の根拠URL" data-proof="${id}" placeholder="根拠URLを追加" value="${esc(s.evidence[id] || '')}"></label></div>
        </div>`;
      }).join('')}
      <h3>関連事例</h3>${caseLinks(group.cases)}
      <div class="prose">${markdown(group.extra)}</div>
    </article>
  </div>`;
}
function prMarkdown() {
  const { name, checked, evidence } = session();
  const title = name.replace(/[\\`*_{}[\]()<>#!|]/g, '\\$&');
  const lines = [`## 本番開発レビュー　${title}`];
  // Preserve unchecked rows for each reviewed area.
  for (const g of groups) {
    const ids = g.items.map((_, i) => `${g.id}-${i}`);
    if (g !== group && !ids.some(id => checked[id] || evidence[id])) continue;
    lines.push('', `### ${g.title}（${groupCount(g)} / 6）`, '');
    for (const [i, id] of ids.entries()) {
      const item = g.items[i].replace(/\[(PE-\d+)\]\([^)]+\)/g, '$1');
      const proof = (evidence[id] || '').trim();
      if (proof && !/^https?:\/\/[^\s<>"'\\]+$/i.test(proof)) {
        notify(`「${g.title}」の項目${i+1}に http または https のURLを入力してください`);
        return;
      }
      lines.push(`- [${checked[id] ? 'x' : ' '}] ${item}${proof ? '　根拠 <' + proof + '>' : ''}`);
    }
    lines.push('', '関連事例の一次出典', '');
    for (const id of g.cases) {
      const c = byCase.get(id);
      lines.push(`- ${id}（${c.repo}） ${c.sources.replaceAll('\n', ' ')}`);
    }
  }
  copy(lines.join('\n'));
}
const gateIntro = {id:'gate-summary', title:'CIの共通判定', body:standards.intro};
let review = reviews[0], selectedLines = new Set(), reason = '';
function startReview(item) {
  review = item;
  selectedLines.clear();
  reason = '';
  render();
}
function renderReview() {
  const correctLines = review.bug_lines;
  const complete = selectedLines.size === correctLines.length;
  const linesRight = complete && correctLines.every(n => selectedLines.has(n));
  const correct = review.choices.find(choice => choice.id === review.correct_choice);
  const passed = linesRight && reason === correct.id;
  const next = reviews[(reviews.indexOf(review) + 1) % reviews.length];
  const choices = reviews.map(item => [item.id, item.id + '　' + item.title]);
  return `<div class="heading"><h1>間違い探しPR道場 <span class="count">${reviews.length}問</span></h1>
    ${select('review-choice', '問題を選ぶ', choices, review.id, '')}</div>
    <article class="panel detail practice">
      <div class="row meta"><b class="q-id">${esc(review.id)}</b>${difficulty(review.difficulty)}${esc(review.domain)}</div>
      <h2 class="title">${esc(review.title)}</h2><p>${esc(review.context)}</p>
      <div class="code-head"><strong>${esc(review.filename)}</strong><span>${selectedLines.size} / ${correctLines.length} 行選択</span></div>
      <div class="diff-lines">${review.lines.map(({no, text}) => {
        const selected = selectedLines.has(no);
        const mark = reason && correctLines.includes(no) ? 'correct' : reason && selected ? 'wrong' : '';
        return `<button class="${mark}" data-action="line" data-value="${no}" aria-pressed="${selected}" ${reason ? 'disabled' : ''}><span>${no}</span><code>${esc(text) || ' '}</code></button>`;
      }).join('')}</div>
      <h3>その行を選ぶ理由は？</h3>
      <div class="options">${review.choices.map(({id, label}) => `<button data-action="reason" data-value="${esc(id)}"
        aria-pressed="${reason === id}" ${!complete || reason ? 'disabled' : ''}>${esc(id.toUpperCase())}　${esc(label)}</button>`).join('')}</div>
      ${reason ? `<section class="prose feedback" tabindex="-1">
        <h2>${passed ? '正解！' : 'もう一度、確認しよう'}</h2>
        <p>行の選択　${linesRight ? '正解' : '不正解'}　／　理由　${reason === correct.id ? '正解' : '不正解'}</p>
        <p class="lead"><b>正解は ${correctLines.join('・')} 行目</b>　${esc(correct.id.toUpperCase())}　${esc(correct.label)}</p>
        <p>${esc(review.explanation)}</p><h3>修正・再発防止のコード</h3>
        <pre><code>${esc(review.fixed_snippet)}</code></pre>
        ${glossary(review.glossary)}${caseLinks([review.source_pe])}
        <div class="row"><button data-action="retry">もう一度</button>
        <button class="primary" data-action="next-review">${next === reviews[0] ? '最初の問題へ' : '次の問題へ'}</button></div>
      </section>` : ''}
    </article>`;
}
function toggleLine(number, button) {
  if (reason) return;
  if (selectedLines.has(number)) selectedLines.delete(number);
  else if (selectedLines.size === review.bug_lines.length) return notify('選んだ行をもう一度押すと解除できます');
  else selectedLines.add(number);
  const scroll = $('.diff-lines').scrollLeft;
  const keyboard = button.matches(':focus-visible');
  render({top: false});
  $('.diff-lines').scrollLeft = scroll;
  if (keyboard) $(`[data-action="line"][data-value="${number}"]`).focus({preventScroll: true});
}

const shelves = { incident: incidents, playbook: playbooks, lab: labs };
let shelf = 'incident', incidentChoices = [];
const current = { incident: incidents[0], playbook: playbooks[0], lab: labs[0] };
function renderIncident(item) {
  const total = incidentChoices.reduce((sum, opt) => sum + opt.score, 0);
  const done = incidentChoices.length === item.steps.length;
  return `<p class="alert-banner">${esc(item.severity)}　${esc(item.alert_banner)}</p>
    ${item.steps.slice(0, incidentChoices.length + 1).map((step, i) => {
      const chosen = incidentChoices[i];
      return `<section class="stage" tabindex="-1"><h3>${i + 1} / 3　${esc(step.phase)}</h3>
        <p>${esc(step.situation)}</p>
        ${chosen ? `<p><b>あなたの対応</b>　${esc(chosen.text)}</p>
          <p class="lead"><b>${chosen.score} / 2 点</b>　${esc(chosen.outcome)}</p>
          ${chosen.score < 2 ? `<p>よりよい対応　${esc(step.options.find(o => o.score === 2).text)}</p>` : ''}` :
          `<div class="options">${step.options.map((opt, index) =>
            `<button data-action="respond" data-value="${index}">${esc(opt.text)}</button>`).join('')}</div>`}
      </section>`;
    }).join('')}
    ${done ? `<section class="feedback"><h2>振り返り　${total} / 6 点</h2>
      <p>${esc(item.postmortem_takeaway)}</p>${glossary(item.glossary)}${caseLinks(item.related_pes)}</section>` : ''}
    ${incidentChoices.length ? '<button data-action="restart">初動からやり直す</button>' : ''}`;
}
function renderOps() {
  if (location.hash === '#ops/limits' || location.hash === '#ops/discourse') {
    const limits = location.hash === '#ops/limits';
    const source = limits ? window.__KB_DATA__.limits : window.__KB_DATA__.discourse_excerpt;
    return `<div class="heading"><h1>${limits ? '本番開発バイブル' : 'Discourse の記録 70・71'}</h1>
      <a href="#ops">運用教材に戻る</a></div>
      <article class="panel detail prose">${markdown(source)}</article>`;
  }
  const documents = shelves[shelf], item = current[shelf];
  return `<div class="heading"><h1>障害対応RPG ＆ 本番運用</h1>
    ${segments({incident: '障害対応 10本', playbook: 'プレイブック 4本', lab: 'ラボ 10本'}, shelf, 'shelf')}</div>
    <div class="workspace"><div class="panel contents">${documents.map(doc =>
      `<button data-action="document" data-value="${doc.id}" aria-pressed="${item === doc}">${esc(doc.title)}</button>`).join('')}</div>
      <article class="panel detail practice"><h2 class="title">${esc(item.title)}</h2>
        ${shelf === 'incident' ? renderIncident(item) :
          `<small>${esc(item.file)}</small><div class="prose">${markdown(item.body)}</div>`}
      </article></div>`;
}
const stack = new Set();
function prescription() {
  const selected = groups.filter(g => stack.has(g.id));
  const handbook = 'https://github.com/Hiroto555/production-engineering-dojo/blob/main/knowledge/bible/';
  const rules = selected.map(g => {
    const items = g.items.map(text => '- [ ] ' + text.replaceAll('](../bible/', '](' + handbook));
    return `## ${g.title}\n${items.join('\n')}`;
  });
  return ['# AGENTS.md', '', '対象機能　' + selected.map(g => g.title).join('、'), '',
    '変更前に対象機能と影響範囲を確認してください。変更後は次の項目を確認し、PRにテスト結果と根拠を記載してください。',
    '', '# 本番リリース前チェックリスト', '', rules.join('\n\n')].join('\n');
}
function builder() {
  return `<section class="panel detail practice">
    <h2>スタック別 処方箋ビルダー</h2><p>アプリで使う機能を選んでください。</p>
    <div class="stack">${groups.map(g => `<label><input type="checkbox" data-stack="${g.id}" ${stack.has(g.id) ? 'checked' : ''}>${esc(g.title)}</label>`).join('')}</div>
    <button class="primary" data-action="prescription" ${stack.size ? '' : 'disabled'}>${icon('copy')}AGENTS.md とチェックリストを生成・コピー</button>
    <pre id="prescription" hidden></pre></section>`;
}

function renderStandards() {
  return `<div class="heading"><h1>本番開発標準</h1>${segments({
    1: '<span>Layer 1</span>コア原則', 2: '<span>Layer 2</span>チェックリスト',
    3: '<span>Layer 3</span>CIゲート', 4: '処方箋ビルダー'
  }, layer, 'layer')}</div>${layer === 4 ? builder() : layer === 1 ? coreView() : layer === 2 ? checksView() :
    `<div class="workspace">${listSections([gateIntro, ...gates], gate)}
      <article class="panel detail"><div class="row spread wrap-row"><h2>${esc(gate.title)}</h2>
      <button data-action="copy-gate">${icon('copy')}全文をコピー</button></div>
      <div class="prose">${markdown(gate.body)}</div></article></div>`}`;
}


function dashboard() {
  const read = Object.keys(state.read).length;
  const maxScore = Math.max(1, ...Object.values(stats.weakness).map(s => s.score));
  const total = advisories.reduce((sum, a) => sum + a.count, 0);
  const maxCases = Math.max(...domains.map(d => d.caseCount));
  const maxOss = Math.max(...domains.map(d => d.ossCount));
  return `<div class="heading"><h1>ダッシュボード</h1>${progress()}</div>
    <section class="panel overview">
      <div class="rates">${[['演習の習得率', stats.mastered, questions.length], ['事例の読了率', read, cases.length]].map(([label,n,all]) =>
        `<div><h2>${label}</h2><b>${percent(n,all)}</b> <span>${n} / ${all}</span>${meter(n,all)}</div>`).join('')}
      </div>
      <div class="row spread wrap-row"><h2>領域別の弱点</h2><small>各問の最新評価で集計　要復習 1点・見落とし 2点</small></div>
      <p class="muted">点数が高いほど色が濃くなります。領域を選ぶと、その領域の演習が開きます。</p>
      <div class="heatmap">${domains.map(d => {
        const {near, misses, answered, score} = stats.weakness[d.id];
        const detail = `${answered}問回答・要復習 ${near}問・見落とし ${misses}問`;
        return `<a class="heat h${answered ? Math.ceil(score * 4 / maxScore) : 'none'}" href="#practice/${d.id}" title="${detail}">
          <strong>${esc(domainName(d))}</strong><span>${answered ? `${score}点　見落とし ${misses}問` : '未回答'}</span></a>`;
      }).join('')}</div>
    </section>
    <div class="charts">
      <section class="panel chart">
        <h2>29領域の収録事例</h2>
        <p class="muted">事例は複数の領域に含まれます。領域名から事例を開けます。</p>
        <div class="bar-row legend"><b>領域</b><b>事例数</b><b>OSS数</b></div>
        ${domains.map(d => `<a class="bar-row" href="#domain/${d.id}" title="${esc(d.name)}">
          <span>${esc(domainName(d))}</span>
          <span>${meter(d.caseCount, maxCases)}${d.caseCount}</span>
          <span>${meter(d.ossCount, maxOss)}${d.ossCount}</span>
        </a>`).join('')}
      </section>
      <div><section class="panel chart">
        <h2>公式 Security Advisory　${total}件</h2>
        <p class="muted">18リポジトリの公表事例を、守るべき7つの境界に分類。</p>
        ${advisories.map(a => `<div class="boundary">
          <div class="row spread"><b>${a.id}　${esc(a.name)}</b><span>${a.count}件（${(a.count * 100 / total).toFixed(1)}%）</span></div>
          ${meter(a.count, total)}<small>${esc(a.review)}</small>
        </div>`).join('')}
      </section>
      <section class="panel chart"><h2>領域を横断する18原則</h2>
        <div class="prose">${principles.map(p => {
          const [, title, text] = p.match(/^\*\*(.*?)\*\*(.*)/) || ['',p,''];
          return `<details><summary>${esc(title)}</summary>${markdown(text)}</details>`;
        }).join('')}</div>
      </section></div>
    </div>`;
}


// Route only known IDs. Keeping hash links makes details shareable even on file: URLs.
function render({ top = true, keepInput = false } = {}) {
  const previous = $('.list')?.scrollTop || 0;
  const views = { dojo: renderDojo, pr: renderReview, ops: renderOps, cases: renderCases, standards: renderStandards, dashboard };
  $('#explanation').innerHTML = segments({easy: 'やさしい解説', technical: '技術仕様'},
    easyMode() ? 'easy' : 'technical', 'explanation');
  if (keepInput && tab === 'cases') {
    // Never replace an active search field during Japanese IME composition.
    const template = document.createElement('template');
    template.innerHTML = renderCases();
    for (const s of ['.workspace', '.mobile-list']) $(s).replaceWith($(s, template.content));
  } else if (keepInput && tab === 'standards') {
    const template = document.createElement('template');
    template.innerHTML = coreView();
    $('.reading').lastElementChild.replaceWith($('.reading', template.content).lastElementChild);
    $('[data-action="copy-core"]').replaceWith($('[data-action="copy-core"]', template.content));
  } else {
    main.innerHTML = views[tab]();
  }
  for (const a of $$('nav a')) {
    if (a.hash === '#' + tab) a.setAttribute('aria-current', 'page');
    else a.removeAttribute('aria-current');
  }
  document.title = $('h1').textContent + ' | Production Engineering Dojo';
  const list = $('.list'), current = $('.list [aria-current="true"]');
  if (list && current) {
    list.scrollTop = previous;
    const delta = current.getBoundingClientRect().top - list.getBoundingClientRect().top;
    if (delta < 0 || delta + current.offsetHeight > list.clientHeight) list.scrollTop += delta - list.clientHeight / 3;
  }
  if (top) window.scrollTo(0, 0);
}
function replaceHash(hash) {
  if (location.hash !== hash) history.replaceState(null, '', hash);
}
let destination = '';
function route() {
  const [name, id] = location.hash.slice(1).split('/');
  showList = false;
  if (name === 'question' && byQuestion.has(id)) {
    tab = 'dojo';
    if (!filteredQuestions().some(q => q.id === id)) {
      qFilter = {}; mode = 'sequence'; order = questions;
    }
    questionId = id; revealed = false;
  } else if (name === 'case' && byCase.has(id)) {
    tab = 'cases';
    if (!filteredCases().some(c => c.id === id)) cFilter = {};
    caseId = id;
  } else if (name === 'practice' && byDomain.has(id)) {
    tab = 'dojo'; qFilter = {domain: id}; mode = 'sequence'; order = questions;
    questionId = undefined; revealed = false;
  } else if (name === 'domain' && byDomain.has(id)) {
    tab = 'cases'; cFilter = {domain: id}; caseId = undefined;
  } else if (name === 'standard') {
    tab = 'standards';
    const g = groups.find(g => g.id === id);
    const ci = [gateIntro, ...gates].find(g => g.id === id);
    if (g) { group = g; layer = 2; }
    else if (ci) { gate = ci; layer = 3; }
    else if (/^layer-[1234]$/.test(id)) layer = +id.at(-1);
  } else tab = Object.hasOwn(tabs, name) ? name : 'dojo';
  render();
  if (destination) document.getElementById('md-' + destination)?.scrollIntoView();
  destination = '';
}
function updateMap(map, id, value) {
  if (value) map[id] = value;
  else delete map[id];
  return save();
}
main.addEventListener('input', event => {
  const field = event.target;
  if (field.id === 'note') {
    const saved = updateMap(state.notes, questionId, field.value);
    $('#saved').innerHTML = saved ? icon('done') + '保存済み' : '未保存';
  } else if (field.id === 'case-search') {
    cFilter.text = field.value; caseId = undefined;
    replaceHash('#cases');
    render({top: false, keepInput: true});
  } else if (field.id === 'core-search') {
    coreFilter = field.value;
    render({top: false, keepInput: true});
  } else if (field.dataset.proof) {
    updateMap(session().evidence, field.dataset.proof, field.value);
  }
});
main.addEventListener('change', event => {
  const el = event.target;
  if (el.id.startsWith('q-')) {
    qFilter[el.id.slice(2)] = el.value;
    if (mode === 'review' && el.id === 'q-status' && ['0', '1'].includes(el.value)) mode = 'sequence';
    revealed = false;
    questionId = undefined;
    render({top: false});
    replaceHash(questionId ? '#question/' + questionId : '#dojo');
  } else if (el.id.startsWith('c-')) {
    cFilter[el.id.slice(2)] = el.type === 'checkbox' ? el.checked : el.value;
    caseId = undefined; replaceHash('#cases'); render({top: false});
  } else if (el.id === 'review-choice') {
    startReview(reviews.find(item => item.id === el.value));
  } else if (el.dataset.stack) {
    if (el.checked) stack.add(el.dataset.stack);
    else stack.delete(el.dataset.stack);
    $('[data-action="prescription"]').disabled = !stack.size;
    $('#prescription').hidden = true;
  } else if (el.id === 'section-choice') {
    location.hash = '#standard/' + el.value;
  } else if (el.id === 'session') {
    state.session = +el.value;
    save(); render();
  } else if (el.dataset.check) {
    updateMap(session().checked, el.dataset.check, el.checked);
    $(`[data-group="${group.id}"]`).textContent = `${groupCount(group)} / 6`;
    $('#checked-total').textContent = `${Object.keys(session().checked).length} / 84 項目`;
  }
});
main.addEventListener('submit', event => {
  event.preventDefault();
  if (event.target.id !== 'make-session') return;
  const name = $('#name').value.trim();
  if (!name || state.sessions.some(s => s.name === name)) return notify('重複しない名前を入力してください');
  state.session = state.sessions.push(newSession(name)) - 1;
  save(); render();
});
document.addEventListener('click', event => {
  const link = event.target.closest('a[href^="#"]');
  if (link && !event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey) {
    destination = link.dataset.anchor || '';
    if (location.hash === link.hash) { event.preventDefault(); route(); }
    return;
  }
  const button = event.target.closest('button[data-action]');
  if (!button) return;
  const {action, value} = button.dataset;
  switch (action) {
    case 'explanation':
      state.explanation = value;
      save(); render({top: false}); break;
    case 'hint': showHint(button); break;
    case 'line': toggleLine(+value, button); break;
    case 'reason':
      reason = value; render({top: false});
      $('.feedback').focus(); break;
    case 'retry': startReview(review); break;
    case 'next-review': startReview(reviews[(reviews.indexOf(review) + 1) % reviews.length]); break;
    case 'shelf': shelf = value; render(); break;
    case 'document':
      if (current[shelf].id !== value && shelf === 'incident') incidentChoices = [];
      current[shelf] = shelves[shelf].find(doc => doc.id === value);
      render(); $('.practice').scrollIntoView({block: 'start'}); break;
    case 'respond':
      incidentChoices.push(current.incident.steps[incidentChoices.length].options[+value]);
      render({top: false});
      $$('.stage')[incidentChoices.length - 1].focus(); break;
    case 'restart': incidentChoices = []; render(); break;
    case 'prescription':
      $('#prescription').textContent = prescription();
      $('#prescription').hidden = false;
      copy($('#prescription').textContent); break;
    case 'theme':
      state.theme = state.theme === 'dark' ? 'light' : 'dark';
      setTheme(); save(); break;
    case 'backup': resetImport(); $('#transfer').showModal(); break;
    case 'close': $('#transfer').close(); break;
    case 'export': exportBackup(); break;
    case 'import':
      if (!pending) break;
      state = pending; pending = null;
      questionId = state.question; qFilter = {}; cFilter = {};
      mode = 'sequence'; order = questions; revealed = false;
      computeStats(); setTheme(); save(); $('#transfer').close();
      replaceHash('#dojo'); route(); notify('学習データを復元しました'); break;
    case 'reset':
      if (tab === 'dojo') {
        qFilter = {}; mode = 'sequence'; order = questions; revealed = false;
      } else if (tab === 'cases') cFilter = {};
      else coreFilter = '';
      replaceHash('#' + tab); render(); break;
    case 'toggle-list':
      showList = !showList; render({top: false}); break;
    case 'prev': step(-1); break;
    case 'next': step(1); break;
    case 'mode': switchMode(value); break;
    case 'sequence': qFilter = {}; switchMode('sequence'); break;
    case 'reveal': toggleAnswer(); break;
    case 'grade': step(1, +value); break;
    case 'read': case 'bookmark': {
      const map = action === 'read' ? state.read : state.bookmarks;
      updateMap(map, caseId, !map[caseId]);
      const removed = action === 'bookmark' && cFilter.bookmarked && !map[caseId];
      if (removed) replaceHash('#cases');
      render({top: removed}); break;
    }
    case 'layer': layer = +value; replaceHash('#standard/layer-' + layer); render(); break;
    case 'add-session':
      $('#make-session').hidden = !$('#make-session').hidden;
      $('#name').focus(); break;
    case 'copy-core':
      copy(coreMatches().map(r => `${r.number}. ${r.text}`).join('\n')); break;
    case 'copy-pr': prMarkdown(); break;
    case 'copy-gate': copy(`### ${gate.title}\n\n${gate.body}`); break;
    case 'copy-code': copy($('pre code', button.closest('.code-block')).textContent); break;
  }
});
document.addEventListener('keydown', event => {
  if (tab !== 'dojo' || $('#transfer').open || event.repeat || event.isComposing ||
      event.ctrlKey || event.metaKey || event.altKey || event.shiftKey ||
      event.target.closest('input, select, textarea, [contenteditable]')) return;
  if (event.code === 'Space') {
    if (event.target.closest('button,summary')) return;
    event.preventDefault(); toggleAnswer();
  } else if (revealed && ['1', '2', '3'].includes(event.key)) {
    event.preventDefault(); step(1, +event.key);
  }
});

$('nav').innerHTML = Object.entries(tabs).map(([id, title]) =>
  `<a href="#${id}">${icon(id)}${title}</a>`).join('');
$('#backup').innerHTML = icon('backup') + '<span>学習データ</span>';
$('[data-action="close"]').innerHTML = icon('close');
setTheme();
history.scrollRestoration = 'manual';
window.addEventListener('hashchange', route);
route();
})();
