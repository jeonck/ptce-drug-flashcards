#!/usr/bin/env python3
"""Build index.html with embedded drug data from ../medical-prep/drug-flashcards.csv"""
import csv, json, os

here = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(here, "..", "medical-prep", "drug-flashcards.csv")
rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))
data = [{"id": i, "g": r["generic"], "b": r["brand"], "c": r["class_ko"],
         "u": r["use_ko"], "cat": r["category"]} for i, r in enumerate(rows)]
# Memorization content: name-ending table, traps, look-alike pairs, one hook per card
tips = json.load(open(os.path.join(here, "tips.json"), encoding="utf-8"))
missing = [d["g"] for d in data if d["g"] not in tips["hooks"]]
if missing:
    print("no hook in tips.json:", ", ".join(missing))

template = r"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>PTCE 약 이름 플래시카드 — 간격 반복 학습</title>
<meta name="description" content="에빙하우스 망각곡선 기반 간격 반복(SM-2)으로 PTCE 상위 처방약 200개의 성분명·상품명·계열·용도를 외우는 웹앱">
<style>
:root{--bg:#f4f6f8;--card:#fff;--ink:#1a202c;--muted:#718096;--accent:#2b6cb0;--line:#e2e8f0}
@media(prefers-color-scheme:dark){:root{--bg:#171923;--card:#232733;--ink:#edf2f7;--muted:#a0aec0;--accent:#63b3ed;--line:#2d3748}}
*{box-sizing:border-box}
body{font-family:-apple-system,'Segoe UI','Malgun Gothic',sans-serif;background:var(--bg);color:var(--ink);margin:0;padding:20px 16px 48px}
.wrap{max-width:600px;margin:0 auto}
h1{font-size:21px;margin:4px 0 2px}
.sub{color:var(--muted);font-size:14px;margin:0 0 16px;line-height:1.5}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-bottom:14px}
.stat{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 6px;text-align:center}
.stat b{display:block;font-size:20px}
.stat span{font-size:12px;color:var(--muted)}
.controls{display:flex;gap:8px;margin-bottom:14px;flex-wrap:wrap}
select,button{font-size:14px;border-radius:10px;border:1px solid var(--line);background:var(--card);color:var(--ink);padding:9px 12px;cursor:pointer}
select{flex:1;min-width:140px}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;min-height:280px;
display:flex;flex-direction:column;align-items:center;justify-content:center;padding:30px 24px;cursor:pointer;text-align:center;
box-shadow:0 6px 22px rgba(0,0,0,.07);user-select:none}
.cat{font-size:13px;color:var(--accent);font-weight:700;margin-bottom:12px}
.front{font-size:36px;font-weight:800;line-height:1.25;word-break:break-word}
.back{display:grid;grid-template-columns:auto 1fr;gap:10px 16px;align-items:baseline;text-align:left;margin:0;font-size:19px;line-height:1.4;word-break:keep-all;overflow-wrap:anywhere}
.was{font-size:19px;font-weight:700}
.lbl{color:var(--muted);font-size:14px;margin-top:14px}
.front.none{font-size:22px}
.front+.back{margin-top:18px}
.back dt{color:var(--muted);font-size:14px;white-space:nowrap}
.back dd{margin:0}
.back .cls{color:var(--accent);font-weight:700}
.hint{color:var(--muted);font-size:13px;margin-top:18px}
.speak{margin-top:14px}
.speakmsg{color:var(--muted);font-size:13px;margin-top:8px}
.speakmsg:empty{display:none}
.grades{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:14px}
.grades button{padding:13px 4px;font-weight:700;border:0;color:#fff}
.grades small{display:block;font-weight:400;font-size:11px;opacity:.9;margin-top:2px}
.g-again{background:#c53030}.g-hard{background:#dd6b20}.g-good{background:#2f855a}.g-easy{background:#2b6cb0}
.grades button:disabled{opacity:.35;cursor:default}
.done{text-align:center;padding:40px 20px}
.done .big{font-size:44px}
.panel{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;margin-top:22px;font-size:14px;line-height:1.65}
.panel h2{font-size:16px;margin:0 0 8px}
.panel p{margin:6px 0;color:var(--muted)}
.panel b{color:var(--ink)}
.bar{height:8px;background:var(--line);border-radius:99px;overflow:hidden;margin:10px 0 4px}
.bar i{display:block;height:100%;background:var(--accent);width:0}
.foot{display:flex;gap:8px;margin-top:14px;flex-wrap:wrap}
.foot button{flex:1}
kbd{background:var(--line);border-radius:4px;padding:1px 6px;font-size:12px}
mark{background:none;color:var(--accent);font-weight:800}
.hint.on{color:var(--ink);font-size:15px;line-height:1.6}
.hint.on div+div{margin-top:4px}
.notes:empty{display:none}
#more .note{background:var(--card);border:1px solid var(--line)}
.notes{width:100%;margin-top:16px;text-align:left;font-size:14.5px;line-height:1.55}
.note{background:var(--bg);border-radius:10px;padding:9px 12px;margin-top:8px}
.note small{display:block;color:var(--muted);font-size:12px;font-weight:700}
.tabs{display:grid;grid-template-columns:repeat(4,1fr);gap:4px;background:var(--bg);border-radius:12px;padding:4px;margin:12px 0}
.tabs button{border:0;background:none;padding:10px 2px;font-size:13.5px;color:var(--muted);white-space:nowrap}
.tabs button[aria-selected=true]{background:var(--card);color:var(--ink);font-weight:700;box-shadow:0 1px 4px rgba(0,0,0,.12)}
.lead{display:flex;align-items:center;gap:10px;margin:0 0 6px}
.panel .lead p{flex:1;margin:0}
.lead button{white-space:nowrap}
.row{padding:10px 0;border-top:1px dashed var(--line)}
.row .top{display:flex;gap:12px;align-items:baseline}
.row .key{color:var(--accent);font-weight:800;font-size:15px;flex:0 0 116px;overflow-wrap:anywhere}
.row .val{flex:1}
.row .sub2{color:var(--muted);font-size:13px;margin-top:2px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.two div{background:var(--bg);border-radius:10px;padding:8px 10px;overflow-wrap:anywhere}
.two span{display:block;color:var(--muted);font-size:13px}
.steps{margin:0;padding-left:20px}
.steps li{margin:10px 0}
.ask{word-break:keep-all;font-size:17px;line-height:1.5;margin-top:12px}
.tap{color:var(--accent);font-size:15px;font-weight:700;margin-top:22px}
.hintbtn{margin-top:8px;border:0;background:none;color:var(--muted);font-size:13px}
.hintbtn[hidden],.hint:empty{display:none}
#tipbody .card{min-height:230px;padding:22px 18px;box-shadow:none;background:var(--bg)}
#tipbody .front{font-size:29px}
#tipbody .ans{margin-top:16px;padding-top:14px;border-top:1px solid var(--line);width:100%;font-size:16px}
#tipbody .ans .sub2{color:var(--muted);font-size:14px;margin-top:6px}
.tipbtns{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:10px}
.tipbtns button{padding:13px 4px;font-weight:700}
.groups{width:100%;margin-bottom:10px}
</style>
</head>
<body>
<div class="wrap">
<h1>PTCE 약 이름 플래시카드</h1>
<p class="sub">에빙하우스 망각곡선 기반 간격 반복(SM-2). 잊어버리기 직전에 다시 보여줘서 최소 반복으로 장기기억에 넣는 방식이야. 진행 상황은 이 브라우저에 저장돼.</p>

<div class="stats">
  <div class="stat"><b id="s-due">–</b><span>오늘 복습</span></div>
  <div class="stat"><b id="s-new">–</b><span>새 카드</span></div>
  <div class="stat"><b id="s-done">–</b><span>오늘 완료</span></div>
  <div class="stat"><b id="s-master">–</b><span>숙달 (21일+)</span></div>
</div>

<div class="controls">
  <select id="cat" aria-label="카테고리"></select>
  <select id="dir" aria-label="방향">
    <option value="g2b">성분명 → 상품명</option>
    <option value="b2g">상품명 → 성분명</option>
  </select>
  <select id="newlimit" aria-label="하루 새 카드">
    <option value="10">새 카드 하루 10개</option>
    <option value="25" selected>새 카드 하루 25개</option>
    <option value="50">새 카드 하루 50개</option>
    <option value="9999">새 카드 제한 없음</option>
  </select>
  <select id="voice" aria-label="발음 음성">
    <option value="file">발음: 음성 파일</option>
    <option value="device">발음: 기기 음성</option>
  </select>
</div>

<div class="card" id="card"></div>
<div class="grades" id="grades">
  <button class="g-again" data-q="0">몰라<small>10분 뒤</small></button>
  <button class="g-hard" data-q="3">어려워<small id="iv-hard"></small></button>
  <button class="g-good" data-q="4">알아<small id="iv-good"></small></button>
  <button class="g-easy" data-q="5">쉬워<small id="iv-easy"></small></button>
</div>
<div class="notes" id="more"></div>
<div class="bar"><i id="barfill"></i></div>
<p class="sub" id="queueinfo" style="text-align:center"></p>

<div class="panel" id="tips">
<h2>암기 노하우</h2>
<div class="tabs" role="tablist">
  <button role="tab" data-t="stems">끝말</button>
  <button role="tab" data-t="traps">함정</button>
  <button role="tab" data-t="pairs">헷갈리는 쌍</button>
  <button role="tab" data-t="how">외우는 법</button>
</div>
<div id="tipbody" role="tabpanel"></div>
</div>

<div class="panel">
<h2>망각곡선과 복습 간격</h2>
<p>에빙하우스 실험에서 사람은 배운 뒤 <b>1시간 뒤 약 56%, 하루 뒤 약 66%, 한 달 뒤 약 79%</b>를 잊어. 그런데 잊기 직전에 한 번 복습하면 곡선이 완만해져서, 다음 복습까지 버티는 기간이 길어져.</p>
<p>이 앱은 그 원리를 SM-2 알고리즘으로 구현했어. 맞히면 간격이 <b>1일 → 6일 → 그다음부터는 카드별 난이도 계수만큼</b> 늘어나고, 틀리면 처음부터 다시 시작해. 그래서 잘 아는 카드는 한 달에 한 번, 어려운 카드만 자주 보게 돼.</p>
<p>사용법: 카드를 보고 상품명·계열·용도를 <b>소리 내어</b> 말한 뒤 눌러서 확인하고, 솔직하게 채점해. 과장해서 "쉬워"를 누르면 간격이 너무 길어져서 오히려 잊어버려. 키보드 <kbd>Space</kbd> 뒤집기, <kbd>1</kbd>~<kbd>4</kbd> 채점.</p>
<p>발음이 안 들리면 휴대폰의 <b>무음 모드와 미디어 볼륨</b>을 확인하고, 위의 <b>발음</b> 메뉴에서 음성 파일과 기기 음성을 바꿔봐. 앱 안의 브라우저라면 Chrome이나 Safari에서 열어줘.</p>
</div>

<div class="foot">
  <button id="export">진행 상황 내보내기</button>
  <button id="import">가져오기</button>
  <button id="reset">초기화</button>
  <input type="file" id="importfile" accept=".json" hidden>
</div>
</div>

<script>
const DATA = __DATA__;
const TIPS = __TIPS__;
const KEY = 'ptce-drug-srs-v1';
const DAY = 86400000;
let store = JSON.parse(localStorage.getItem(KEY) || '{}');
store.cards = store.cards || {};       // id -> {ef, reps, interval, due, lapses}
store.log = store.log || {};           // 'YYYY-MM-DD' -> {done, newSeen}
let queue = [], cur = null, flipped = false;

const $ = id => document.getElementById(id);
const today = () => new Date().toISOString().slice(0,10);
function dayLog(){ const t = today(); store.log[t] = store.log[t] || {done:0, newSeen:0}; return store.log[t]; }
function save(){ localStorage.setItem(KEY, JSON.stringify(store)); }
function state(id){ return store.cards[id] || null; }

function buildQueue(){
  const cat = $('cat').value, limit = +$('newlimit').value;
  const now = Date.now(), log = dayLog();
  const pool = DATA.filter(d => cat === '전체' || d.cat === cat)
    .filter(d => $('dir').value === 'g2b' || d.b !== '—');  // no brand name to show on the front
  const due = pool.filter(d => { const s = state(d.id); return s && s.due <= now; })
                  .sort((a,b) => state(a.id).due - state(b.id).due);
  let fresh = pool.filter(d => !state(d.id));
  const allowance = Math.max(0, limit - log.newSeen);
  fresh = fresh.slice(0, allowance);
  queue = [...due, ...fresh];
  // stats over whole deck
  const allDue = DATA.filter(d => { const s = state(d.id); return s && s.due <= now; }).length;
  const allNew = DATA.filter(d => !state(d.id)).length;
  const mastered = DATA.filter(d => { const s = state(d.id); return s && s.interval >= 21; }).length;
  $('s-due').textContent = allDue;
  $('s-new').textContent = allNew;
  $('s-done').textContent = log.done;
  $('s-master').textContent = mastered;
  const total = DATA.length, started = total - allNew;
  $('barfill').style.width = (started/total*100) + '%';
  $('queueinfo').textContent = '시작한 카드 ' + started + ' / ' + total +
    (queue.length ? ' · 이번 세션 남은 카드 ' + queue.length + '개' : '');
}

function intervalFor(s, q){
  // SM-2: returns next interval in days
  if (q < 3) return 0;
  if (!s || s.reps === 0) return q === 5 ? 4 : 1;
  if (s.reps === 1) return q === 3 ? 3 : q === 5 ? 10 : 6;
  const ef = s.ef || 2.5;
  const mult = q === 3 ? 1.2 : q === 5 ? ef * 1.3 : ef;
  return Math.max(s.interval + 1, Math.round(s.interval * mult));
}
function fmtIv(d){ return d === 0 ? '10분 뒤' : d < 30 ? d + '일 뒤' : Math.round(d/30*10)/10 + '개월 뒤'; }

// ---- memorization tips (tips.json) ----
const STEMS = TIPS.stems.flatMap(x => x.items).map(x => ({...x, rx: new RegExp(x.re, 'i')}));
const stemOf = g => STEMS.find(x => x.rx.test(g)) || null;
const byName = Object.fromEntries(DATA.map(d => [d.g, d]));
const bold = t => t.replace(/\*\*(.+?)\*\*/g, '<mark>$1</mark>');
function markStem(g){ const x = stemOf(g); return x ? g.replace(x.rx, '<mark>$&</mark>') : g; }
const className = d => d.c.replace(/ \([a-z]*-[a-z]*\)$/, '');  // the ending is shown separately
const initial = t => '<b>' + t.slice(0, 2) + '…</b>';
// Each step gives a little more, so recall still does the work
function hintSteps(d, dir){
  const x = stemOf(d.g);
  if (dir === 'b2g') return ['용도는 <b>' + d.u + '</b>', '계열은 <b>' + className(d) + '</b>', '성분명은 ' + initial(d.g)];
  return x
    ? ['끝말을 봐. <b>' + x.s + '</b>는 어떤 계열이었지?', '<b>' + x.k + '</b> · ' + x.cue, '상품명은 ' + (d.b === '—' ? '따로 없어' : initial(d.b))]
    : ['용도는 <b>' + d.u + '</b>', '상품명은 ' + (d.b === '—' ? '따로 없어' : initial(d.b))];
}
function notesFor(d){
  const box = (t, h) => '<div class="note"><small>' + t + '</small>' + h + '</div>';
  const hook = TIPS.hooks[d.g] ? '<div class="notes">' + box('🔗 이름 고리', bold(TIPS.hooks[d.g])) + '</div>' : '';
  let h = '';
  const x = stemOf(d.g), trap = TIPS.traps.find(t => t.g.includes(d.g));
  if (x){
    const kin = DATA.filter(o => o.id !== d.id && stemOf(o.g) === x).map(o => o.g);
    h += box('🧩 끝말 ' + x.s, x.cue + (kin.length ? '<br>같은 끝말: ' + kin.join(', ') : ''));
  }
  if (trap) h += box('🪤 끝말 함정', trap.looks + ' 아니야. ' + trap.why + '.');
  TIPS.pairs.forEach(p => {
    const i = p[0][0] === d.g ? 0 : p[1][0] === d.g ? 1 : -1;
    if (i >= 0) h += box('👀 헷갈리지 마', '<b>' + p[1-i][1] + '</b>(' + p[1-i][2] + ')와 다른 약. ' + p[2]);
  });
  return {hook, more: h};  // hook goes on the card, the rest below the grade buttons so they stay in reach
}
// Question cards for the tips panel: q = front, ask = question line, a = answer
const exOf = y => DATA.filter(d => stemOf(d.g) && stemOf(d.g).s === y.s).slice(0, 3).map(d => d.g).join(', ');
const tipCards = {
  stems: () => TIPS.stems.filter((x, i) => tipGroup === '' || +tipGroup === i).flatMap(x => x.items).map(y => ({
    q: y.s, ask: '어떤 계열이고 어디에 쓰는 약이야?', a: '<b>' + y.k + '</b> · ' + y.u, sub: y.cue + '<br>예: ' + exOf(y)})),
  traps: () => TIPS.traps.map(t => ({
    q: t.g.join('<br>'), ask: t.looks, a: '아니야. <b>' + t.real + '</b>', sub: t.why + '.'})),
  pairs: () => TIPS.pairs.map(p => ({
    q: p[0][1] + '<br>' + p[1][1], ask: '각각 어디에 쓰는 약이야?',
    a: '<div class="two">' + [0, 1].map(i => '<div><b>' + p[i][1] + '</b><span>' + p[i][2] + '</span></div>').join('') + '</div>', sub: p[2]}))
};
let tipTab = 'stems', tipGroup = '', tipList = false, tipDeck = [], tipOpen = false, tipTotal = 0;
function startTips(){ tipDeck = tipCards[tipTab] ? tipCards[tipTab]() : []; tipTotal = tipDeck.length; tipOpen = false; renderTips(); }
function renderTips(){
  document.querySelectorAll('.tabs button').forEach(b => b.setAttribute('aria-selected', b.dataset.t === tipTab));
  const body = $('tipbody');
  if (tipTab === 'how'){
    body.innerHTML = '<ol class="steps"><li><b>끝말부터 외워.</b> 끝말 카드를 하루에 한 묶음씩 넘겨.</li>' +
      '<li><b>답을 보기 전에 소리 내어 말해.</b> 끝말 → 계열 → 용도 → 상품명 순서로 떠올려.</li>' +
      '<li><b>상품명은 이름 고리로 걸어.</b> 약 카드를 뒤집으면 한 줄로 나와.</li>' +
      '<li><b>채점은 솔직하게.</b> 힌트를 봤으면 "어려워", 그래도 몰랐으면 "몰라"를 눌러.</li></ol>' +
      '<p>이름 고리는 기억을 돕는 연상이야. 실제 어원과 다를 수 있어.</p>';
    return;
  }
  const c = tipDeck[0];
  let h = '<div class="lead"><p>' + (tipList ? '전체 ' + tipTotal + '개' : '외운 카드 ' + (tipTotal - tipDeck.length) + ' / ' + tipTotal) +
    '</p><button id="tiplist">' + (tipList ? '카드로 풀기' : '답 목록 보기') + '</button></div>';
  if (tipTab === 'stems') h += '<select class="groups" id="tipgroup" aria-label="끝말 묶음"><option value="">모든 끝말</option>' +
    TIPS.stems.map((x, i) => '<option value="' + i + '">' + x.group + ' (' + x.items.length + ')</option>').join('') + '</select>';
  if (tipList) h += tipCards[tipTab]().map(x => '<div class="row">' + (tipTab === 'pairs' ? x.a + '<div class="sub2">' + x.sub + '</div>' :
    '<div class="top"><div class="key">' + x.q + '</div><div class="val">' + x.a + '<div class="sub2">' + x.sub + '</div></div></div>') + '</div>').join('');
  else if (!c) h += '<div class="card" id="tipcard"><div class="front">🎉 다 외웠어!</div><div class="tap">눌러서 다시 풀기</div></div>';
  else h += '<div class="card" id="tipcard"><div class="front">' + c.q + '</div><div class="ask">' + c.ask + '</div>' +
    (tipOpen ? '<div class="ans">' + c.a + '<div class="sub2">' + c.sub + '</div></div></div>' +
      '<div class="tipbtns"><button id="tipagain">다시 볼래</button><button id="tipok">외웠어</button></div>'
      : '<div class="tap">눌러서 답 보기</div></div>');
  body.innerHTML = h;
  $('tiplist').onclick = () => { tipList = !tipList; startTips(); };
  if ($('tipgroup')){ $('tipgroup').value = tipGroup; $('tipgroup').onchange = e => { tipGroup = e.target.value; startTips(); }; }
  if ($('tipcard')) $('tipcard').onclick = () => { if (!c) startTips(); else if (!tipOpen){ tipOpen = true; renderTips(); } };
  const next = keep => { tipDeck.shift(); if (keep) tipDeck.push(c); tipOpen = false; renderTips(); };
  if ($('tipok')){ $('tipok').onclick = () => next(false); $('tipagain').onclick = () => next(true); }
}
document.querySelectorAll('.tabs button').forEach(b => b.onclick = () => { tipTab = b.dataset.t; startTips(); });

function render(){
  buildQueue();
  cur = queue[0] || null;
  flipped = false;
  $('more').innerHTML = '';
  const card = $('card');
  document.querySelectorAll('#grades button').forEach(b => b.disabled = !cur);
  if (!cur){
    const log = dayLog();
    card.innerHTML = '<div class="done"><div class="big">🎉</div><div class="front" style="font-size:24px">오늘 몫 끝!</div>' +
      '<p class="sub">오늘 ' + log.done + '장 완료했어. 복습 예정 카드가 생기면 여기에 다시 나타날 거야.<br>새 카드를 더 보고 싶으면 위에서 하루 개수를 늘려줘.</p></div>';
    return;
  }
  const dir = $('dir').value;
  const front = dir === 'g2b' ? cur.g : cur.b;
  card.innerHTML = '<div class="cat">' + (state(cur.id) ? '복습' : '새 카드') + '</div>' +
    '<div class="front">' + front + '</div>' +
    '<div class="ask">' + (dir === 'g2b' ? '미국 대표 상품명' : '성분명') + ' · 계열 · 용도는?</div>' +
    // the audio says the generic name, which is the answer in the other direction
    (dir === 'g2b' ? '<button class="speak" id="speak">🔊 발음 듣기</button><div class="speakmsg" id="speakmsg" role="status"></div>' : '') +
    '<div class="tap">눌러서 답 보기</div>' +
    '<button class="hintbtn" id="hintbtn"></button>' +
    '<div class="hint" id="hinttext"></div>';
  if ($('speak')) $('speak').onclick = e => { e.stopPropagation(); speak(cur.g); };
  const steps = hintSteps(cur, dir);
  let shown = 0;
  const label = () => { $('hintbtn').textContent = '💡 힌트 ' + (shown ? '하나 더 ' : '') + '(' + shown + '/' + steps.length + ')'; };
  label();
  $('hintbtn').onclick = e => {
    e.stopPropagation();
    if (shown < steps.length) shown++;
    if (dir === 'g2b') card.querySelector('.front').innerHTML = markStem(cur.g);
    $('hinttext').className = 'hint on';
    $('hinttext').innerHTML = steps.slice(0, shown).map(t => '<div>' + t + '</div>').join('');
    label();
    $('hintbtn').hidden = shown === steps.length;
  };
  const s = state(cur.id);
  $('iv-hard').textContent = fmtIv(intervalFor(s,3));
  $('iv-good').textContent = fmtIv(intervalFor(s,4));
  $('iv-easy').textContent = fmtIv(intervalFor(s,5));
}
function flip(){
  if (!cur) return;
  flipped = true;
  const dir = $('dir').value;
  const front = dir === 'g2b' ? cur.g : cur.b;
  const answer = dir === 'g2b' ? cur.b : cur.g;
  const notes = notesFor(cur);
  $('card').innerHTML = '<div class="cat">' + cur.cat + '</div>' +
    '<div class="was">' + (dir === 'g2b' ? markStem(front) : front) + '</div>' +
    '<div class="lbl">' + (dir === 'g2b' ? '상품명' : '성분명') + '</div>' +
    '<div class="front' + (answer === '—' ? ' none' : '') + '">' + (answer === '—' ? '없음 (성분명으로 불러)' : (dir === 'b2g' ? markStem(answer) : answer).replace(/\/(?!mark)/, '/<wbr>')) + '</div>' +
    '<dl class="back">' +
    '<dt>계열</dt><dd class="cls">' + className(cur) + '</dd><dt>용도</dt><dd>' + cur.u + '</dd></dl>' +
    '<button class="speak" id="speak">🔊 발음 듣기</button>' +
    '<div class="speakmsg" id="speakmsg" role="status"></div>' +
    '<div class="hint">얼마나 잘 알았어?</div>' + notes.hook;
  $('more').innerHTML = notes.more;
  $('speak').onclick = e => { e.stopPropagation(); speak(cur.g); };
}
let currentUtt = null;  // keep reference: mobile Chrome GCs utterances mid-speech
function speakMsg(t){ const el = $('speakmsg'); if (el) el.textContent = t; }
// iPhone silent switch mutes speech unless the page is in a "playback" audio session
let silentClip = null;
const IS_IOS = /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
function preferPlaybackAudio(){
  if (!IS_IOS) return;
  try {
    if (navigator.audioSession) navigator.audioSession.type = 'playback';
    if (!silentClip){
      // 0.05s of silence: 8 kHz, 8-bit mono WAV
      silentClip = new Audio('data:audio/wav;base64,UklGRrQBAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YZABAACA' + 'gICA'.repeat(133));
    }
    silentClip.play().catch(() => {});
  } catch (e) {}
}
// Same speaker as jeonck/talk (assets/js/practice.js, TTS.pick): keep the order in sync
const VOICE_ORDER = ['Google US English', 'Samantha', 'Microsoft Aria', 'Microsoft Jenny', 'Alex', 'Karen', 'Daniel'];
function pickVoice(){
  const en = (speechSynthesis.getVoices() || []).filter(v => /^en(-|_)/i.test(v.lang || ''));
  for (const name of VOICE_ORDER){
    const v = en.find(v => (v.name || '').startsWith(name));
    if (v) return v;
  }
  return en.find(v => /^en(-|_)US/i.test(v.lang)) || en[0] || null;
}
if ('speechSynthesis' in window) speechSynthesis.getVoices();  // start loading the list before the first tap
// Device speech can be silent on iPhone with no error, so iOS defaults to the mp3s made by make_audio.py
const VOICE_KEY = 'ptce-voice';
$('voice').value = localStorage.getItem(VOICE_KEY) || (IS_IOS ? 'file' : 'device');
$('voice').onchange = () => { localStorage.setItem(VOICE_KEY, $('voice').value); speakMsg(''); };
const player = new Audio();
const audioFile = text => 'audio/' + text.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') + '.mp3';
function speak(text){
  if ($('voice').value === 'device'){ player.pause(); speakDevice(text); return; }
  if ('speechSynthesis' in window && (speechSynthesis.speaking || speechSynthesis.pending)) speechSynthesis.cancel();
  currentUtt = null;
  try { if (IS_IOS && navigator.audioSession) navigator.audioSession.type = 'playback'; } catch (e) {}
  player.onplaying = () => speakMsg('재생 중…');
  player.onended = () => speakMsg('');
  speakMsg('');
  player.src = audioFile(text);
  player.play().catch(e => {
    if (e.name === 'AbortError') return;  // replaced by a newer tap
    if (e.name === 'NotAllowedError') speakMsg('브라우저가 소리를 막았어. 한 번 더 눌러줘.');
    else speakDevice(text);  // no file for this card, or offline
  });
}
function speakDevice(text){
  if (!('speechSynthesis' in window)){
    speakMsg('이 앱 안의 브라우저는 발음 듣기를 지원하지 않아. Chrome이나 Safari에서 열어줘.');
    return;
  }
  const synth = window.speechSynthesis;
  const say = (voice, retry) => {
    const u = new SpeechSynthesisUtterance(text.replace(/\//g, ' '));
    if (voice) u.voice = voice;
    u.lang = voice ? voice.lang : 'en-US'; u.rate = 0.85;
    currentUtt = u;
    const timer = setTimeout(() => {
      if (currentUtt === u) speakMsg('소리가 시작되지 않아. 휴대폰 설정에서 영어 음성(TTS)이 설치돼 있는지 확인해줘.');
    }, 4000);
    u.onstart = () => { clearTimeout(timer); if (currentUtt === u) speakMsg('재생 중…'); };
    u.onend = () => { clearTimeout(timer); if (currentUtt === u){ currentUtt = null; speakMsg(''); } };
    u.onerror = e => {
      clearTimeout(timer);
      if (currentUtt !== u) return;  // replaced by a newer tap
      currentUtt = null;
      // cancel() below can also drop the utterance queued right after it
      if (retry && (e.error === 'canceled' || e.error === 'interrupted')) say(voice, false);
      // the list can include voices that are not installed: fall back to the default one
      else if (voice) say(null, false);
      else speakMsg('발음을 재생하지 못했어 (' + e.error + '). Chrome이나 Safari에서 다시 시도해줘.');
    };
    synth.speak(u);
  };
  // speak() must run synchronously inside the tap, or mobile browsers may block it
  speakMsg('');
  currentUtt = null;
  if (synth.speaking || synth.pending) synth.cancel();
  if (synth.paused) synth.resume();
  preferPlaybackAudio();
  say(pickVoice(), true);
}
function grade(q){
  if (!cur || !flipped) return;
  const log = dayLog();
  let s = state(cur.id);
  const isNew = !s;
  s = s || {ef:2.5, reps:0, interval:0, due:0, lapses:0};
  const iv = intervalFor(s, q);
  if (q < 3){
    s.reps = 0; s.interval = 0; s.lapses++;
    s.ef = Math.max(1.3, s.ef - 0.2);
    s.due = Date.now() + 10*60000;
  } else {
    s.reps++; s.interval = iv;
    s.ef = Math.max(1.3, s.ef + (0.1 - (5-q)*(0.08 + (5-q)*0.02)));
    s.due = Date.now() + iv*DAY;
  }
  store.cards[cur.id] = s;
  log.done++; if (isNew) log.newSeen++;
  save();
  render();
}
$('card').onclick = () => { if (!flipped) flip(); };
document.querySelectorAll('#grades button').forEach(b => b.onclick = () => grade(+b.dataset.q));
document.addEventListener('keydown', e => {
  if (e.code === 'Space'){ if (e.target.closest('button,select,summary')) return; e.preventDefault(); if (!flipped) flip(); }
  if (flipped && ['1','2','3','4'].includes(e.key)) grade([0,3,4,5][+e.key-1]);
});
const cats = ['전체', ...new Set(DATA.map(d => d.cat))];
$('cat').innerHTML = cats.map(c => '<option>' + c + '</option>').join('');
['cat','dir','newlimit'].forEach(id => $(id).onchange = render);
startTips();
$('export').onclick = () => {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([JSON.stringify(store)], {type:'application/json'}));
  a.download = 'ptce-srs-progress.json'; a.click();
};
$('import').onclick = () => $('importfile').click();
$('importfile').onchange = e => {
  const f = e.target.files[0]; if (!f) return;
  f.text().then(t => { store = JSON.parse(t); store.cards = store.cards||{}; store.log = store.log||{}; save(); render(); });
};
$('reset').onclick = () => { if (confirm('진행 상황을 전부 지울까?')){ store = {cards:{}, log:{}}; save(); render(); } };
render();
</script>
</body>
</html>
"""

html = template.replace("__DATA__", json.dumps(data, ensure_ascii=False))
html = html.replace("__TIPS__", json.dumps(tips, ensure_ascii=False))
with open(os.path.join(here, "index.html"), "w", encoding="utf-8") as f:
    f.write(html)
print("cards:", len(data), "bytes:", len(html.encode()))
