'use strict';
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {test} = require('node:test');
const vm = require('node:vm');

const coach = readFileSync(require.resolve('../static/js/coach.js'), 'utf8');

// Load the real trail renderer without starting the app or making requests.
function renderCard(evaluation, stage = 'learn') {
  const document = {
    addEventListener() {},
    createElement(tagName) {
      return {
        tagName, children: [],
        append(...nodes) { this.children.push(...nodes); },
      };
    },
  };
  const page = {document};
  vm.runInNewContext(coach, page);
  const item = {stage: 'explain', answer: 'Indexes support lookups.', evaluation};
  return page.trailCard(item, stage).children;
}

const offline = {
  engine: 'offline_lexical_demo', overall_score: 2.5,
  suggestions: ['Review these concepts in your explanation: storage, writes'],
  evidence_quotes: [],
};
const live = {
  engine: 'live_llm', overall_score: 7.5,
  suggestions: ['Consider write costs.'], evidence_quotes: ['support lookups'],
};

for (const stage of ['explain', 'defend']) {
  test(`${stage} shows only the original answer even if evaluations arrive early`, () => {
    for (const evaluation of [offline, live]) {
      const nodes = renderCard({...evaluation, flag_reason: 'Review needed'}, stage);
      assert.deepEqual(nodes.map(node => node.textContent), ['Explain', 'Indexes support lookups.']);
    }
  });
}

for (const stage of ['learn', 'transfer', 'complete']) {
  test(`${stage} labels offline hints even without a warning and hides scores`, () => {
    const nodes = renderCard(offline, stage);
    const text = nodes.map(node => node.textContent).join('\n');
    assert.match(text, /Offline keyword hints/);
    assert.match(text, /storage, writes/);
    assert.doesNotMatch(text, /2\.5|\/10/);
  });
}

test('offline hints preserve a supplied warning without revealing a score', () => {
  const nodes = renderCard({...offline, flag_reason: 'Offline keyword demonstration'});
  const text = nodes.map(node => node.textContent).join('\n');
  assert.match(text, /Offline keyword demonstration/);
  assert.match(text, /storage, writes/);
  assert.doesNotMatch(text, /2\.5|\/10/);
});

test('live feedback retains the score, suggestions and quoted evidence', () => {
  const nodes = renderCard(live);
  assert.equal(nodes.find(node => node.className === 'score').textContent, 'AI feedback score: 7.5/10');
  assert.ok(nodes.some(node => node.textContent === 'Consider write costs.'));
  assert.ok(nodes.some(node => node.tagName === 'blockquote' && node.textContent === 'support lookups'));
  assert.ok(!nodes.some(node => /Offline keyword hints/.test(node.textContent)));
});
