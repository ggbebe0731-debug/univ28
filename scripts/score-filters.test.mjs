import test from 'node:test';
import assert from 'node:assert/strict';
import { buildFilters, scoreGroups } from './score-filters.mjs';

test('의약학 전용 조건을 제외하고 일반 전형의 추가 조건을 유지', () => {
  const groups = scoreGroups({minScore: [
    {name:'추천', track:'약학부', req:'3합5'},
    {name:'논술', track:'일반(약학 제외)', req:'국어포함 3합7·영어2이내'},
    {name:'교과', track:'인문', req:'2합8', note:'사범대 2합7'},
  ]});
  assert.deepEqual([...groups.keys()], ['3합7','2합8','2합7']);
  assert.match([...groups.get('3합7')][0], /영어2이내/);
  assert.match([...groups.get('2합7')][0], /사범대/);
});

test('빈칸과 조건부 전형은 최저없음에서 제외', () => {
  const groups = scoreGroups({susi: ['—','','약학●','△',undefined].map((minReq,i)=>({name:String(i),minReq}))});
  assert.deepEqual([...groups.get('최저없음')], ['0']);
});

test('업데이트 캠퍼스별로 묶고 숫자 순으로 정렬', () => {
  const regions = {area:{universities:[{key:'A',new2028:true},{key:'B',new2028:false}]}};
  const outputs = {area:{UNI_DETAILS:{A:{minScore:[
    {name:'교과',req:'2합10'}, {name:'추천',req:'2합7'}, {name:'논술',req:'2합7'}
  ]}}}};
  const filters = buildFilters(regions, outputs);
  assert.deepEqual(Object.keys(filters), ['2합7','2합10']);
  assert.deepEqual(filters['2합7'].map(e=>e.labels), [['추천','논술']]);
});
