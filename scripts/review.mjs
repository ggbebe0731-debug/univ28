export function reviewFor(key, detail) {
  const current = detail.badges.includes('new2028');
  const {status = 'pending', source = '', pages = '', checkedAt = '', updatedAt = '',
    updatedBy = '', note = '', type = ''} = detail.review ?? {};
  const fail = message => { throw Error(key + ' · ' + message); };
  if (!['pending','reviewing','verified'].includes(status)) fail('검증 상태 오류');
  for (const date of [checkedAt, updatedAt, updatedBy]) {
    if (!date) continue;
    if (!/^\d{4}-\d\d-\d\d$/.test(date) || !Number.isFinite(Date.parse(date)) ||
        new Date(date).toISOString().slice(0,10) !== date) fail('날짜 오류 ' + date);
  }
  if (updatedAt && updatedBy) fail('수정일과 기한 중 하나만 입력');
  if (source && (!URL.canParse(source) || !['https:', 'http:'].includes(new URL(source).protocol)))
    fail('원문 링크 오류');
  if (status === 'verified' && (!current || !source || !checkedAt || !type.trim() || !updatedAt))
    fail('원문 대조 완료에는 2028 표시, 문서명, 원문 URL, 확인일, 수정일 필요');
  const total = detail.total;
  const early = total?.수시 ?? total?.susi;
  const regular = total?.정시 ?? total?.jeongsi;
  const count = total?.총계 ?? total?.total;
  const warning = total && early + regular + (total.자율모집 ?? 0) !== count
    ? `모집인원 확인 필요 · 수시 ${early}명 + 정시 ${regular}명과 총계 ${count}명이 다릅니다.` : '';
  const stale = status === 'verified' && updatedAt > checkedAt;
  const state = warning || stale ? 'attention' : status;
  return {state, ...(detail.review?.checkMinimum && !current ? {checkMinimum:true} : {}), current, type, source, pages, checkedAt, updatedAt, updatedBy, note,
    warning: warning || (stale ? '원문 확인 이후 수정된 자료입니다.' : '')};
}
