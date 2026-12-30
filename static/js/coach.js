'use strict';

const $ = id => document.getElementById(id);
const names = {explain: 'Explain', defend: 'Defend', learn: 'Learn', transfer: 'Transfer', complete: 'Complete'};
const stages = ['explain', 'defend', 'learn', 'transfer'];
const narrowScreen = '(max-width: 880px)';
const subjects = {
  indexes: ['Databases', 'database', 'blue', 'How indexes speed up queries and when they slow down writes.'],
  transactions: ['Databases', 'exchange', 'violet', 'How databases keep related changes consistent when something fails.'],
  normalization: ['Databases', 'schema', 'teal', 'Organize related data to avoid duplicate records and conflicting updates.'],
  http: ['Web & security', 'globe', 'orange', 'Compare GET and POST requests and explain what HTTPS protects.'],
  passwords: ['Web & security', 'lock', 'pink', 'Explain how applications can store and verify passwords safely.'],
  cache: ['Web & security', 'bolt', 'gold', 'Balance faster responses against the risk of serving stale data.'],
  complexity: ['Algorithms', 'chart', 'teal', 'Reason about how the work an algorithm does grows with its input.'],
  queues: ['Algorithms', 'layers', 'blue', 'Choose a removal order for a sequence of jobs or actions.'],
  async: ['Algorithms', 'split', 'violet', 'Distinguish overlapping tasks from work that runs at the same time.'],
  testing: ['Software engineering', 'flask', 'gold', 'Choose meaningful test cases and define expected behavior at the boundaries.'],
  git: ['Software engineering', 'branch', 'orange', 'Explain local commits, remote changes and collaboration on a shared repository.'],
  authorization: ['Web & security', 'shield', 'pink', 'Distinguish verifying identity from deciding who can access a resource.'],
};
const paths = {
  book: 'M12 6Q7 3 2 5v15q5-2 10 1 5-3 10-1V5q-5-2-10 1v15',
  history: 'M3 11a9 9 0 1 1 2.5 7M3 5v6h5m4-4v5l3 2',
  flask: 'M9 3h6m-5 0v7L4 19q-1 2 2 2h12q3 0 2-2l-6-9V3M8 14h8',
  moon: 'M20.8 14a9 9 0 1 1-11-11 8 8 0 0 0 11 11Z',
  sun: 'M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0ZM12 1v2m0 18v2M1 12h2m18 0h2M4 4l1.6 1.6M18.4 18.4 20 20M4 20l1.6-1.6M18.4 5.6 20 4',
  compass: 'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM16.5 7.5l-3 6-6 3 3-6Z',
  right: 'M4 12h16m-7-7 7 7-7 7', left: 'M20 12H4m7-7-7 7 7 7',
  play: 'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM10 8.5l5 3.5-5 3.5Z',
  search: 'M17.5 10.5a7 7 0 1 1-14 0 7 7 0 1 1 14 0ZM16 16l5 5',
  bookmark: 'M5 5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16l-7-4.5L5 21Z',
  grid: 'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
  database: 'M20 5.5a8 3 0 1 1-16 0 8 3 0 1 1 16 0ZM4 5.5v13a8 3 0 0 0 16 0v-13M4 12a8 3 0 0 0 16 0',
  exchange: 'M3 7h17l-4-4M21 17H4l4 4M20 7l-4 4M4 17l4-4',
  schema: 'M9 3h6v5H9zM3 16h6v5H3zM15 16h6v5h-6zM12 8v4m-6 4v-4h12v4',
  globe: 'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM2 12h20M12 2c6 5 6 15 0 20-6-5-6-15 0-20Z',
  lock: 'M6 10h12q2 0 2 2v7q0 2-2 2H6q-2 0-2-2v-7q0-2 2-2ZM7 10V7a5 5 0 0 1 10 0v3m-5 4v3',
  bolt: 'M14 2 4 14h7l-1 8 10-12h-7Z', chart: 'M3 3v18h18M7 15l5-5 3 3 6-8',
  layers: 'M2 7l10-5 10 5-10 5ZM2 12l10 5 10-5M2 17l10 5 10-5',
  split: 'M3 12h3q4 0 6-4t6-3h3m-3-3 3 3-3 3M6 12q4 0 6 4t6 3h3m-3-3 3 3-3 3',
  branch: 'M6 3v12m3 3a3 3 0 1 1-6 0 3 3 0 1 1 6 0ZM21 6a3 3 0 1 1-6 0 3 3 0 1 1 6 0ZM18 9q0 9-9 9',
  shield: 'M12 2 4 5v7q0 6 8 10 8-4 8-10V5ZM8 12l3 3 5-6',
  close: 'M6 6l12 12M6 18 18 6', check: 'M4 12l5 5L20 6',
  repeat: 'M3 11a9 9 0 1 1 1 5M3 4v7h6',
  download: 'M12 3v12M7 10l5 5 5-5M4 15v4q0 2 2 2h12q2 0 2-2v-4',
  bulb: 'M9 18c0-5-4-4-4-9a7 7 0 0 1 14 0c0 5-4 4-4 9Zm1 3h4',
};

function node(tag, text, cls) {
  const n = document.createElement(tag);
  if (text) n.textContent = text;
  if (cls) n.className = cls;
  return n;
}

function icon(name) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('aria-hidden', 'true');
  const path = document.createElementNS(svg.namespaceURI, 'path');
  path.setAttribute('d', paths[name]);
  svg.append(path);
  return svg;
}

function topicIcon(id) {
  const [, symbol, color] = subjects[id] || ['', 'book', 'blue'];
  const tile = node('span', '', 'tile ' + color);
  tile.append(icon(symbol));
  return tile;
}

// Keep only preferences on disk. Session links stay in this tab, answers on the server.
function readList(key, persistent = false) {
  try {
    const data = JSON.parse((persistent ? localStorage : sessionStorage).getItem(key));
    return Array.isArray(data) ? data : [];
  } catch { return []; }
}
function save(key, value, persistent = false) {
  try { (persistent ? localStorage : sessionStorage).setItem(key, JSON.stringify(value)); }
  catch { /* Practice still works when browser storage is disabled. */ }
}

let concepts = [];
let session;
let filter = 'All topics';
let routeVersion = 0;
let pending = false;
let saved = new Set(readList('edi-saved', true));
let visits = readList('edi-visits').filter(v => v && typeof v.id === 'string' && /^[\w-]+$/.test(v.id)
  && (stages.includes(v.stage) || v.stage === 'complete'));
const drafts = new Map();
const getTitle = id => concepts.find(c => c.id === id)?.title || 'Practice';
const unfinished = v => v && v.stage !== 'complete';
const recent = id => visits.find(v => v.concept_id === id && unfinished(v)) || visits.find(v => v.concept_id === id);
const feedbackAvailable = stage => ['learn', 'transfer', 'complete'].includes(stage);

async function api(path, data) {
  const res = await fetch(path, data ? {
    method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data)
  } : {});
  const body = await res.json();
  if (!res.ok) {
    const error = new Error(body.error || 'The request failed.');
    error.status = res.status;
    throw error;
  }
  return body;
}

function fail(error, retry) {
  $('error-text').textContent = error.status ? error.message : 'Could not reach the practice server. Check your connection and try again.';
  $('recover').hidden = !retry;
  $('recover').onclick = retry;
  $('error').hidden = false;
  $('error').scrollIntoView({block: 'nearest'});
}

function show(id) {
  for (const section of ['catalog', 'workspace', 'research-panel', 'past']) $(section).hidden = section !== id;
  const active = {past: 'sessions', 'research-panel': 'research'}[id] || 'home';
  for (const link of document.querySelectorAll('nav a')) {
    if (link.id === active) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  }
  $('error').hidden = true;
  window.scrollTo(0, 0);
  $('main').focus({preventScroll: true});
}

function buildFilters() {
  const categories = new Set(concepts.map(c => subjects[c.id]?.[0]).filter(Boolean));
  $('filters').replaceChildren();
  for (const name of ['All topics', ...categories, 'Saved']) {
    const button = node('button', '', 'chip');
    if (name === 'All topics' || name === 'Saved') button.append(icon(name === 'Saved' ? 'bookmark' : 'grid'));
    button.append(name);
    button.dataset.filter = name;
    button.onclick = () => { filter = name; renderCatalog(); };
    $('filters').append(button);
  }
}

function card(c) {
  const [, , , summary] = subjects[c.id] || [];
  const result = node('article', '', 'concept');
  const action = node('button', '', 'open-card');
  const last = recent(c.id);
  const label = unfinished(last) ? 'Resume ' : 'Practice ';
  action.setAttribute('aria-label', label + c.title);
  action.append(topicIcon(c.id), node('strong', c.title), node('span', summary, 'description'));
  if (last) {
    const status = node('span', '', 'progress');
    status.append(icon(unfinished(last) ? 'history' : 'check'), unfinished(last) ? 'Resume · ' + names[last.stage] : 'Completed');
    action.append(status);
  }
  action.onclick = () => openConcept(c.id);
  const bookmark = node('button', '', 'icon-button bookmark');
  function mark() {
    bookmark.setAttribute('aria-pressed', String(saved.has(c.id)));
    bookmark.title = saved.has(c.id) ? 'Remove from saved' : 'Save for later';
    bookmark.setAttribute('aria-label', 'Save ' + c.title);
  }
  mark();
  bookmark.append(icon('bookmark'));
  bookmark.onclick = () => {
    if (saved.has(c.id)) saved.delete(c.id);
    else saved.add(c.id);
    save('edi-saved', [...saved], true);
    mark();
    if (filter === 'Saved') {
      renderCatalog();
      $('filters').lastElementChild.focus();
    }
  };
  result.append(action, bookmark);
  return result;
}

function renderCatalog() {
  const term = $('search').value.trim().toLowerCase();
  const list = concepts.filter(c => {
    const [subject, , , summary] = subjects[c.id] || [];
    const allowed = filter === 'All topics' || (filter === 'Saved' ? saved.has(c.id) : subject === filter);
    return allowed && [c.title, subject, summary].join(' ').toLowerCase().includes(term);
  });
  for (const b of $('filters').children) b.setAttribute('aria-pressed', String(b.dataset.filter === filter));
  $('count').textContent = list.length;
  $('matches').textContent = list.length === 1 ? '1 concept' : list.length + ' concepts';
  $('concepts').replaceChildren(...list.map(card));
  $('no-matches').hidden = list.length > 0;
  const empty = filter === 'Saved' && !saved.size;
  $('empty-heading').textContent = empty ? 'No saved concepts yet' : 'No matching concepts';
  $('empty-tip').textContent = empty ? 'Use the bookmark on a concept to save it here.' : 'Try another search or clear the filters.';
  const resume = visits.find(v => unfinished(v) && list.some(c => c.id === v.concept_id));
  const next = resume?.concept_id || list.find(c => !recent(c.id))?.id || list[0]?.id;
  $('quick-label').textContent = resume ? 'Resume practice' : 'Start practice';
  $('quick').title = next ? getTitle(next) : 'Choose a matching concept first';
  $('quick').disabled = !next;
  $('quick').onclick = () => openConcept(next);
}

function renderSessions() {
  $('no-sessions').hidden = Boolean(visits.length);
  $('session-list').replaceChildren();
  for (const v of visits) {
    const link = node('a', '', 'session-link panel');
    link.href = '#session/' + v.id;
    const detail = node('span');
    detail.append(node('strong', getTitle(v.concept_id)), node('small', unfinished(v) ?
      'Step ' + (stages.indexOf(v.stage) + 1) + ' of 4 · ' + names[v.stage] : 'Completed · 4 of 4 steps'));
    link.append(topicIcon(v.concept_id), detail, node('span', unfinished(v) ? 'Resume' : 'Review'), icon('right'));
    $('session-list').append(link);
  }
}

function remember(s) {
  const {id, concept_id, stage} = s;
  visits = [{id, concept_id, stage}, ...visits.filter(v => v.id !== id)].slice(0, 50);
  save('edi-visits', visits);
}

// A save can finish after the student has navigated away.
function rememberInBackground(state) {
  remember(state);
  if (!$('past').hidden) renderSessions();
  if (!$('catalog').hidden) renderCatalog();
}

async function openConcept(id, fresh = false) {
  if (pending) return;
  const last = recent(id);
  if (!fresh && unfinished(last)) {
    location.hash = 'session/' + last.id;
    return;
  }
  const version = routeVersion;
  pending = true;
  try {
    const state = await api('/api/learning/start', {concept_id: id});
    if (version === routeVersion) {
      remember(state);
      location.hash = 'session/' + state.id;
    } else rememberInBackground(state);
  } catch (e) {
    if (version === routeVersion) fail(e, () => openConcept(id, fresh));
  } finally { pending = false; }
}

// Show feedback only after defense, including when reviewing an older session.
function trailCard(item, stage) {
  const article = node('article', '', 'trail');
  article.append(node('h4', names[item.stage]), node('blockquote', item.answer));
  const e = item.evaluation;
  if (e && feedbackAvailable(stage)) {
    if (e.engine === 'offline_lexical_demo') article.append(node('p', 'Offline keyword hints', 'hint-label'));
    if (e.engine === 'live_llm') article.append(node('p', 'AI feedback score: ' + e.overall_score + '/10', 'score'));
    for (const tip of e.suggestions || []) article.append(node('p', tip, 'feedback'));
    if (e.flag_reason) article.append(node('p', e.flag_reason, 'warning'));
    for (const quote of e.evidence_quotes || []) article.append(node('blockquote', quote, 'quote'));
  }
  return article;
}

const prompts = {
  explain: ['Your explanation', 'Describe how it works and give an example…', 'Continue to Defend', 'Start with an example', 'Think of a real situation where you’d use this concept. Walk through what happens and why.'],
  defend: ['Your reasoning', 'Explain the trade-off or exception…', 'Continue to Learn', 'Defend your reasoning', 'Refer back to your explanation. You’ll see feedback after you submit this step.'],
  learn: ['Your reflection', 'Try the activity and explain what changed in your thinking…', 'Continue to Transfer'],
  transfer: ['Your solution', 'Apply the idea to this scenario and justify your decision…', 'Finish practice'],
};

function renderLesson(s) {
  const lesson = $('lesson');
  lesson.replaceChildren();
  lesson.hidden = !s.lesson;
  if (!s.lesson) return;
  const block = s.stage === 'learn' ? lesson : node('details');
  if (block !== lesson) {
    block.append(node('summary', 'Review the lesson'));
    lesson.append(block);
  }
  block.append(node('p', s.lesson));
  for (const url of s.sources) {
    const a = node('a', 'Reference material ↗');
    a.href = url;
    a.target = '_blank';
    a.rel = 'noopener noreferrer';
    block.append(a);
  }
  const activity = node('div', '', 'activity');
  activity.append(node('strong', 'Activity'), node('p', s.activity));
  block.append(activity);
}

function updateWords() {
  const words = $('answer').value.trim().match(/\S+/g)?.length || 0;
  $('word-count').textContent = words === 1 ? '1 word' : words + ' words';
  $('answer').setCustomValidity(!words && $('answer').value ? 'Write an answer before continuing.' : '');
}

// On small screens put the same trail before the answer field so students
// can review their explanation or hints without scrolling past the form.
function placeTrail() {
  if (!session) return;
  const available = session.history.length > 0;
  const inline = available && session.stage !== 'complete' && window.matchMedia(narrowScreen).matches;
  $('inline-trail').hidden = !inline;
  $('trail-panel').hidden = !available || inline;
  $(inline ? 'inline-trail' : 'trail-panel').append($('history'));
}

function render(s) {
  session = s;
  remember(s);
  show('workspace');
  const done = s.stage === 'complete';
  const index = done ? stages.length : stages.indexOf(s.stage);
  $('workspace').classList.toggle('finished', done);
  $('concept-title').textContent = s.title;
  $('topic-icon').replaceChildren(topicIcon(s.concept_id));
  $('export').href = '/api/learning/' + s.id + '/export';
  $('steps').replaceChildren();
  stages.forEach((stage, i) => {
    const step = node('li', '', i < index ? 'done' : i === index ? 'current' : '');
    const number = node('span');
    number.append(i < index ? icon('check') : String(i + 1));
    if (i === index) step.setAttribute('aria-current', 'step');
    if (i < index) step.append(node('span', 'Completed ', 'sr-only'));
    step.append(number, names[stage]);
    $('steps').append(step);
  });
  $('stage-label').textContent = done ? 'Practice complete' : 'Step ' + (index + 1) + ' of 4 · ' + names[s.stage];
  $('question').textContent = done ? 'You finished all four steps.' :
    s.stage === 'learn' ? 'What would you add to your answer?' : s.question;
  renderLesson(feedbackAvailable(s.stage) ? s : {});
  $('answer-form').hidden = done;
  $('complete-note').hidden = !done;
  $('tip').hidden = index > 1;
  $('review-label').textContent = feedbackAvailable(s.stage) ? 'Your answers and feedback' : 'Review your explanation';
  $('inline-trail').open = s.stage === 'learn';
  placeTrail();
  if (!done) {
    const [label, placeholder, action, hintTitle, hint] = prompts[s.stage];
    $('answer').value = drafts.get(s.id + s.stage) || '';
    $('answer').placeholder = placeholder;
    $('answer-label').textContent = label;
    $('submit-label').textContent = action;
    $('hint-title').textContent = hintTitle || '';
    $('hint').textContent = hint || '';
    updateWords();
  }
  $('history').replaceChildren(...s.history.map(item => trailCard(item, s.stage)));
  $('question').focus({preventScroll: true});
}

async function advance(event) {
  event.preventDefault();
  if (pending) return;
  const {id, stage} = session;
  const version = routeVersion;
  pending = true;
  $('submit').disabled = true;
  $('answer').readOnly = true;
  $('error').hidden = true;
  $('submit-label').textContent = 'Saving…';
  try {
    const next = await api('/api/learning/' + id + '/advance', {stage, answer: $('answer').value});
    drafts.delete(id + stage);
    if (version === routeVersion) render(next);
    else if (location.hash === '#session/' + id) await route();
    else rememberInBackground(next);
  } catch (e) {
    if (version === routeVersion) {
      $('submit-label').textContent = prompts[stage][2];
      fail(e, e.status === 409 ? route : () => $('answer-form').requestSubmit());
    }
  } finally {
    pending = false;
    $('submit').disabled = false;
    $('answer').readOnly = false;
  }
}

async function route() {
  const version = ++routeVersion;
  const dest = location.hash.slice(1);
  if (dest === 'research') {
    show('research-panel');
    $('research-status').textContent = 'Checking study status…';
    try {
      const result = await api('/api/research/benchmark');
      if (version !== routeVersion) return;
      $('research-status').textContent = result.status === 'not_measured' ?
        'Study planned. Human grades and model results have yet to be collected.' : result.summary_conclusion;
    } catch (e) {
      if (version !== routeVersion) return;
      $('research-status').textContent = 'Study status unavailable.';
      fail(e, route);
    }
  } else if (dest === 'sessions') {
    renderSessions();
    show('past');
  } else if (/^session\/[\w-]+$/.test(dest)) {
    const id = dest.slice(8);
    try {
      const s = await api('/api/learning/' + id);
      if (version === routeVersion) render(s);
    } catch (e) {
      if (version !== routeVersion) return;
      if (e.status === 404) {
        visits = visits.filter(v => v.id !== id);
        save('edi-visits', visits);
        history.replaceState(null, '', '#practice');
      }
      renderCatalog();
      show('catalog');
      fail(e, e.status === 404 ? null : route);
    }
  } else {
    renderCatalog();
    show('catalog');
  }
}

function setTheme() {
  const dark = document.documentElement.classList.contains('dark');
  const button = $('theme');
  button.replaceChildren(icon(dark ? 'sun' : 'moon'));
  button.title = dark ? 'Switch to light theme' : 'Switch to dark theme';
  button.setAttribute('aria-label', button.title);
}

async function loadMode() {
  try {
    const {mode} = await api('/api/practice-mode');
    const offline = mode === 'offline';
    const info = offline ? 'Offline feedback checks for keywords. It can miss good paraphrases or overlook incorrect reasoning.' :
      'Live AI feedback can make mistakes. Your answers are sent to the configured model. Leave out personal details.';
    $('mode').hidden = false;
    $('mode').textContent = offline ? 'Offline demo' : 'Live AI';
    $('mode').title = info;
    $('guide-mode').textContent = info;
  } catch {
    $('guide-mode').textContent = 'Feedback mode is unavailable. Leave out personal details.';
  }
}

async function load() {
  try {
    concepts = await api('/api/concepts');
    visits = visits.filter(v => concepts.some(c => c.id === v.concept_id));
    buildFilters();
    // Migrate a tab that was already open on the previous version.
    try {
      const old = sessionStorage.getItem('edi-session');
      if (!location.hash && old && /^[\w-]+$/.test(old)) history.replaceState(null, '', '#session/' + old);
      sessionStorage.removeItem('edi-session');
    } catch { /* Storage can be unavailable in private browsing. */ }
    await route();
  } catch (e) { fail(e, load); }
}

function init() {
  document.querySelectorAll('[data-icon]').forEach(el => el.replaceWith(icon(el.dataset.icon)));
  document.querySelector('.skip').onclick = event => {
    event.preventDefault();
    $('main').focus();
  };
  window.matchMedia(narrowScreen).addEventListener('change', placeTrail);
  window.addEventListener('storage', event => {
    if (event.key !== 'edi-saved' && event.key !== null) return;
    saved = new Set(readList('edi-saved', true));
    if (!$('catalog').hidden) renderCatalog();
  });
  setTheme();
  $('theme').onclick = () => {
    const dark = document.documentElement.classList.toggle('dark');
    save('edi-light', !dark, true);
    setTheme();
  };
  $('answer-form').addEventListener('submit', advance);
  $('answer').oninput = () => {
    drafts.set(session.id + session.stage, $('answer').value);
    updateWords();
  };
  $('again').onclick = () => openConcept(session.concept_id, true);
  $('how').onclick = () => $('guide').showModal();
  $('close').onclick = () => $('guide').close();
  $('explore').onclick = () => {
    $('guide').close();
    $('search').focus();
    $('library').scrollIntoView({block: 'start'});
  };
  $('search').oninput = renderCatalog;
  $('reset').onclick = () => {
    filter = 'All topics';
    $('search').value = '';
    renderCatalog();
    $('search').focus();
  };
  window.addEventListener('keydown', event => {
    if (event.key === '/' && !event.ctrlKey && !event.metaKey && !event.altKey &&
        !$('catalog').hidden && !$('guide').open && document.activeElement !== $('search')) {
      event.preventDefault();
      $('search').focus();
    }
  });
  window.addEventListener('hashchange', route);
  loadMode();
  load();
}

document.addEventListener('DOMContentLoaded', init);
