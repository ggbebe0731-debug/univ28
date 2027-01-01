import { reviewFor } from './review.mjs';
import { buildFilters } from './score-filters.mjs';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';

process.chdir(fileURLToPath(new URL('../data/', import.meta.url)));
const read = path => JSON.parse(fs.readFileSync(path, 'utf8'));
const regions = read('regions.json');
const outputs = {};
const ordered = (rows, field) => rows.filter(row => row[field])
  .sort((a,b) => (a[field].order ?? Infinity) - (b[field].order ?? Infinity));

for (const [id, region] of Object.entries(regions)) {
  const rows = fs.readdirSync(id).filter(f => f.endsWith('.json')).sort()
    .map(f => read(id + '/' + f));
  const details = Object.create(null);
  const aliases = new Map();
  for (const {key, detail, card, marker, localMarker, aliases: formerNames = []} of rows) {
    if (!key || aliases.has(key) || (!detail && !localMarker)) throw Error(id + ': ' + key);
    for (const name of new Set([key, card?.name, marker?.name, ...formerNames].filter(Boolean))) {
      if (aliases.has(name)) throw Error('중복 이름 ' + name);
      aliases.set(name, key);
    }
    if (!detail) continue;
    if (!detail.fullName || !detail.location || !Array.isArray(detail.badges)) throw Error(key);
    details[key] = detail;
    detail.review = reviewFor(key, detail);
    if (detail.review.warning) console.warn(key, detail.review.warning);
  }
  const updated = row => row.detail?.badges.includes('new2028') ?? false;
  region.universities = ordered(rows, 'card').map(({key, card, detail}) => {
    const {order, ...info} = card;
    if (!detail || !info.name || !Array.isArray(info.tags)) throw Error(key);
    return {...info, key, review: detail.review, location: detail.location, new2028: updated({detail})};
  });
  for (const row of rows) {
    if (updated(row) && !row.card) throw Error(row.key + ' 업데이트 카드 누락');
  }
  region.markers = ordered(rows, 'marker').map(row => {
    const {order, ...marker} = row.marker;
    return {...marker, key: row.key, new2028: updated(row)};
  });
  const local = ordered(rows, 'localMarker').map(({key,localMarker:m}) =>
    [key, m.x, m.y, m.side, m.color]);
  outputs[id] = { UNI_DETAILS: details, UNI_KEYS: Object.fromEntries(aliases) };
  if (local.length) outputs[id][id.toUpperCase() + '_MARKERS'] = local;
  console.log(id, Object.keys(details).length, '상세');
}
outputs.regions = {REGIONS: regions, MIN_SCORE_MAP: buildFilters(regions, outputs)};
const additions = read('compare-additions.json');
outputs.compare = { COLLEGES: Object.entries(regions).flatMap(([region, data]) => {
  const keys = new Set(data.universities.filter(u => u.new2028).map(u => u.key));
  for (const key of additions[region] ?? []) keys.add(key);
  return [...keys].map(key => {
    const detail = outputs[region].UNI_DETAILS[key];
    if (!detail?.badges.includes('new2028') && !detail?.adiga?.susi) {
      throw Error(key + ' 비교용 2028 자료 누락');
    }
    const {fullName, location, review, total, susi, minScore, jeongsi, jeongsiNote} = detail;
    const school = {id: region + '/' + key, key, region: data.name, fullName, location, review, susi, minScore};
    // 수시 일부 대학은 다른 학년도의 교과 환산표를 가져오지 않는다.
    const g = review.current ? detail.gradeConversion : null;
    const summary = detail.gradeComparison?.year === 2028 ? detail.gradeComparison : null;
    if (g || summary) {
      const {target, subjects, method, period, note, tables} = g || {};
      const text = !subjects?.length ? tables?.[0]?.subtitle : undefined;
      const e = review.current ? detail.comprehensiveEval : null;
      const evaluation = [e?.method, e?.criteria?.find(c => c.평가항목 === '학업성취도')?.내용,
        e?.items?.[0]?.평가내용].filter(Boolean).join(' · ');
      school.grades = {evaluation, target, subjects, method, period, note, text, ...summary};
    }
    // 지도에는 통합 표기되어 있지만 비교용 수시 자료는 춘천 캠퍼스 범위다.
    if (key === '강원대(춘천·삼척)' && !review.current) {
      school.key = '강원대(춘천)';
      school.location = '강원 춘천';
    }
    // 어디가 수시 자료와 다른 연도의 정시·총계를 섞지 않는다.
    return review.current ? {...school, total, jeongsi, jeongsiNote} : {...school, partial: true};
  });
}) };
fs.mkdirSync('generated', {recursive:true});
for (const [id, vars] of Object.entries(outputs)) {
  const path = 'generated/' + id + '.js';
  const code = '// 자동 생성 파일 · node scripts/build-data.mjs\n' +
    Object.entries(vars).map(([name,value]) => 'const ' + name + ' = ' + JSON.stringify(value) + ';\n').join('');
  if (process.argv.includes('--check')) {
    if (fs.readFileSync(path,'utf8') !== code) throw Error('재생성 필요 ' + path);
  } else fs.writeFileSync(path, code);
}
