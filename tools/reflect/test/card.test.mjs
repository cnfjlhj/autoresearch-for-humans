import test from 'node:test';
import assert from 'node:assert/strict';
import { card, compare, demoCards, render } from '../card.mjs';

const [single, multiple, free] = demoCards();

test('the offline demo contains all three modes, in order', () => {
  assert.deepEqual([single.mode, multiple.mode, free.mode], ['single', 'multiple', 'free']);
  assert.match(compare(single, [1]), /Matches/);
  assert.match(compare(multiple, [3, 1]), /Matches/);
  assert.match(compare(multiple, [2, 3]), /Not selected.*1.*Outside key.*2/);
  assert.match(compare(free, []), /Self-check/);
});

test('invalid or ambiguous cards fail before presentation', () => {
  for (const key of [[], [0], [3, 3], [4], ['2'], [1.5]]) {
    assert.throws(() => card({ ...multiple, key }));
  }
  assert.throws(() => card({ ...single, key: [1, 2] }));
  assert.throws(() => card({ ...single, options: ['Alpha', ' alpha '] }));
  assert.throws(() => card({ ...free, key: [1] }));
  for (const field of ['reference', 'evidence', 'question']) {
    assert.throws(() => card({ ...free, [field]: '   ' }));
    assert.throws(() => card({ ...free, [field]: 'a\x1bb' }));
  }
});

test('bad answers do not fall through to a reveal', () => {
  for (const answer of [[1, 2], [0], [4], [1, 1], ['1']]) {
    assert.throws(() => compare(single, answer));
  }
  assert.throws(() => compare(free, [1]));
});

test('the prewritten key and reference are snapshots, not a verdict', () => {
  const input = { ...single, key: [2], reference: 'A tentative interpretation' };
  const saved = card(input);
  input.key[0] = 1;
  input.reference = 'Changed';
  assert.deepEqual(saved.key, [2]);
  assert.equal(saved.reference, 'A tentative interpretation');
  assert.match(compare(saved, [1]), /Different from the key/);
  assert.doesNotMatch(compare(saved, [1]), /wrong|incorrect|答错/iu);
});

test('a single exported card round-trips as data, without demo cards or learner history', () => {
  const question = 'Why </script><b>this</b> & ```?';
  const saved = card({ mode: 'free', question, reference: 'Check', evidence: 'Example' });
  const html = render({ ...saved, draft: 'unrelated text' });
  const data = html.match(/<script id="cards" type="application\/json">([\s\S]*?)<\/script>/u)[1];
  assert.deepEqual(JSON.parse(data), [saved]);
  assert(!html.includes('unrelated text'));
  assert(!html.includes(single.question));
  assert.doesNotMatch(data, /[<>&`]/u);
});
