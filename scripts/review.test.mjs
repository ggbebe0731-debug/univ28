import test from 'node:test';
import assert from 'node:assert/strict';
import {reviewFor} from './review.mjs';

const verified = {status:'verified', source:'https://example.org/guide.pdf',
  checkedAt:'2026-05-06', updatedAt:'2026-05-05', type:'시행계획'};
const run = (review, total) => reviewFor('테스트', {badges:['new2028'], review, total});

test('입력과 원문 대조를 구분', () => {
  assert.equal(run().state, 'pending');
  assert.equal(run(verified).state, 'verified');
  for (const field of ['source','checkedAt','updatedAt','type'])
    assert.throws(() => run({...verified, [field]:''}));
  assert.throws(() => run({...verified, checkedAt:'2026-02-30'}));
  assert.throws(() => run({...verified, source:'javascript:void(0)'}));
});
test('수정일과 인원 합계에 따라 다시 검토', () => {
  assert.equal(run({...verified, updatedAt:'2026-05-07'}).state,'attention');
  assert.equal(run(verified, {수시:2, 정시:3, 총계:6}).state,'attention');
  assert.equal(run(verified, {susi:2, jeongsi:3, total:5}).state,'verified');
});
