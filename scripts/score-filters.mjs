// 상세 표의 모집단위와 조건을 유지하고, 같은 캠퍼스는 탭마다 한 번만 표시한다.
const medical = /의예|의학|약학|지역의사|지역의료/;
const score = /\d+합\d+/g;

export function scoreGroups(detail) {
  const groups = new Map();
  function add(tab, label) {
    if (!groups.has(tab)) groups.set(tab, new Set());
    groups.get(tab).add(label);
  }
  for (const {name, track = '', req = '', note = ''} of detail.minScore ?? []) {
    const scope = track.replace(/\([^()]*제외\)/g, '');
    if (medical.test(scope || name)) continue;
    const label = [name, track].filter(Boolean).join(' ');
    const tabs = /^1개 영역 [1-9]등급 이내$/.test(req) ? [req] : (req.match(score) ?? []);
    if (!tabs.length) {
      console.warn(detail.fullName, '최저 조건 분류 확인', label, req);
      continue;
    }
    for (const tab of tabs) {
      const conditions = [req === tab ? '' : req, note].filter(Boolean);
      add(tab, [label, ...conditions].join(' · '));
    }
    // 비고에 별도로 명시된 사범대 및 지역경제배려 기준
    for (const [, target, tab] of note.matchAll(/(사범대|지역경제배려)\s*(\d+합\d+)/g)) {
      add(tab, [target === '사범대' ? name : track, target, note].join(' · '));
    }
  }
  for (const {name, minReq} of detail.susi ?? []) {
    if (minReq === '—' && !medical.test(name)) add('최저없음', name);
  }
  return groups;
}

export function buildFilters(regions, outputs) {
  const filters = new Map();
  for (const [regionKey, region] of Object.entries(regions)) {
    for (const {key, name, location, new2028} of region.universities) {
      if (!new2028) continue;
      for (const [tab, labels] of scoreGroups(outputs[regionKey].UNI_DETAILS[key])) {
        if (!filters.has(tab)) filters.set(tab, []);
        filters.get(tab).push({regionKey, key, name, location, labels: [...labels]});
      }
    }
  }
  return Object.fromEntries([...filters].sort(([a], [b]) =>
    a === '최저없음' ? -1 : b === '최저없음' ? 1 : a.localeCompare(b, 'ko', {numeric:true})));
}
