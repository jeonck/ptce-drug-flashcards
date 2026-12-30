#!/usr/bin/env python3
"""Build index.html with embedded drug data from ../medical-prep/drug-flashcards.csv"""
import csv, json, os

here = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(here, "..", "medical-prep", "drug-flashcards.csv")
rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))
data = [{"id": i, "g": r["generic"], "b": r["brand"], "c": r["class_ko"],
         "u": r["use_ko"], "cat": r["category"]} for i, r in enumerate(rows)]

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
.back{font-size:23px;line-height:1.75}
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
.patterns{display:grid;grid-template-columns:1fr 1fr;gap:6px 14px;margin:10px 0;font-size:13.5px}
.patterns div{display:flex;justify-content:space-between;gap:8px;border-bottom:1px dashed var(--line);padding:3px 0}
.patterns b{color:var(--accent);white-space:nowrap}
.patterns span{color:var(--muted);text-align:right}
@media(max-width:480px){.patterns{grid-template-columns:1fr}}
.tip{background:var(--bg);border-radius:10px;padding:10px 12px;margin:8px 0}
.hintbtn{margin-top:10px}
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
<div class="bar"><i id="barfill"></i></div>
<p class="sub" id="queueinfo" style="text-align:center"></p>

<div class="panel">
<h2>암기 노하우 — 이름 끝만 봐도 계열이 보인다</h2>
<p>약 성분명은 아무렇게나 지은 게 아니야. <b>접미사(끝부분)가 약의 계열</b>을 알려줘. 패턴 20개만 외우면 처음 보는 약도 계열과 용도를 추측할 수 있어. 카드 앞면에서 막히면 <b>힌트 버튼</b>을 눌러봐.</p>
<div class="patterns">
<div><b>-olol</b><span>베타차단제 · 혈압/심장</span></div>
<div><b>-pril</b><span>ACE 억제제 · 혈압</span></div>
<div><b>-sartan</b><span>ARB · 혈압</span></div>
<div><b>-dipine</b><span>칼슘채널차단제 · 혈압</span></div>
<div><b>-zosin</b><span>알파차단제 · 혈압/전립선</span></div>
<div><b>-statin</b><span>콜레스테롤</span></div>
<div><b>-xaban</b><span>항응고제 · 혈전</span></div>
<div><b>-prazole</b><span>PPI · 위산 억제</span></div>
<div><b>-tidine</b><span>H2 차단제 · 위산</span></div>
<div><b>-setron</b><span>구토 억제</span></div>
<div><b>-cillin</b><span>페니실린 항생제</span></div>
<div><b>cef-</b><span>세팔로스포린 항생제</span></div>
<div><b>-mycin</b><span>마크로라이드 항생제</span></div>
<div><b>-cycline</b><span>테트라사이클린 항생제</span></div>
<div><b>-floxacin</b><span>퀴놀론 항생제</span></div>
<div><b>-azole</b><span>항진균제</span></div>
<div><b>-vir</b><span>항바이러스제</span></div>
<div><b>-gliptin</b><span>DPP-4 · 당뇨</span></div>
<div><b>-gliflozin</b><span>SGLT2 · 당뇨</span></div>
<div><b>-glitazone</b><span>당뇨</span></div>
<div><b>-glutide</b><span>GLP-1 · 당뇨</span></div>
<div><b>-pam / -lam</b><span>벤조디아제핀 · 불안</span></div>
<div><b>-triptan</b><span>편두통</span></div>
<div><b>-lukast</b><span>천식·알레르기</span></div>
<div><b>-dronate</b><span>골다공증</span></div>
<div><b>-afil</b><span>발기부전</span></div>
</div>
<div class="tip"><b>노하우 1 — 패턴 먼저, 이름은 나중.</b> 카드를 보면 전체 이름을 외우려 하지 말고 끝부분부터 읽어. "metopr<b>olol</b> → 베타차단제 → 혈압약"처럼 계열을 먼저 떠올리면 상품명도 따라와.</div>
<div class="tip"><b>노하우 2 — 소리 내어 말하기.</b> 눈으로만 보면 안 남아. 발음 듣기를 누르고 따라 말한 뒤, 상품명·계열·용도를 입으로 말하고 뒤집어. 현장에서 약 이름을 듣고 알아듣는 훈련도 같이 돼.</div>
<div class="tip"><b>노하우 3 — 헷갈리는 쌍은 붙여서.</b> hydr<b>alazine</b> vs hydr<b>oxyzine</b>처럼 비슷하게 생긴 이름(LASA)은 시험 단골이야. 틀린 카드는 "몰라"로 눌러서 10분 뒤 다시 만나게 해.</div>
<div class="tip"><b>노하우 4 — 채점은 솔직하게.</b> 힌트를 봤거나 머뭇거렸으면 "어려워", 몰랐으면 "몰라". 과장하면 복습 간격이 길어져서 진짜로 잊어버려.</div>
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
  const pool = DATA.filter(d => cat === '전체' || d.cat === cat);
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

function render(){
  buildQueue();
  cur = queue[0] || null;
  flipped = false;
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
  card.innerHTML = '<div class="cat">' + cur.cat + (state(cur.id) ? ' · 복습' : ' · 새 카드') + '</div>' +
    '<div class="front">' + front + '</div>' +
    '<button class="speak" id="speak">🔊 발음 듣기</button>' +
    '<div class="speakmsg" id="speakmsg" role="status"></div>' +
    '<button class="hintbtn" id="hintbtn">💡 힌트 — 접미사 패턴</button>' +
    '<div class="hint" id="hinttext">상품명·계열·용도를 소리 내어 말한 뒤 눌러서 확인</div>';
  $('speak').onclick = e => { e.stopPropagation(); speak(cur.g); };
  $('hintbtn').onclick = e => {
    e.stopPropagation();
    const m = cur.c.match(/\(([^)]+)\)/);
    $('hinttext').innerHTML = m
      ? '끝부분 <b>' + m[1] + '</b> 패턴이야. 이 패턴이 어떤 계열인지 떠올려봐.'
      : '이 약은 접미사 패턴이 없어. 카테고리(' + cur.cat + ')에서 용도를 추측해봐.';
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
  $('card').innerHTML = '<div class="cat">' + cur.cat + '</div>' +
    '<div class="back"><b>' + answer + '</b><br><span class="cls">' + cur.c + '</span><br>' + cur.u + '</div>' +
    '<button class="speak" id="speak">🔊 발음 듣기</button>' +
    '<div class="speakmsg" id="speakmsg" role="status"></div>' +
    '<div class="hint">' + front + ' — 얼마나 잘 알았어?</div>';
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
  if (e.code === 'Space'){ e.preventDefault(); if (!flipped) flip(); }
  if (flipped && ['1','2','3','4'].includes(e.key)) grade([0,3,4,5][+e.key-1]);
});
const cats = ['전체', ...new Set(DATA.map(d => d.cat))];
$('cat').innerHTML = cats.map(c => '<option>' + c + '</option>').join('');
['cat','dir','newlimit'].forEach(id => $(id).onchange = render);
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
with open(os.path.join(here, "index.html"), "w", encoding="utf-8") as f:
    f.write(html)
print("cards:", len(data), "bytes:", len(html.encode()))
