const $ = selector => document.querySelector(selector);
const storageKey = 'sen-2028-comparison';
let initial = location.hash.slice(1);
if (!initial) {
  try { initial = sessionStorage.getItem(storageKey) || ''; } catch {}
}
const saved = new URLSearchParams(initial);
const selected = new Set(saved.getAll('u').map(id => id.replace('한국산업기술대','한국공학대'))
  .filter(id => COLLEGES.some(d => d.id === id)).slice(0,5));
const safe = value => String(value ?? '').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const people = n => n == null ? '미등록' : Number.isFinite(Number(n)) ? Number(n).toLocaleString('ko-KR') + '명' : safe(n);
const list = (rows, format) => rows?.map(r => '<div>' + format(r) + '</div>').join('') || '등록된 항목 없음';
const subjects = (r, fields) => fields.filter(f => r[f] != null && r[f] !== '')
  .map(f => f + ' ' + safe(r[f])).join(' · ');
const types = [...new Set(COLLEGES.flatMap(d => (d.susi || []).map(r => r.type)))];
function evaluation(d) {
  const groups = new Map();
  for (const r of d.susi || []) {
    if (r.type !== '종합') continue;
    const method = r.method || '방식 미확인';
    if (!groups.has(method)) groups.set(method, []);
    groups.get(method).push(r.name);
  }
  if (!groups.size) return '등록된 학종 전형 없음';
  return '<small>' + safe(d.grades?.evaluation || '서류평가의 세부 반영 과목 미확인') + '</small>' +
    list([...groups], ([method,names]) => '<b>' + safe(names.join(' · ')) + '</b><br>' + safe(method));
}
const sections = {
  '모집인원': [
    ['수시', d => people(d.total?.수시 ?? d.total?.susi)],
    ['정시', d => people(d.total?.정시 ?? d.total?.jeongsi)],
    ['총계', d => '<strong>' + people(d.total?.총계 ?? d.total?.total) + '</strong>' + (d.total?.자율모집 ? '<small>전형기간 자율모집 ' + people(d.total.자율모집) + ' 포함</small>' : '')],
    ['수시 전형별', d => list(d.susi, r => safe(r.name) + ' · ' + people(r.count))]
  ],
  '수시 전형': types.map(type => [type, d => list(d.susi?.filter(r => r.type === type), r =>
    `<b>${safe(r.name)}</b> · ${people(r.count)}<br>${safe(r.method)}<small>수능최저 ${({'—':'없음','△':'일부 적용 · 기준 확인','●':'적용'})[r.minReq] || safe(r.minReq) || '미기록'}</small>`)]),
  '학생부 교과 반영방법': [
    ['교과 반영 범위', d => d.grades?.scope ? '<strong>' + safe(d.grades.scope) + '</strong>' : '2028 반영 과목 수 미확인'],
    ['대상 전형', d => safe(d.grades?.target) || '세부 대상 미확인'],
    ['반영 교과', d => safe(d.grades?.text) || (d.grades?.subjects?.length
      ? list(d.grades.subjects, r => '<b>' + safe(r.전형 || r.교과) + '</b><br>' + safe(r.반영교과 || r.반영방법))
      : '2028 반영 교과 미확인')],
    ['반영 기간', d => safe(d.grades?.period) || '미확인'],
    ['성적 반영', d => [d.grades?.method, d.grades?.note].filter(Boolean).map(safe).join('<br>') || '미확인'],
    ['학종 서류평가', evaluation]
  ],
  '수능최저': [
    ['교과 · 최저 없음', d => list(d.susi?.filter(r => r.type === '교과' && r.minReq === '—'), r => safe(r.name) + ' · ' + people(r.count))],
    ['교과 · 일부 적용', d => list(d.susi?.filter(r => r.type === '교과' && r.minReq === '△'), r => safe(r.name) + ' · 아래 기준 확인')],
    ['적용 기준', d => list(d.minScore, r =>
      `<b>${safe(r.name)} · ${safe(r.track)}</b><br><strong>${safe(r.req)}</strong>
      <small>${subjects(r,['국','수','영','탐'])}</small>${safe(r.note)}`)],
    ['그 외 전형 · 최저 없음', d => list(d.susi?.filter(r => r.type !== '교과' && r.minReq === '—'), r => safe(r.name))]
  ],
  '정시 반영': [
    ['반영 방법', d => list(d.jeongsi, r =>
      `<b>${safe(r.track)} ${safe(r.desc)}</b><br>${safe(r.method)} ${subjects(r,['국','수','영','탐','탐과목수','한국사'])}<small>${safe(r.비고)}</small>`)],
    ['참고', d => safe(d.jeongsiNote) || '미등록']
  ],
  '자료 출처': [['검증 기록', reviewPanel]]
};
const tabs = ['전체', ...Object.keys(sections)];
let mode = tabs.includes(saved.get('tab')) ? saved.get('tab') : '전체';
const defaultIntro = `대학·캠퍼스 ${COLLEGES.length}곳 중 최대 5곳을 선택하세요. ‘수시 일부’는 어디가 2028 수록 전형만 비교합니다.`;
const searchKey = text => text.toLowerCase().replace(/대학교/g,'대').replace(/한국기술교대|한기대/g,'한국기술교육대').replace(/에리카/g,'erica').replace(/한국산업기술대/g,'한국공학대').replace(/[()\s]/g,'');
function choices() {
  const q = searchKey($('#search').value);
  let region = '';
  $('#choices').innerHTML = COLLEGES.map((d,i) => {
    if (![d.key,d.fullName,d.location,d.region].some(value => searchKey(value || '').includes(q))) return '';
    const heading = region !== d.region ? '<b>' + safe(d.region) + '</b>' : '';
    region = d.region;
    return heading + `<label><input type="checkbox" value="${i}">${safe(d.key)}${d.partial ? '<small>수시 일부</small>' : ''}</label>`;
  }).join('') || '<p>검색 결과가 없습니다.</p>';
  sync();
}
function sync() {
  $('#count').textContent = '선택 대학  ' + selected.size + ' / 5';
  for (const input of document.querySelectorAll('#choices input')) {
    input.checked = selected.has(COLLEGES[input.value].id);
    input.disabled = !input.checked && selected.size === 5;
  }
}
function updateSwipeHint() {
  const sheet = $('#sheet');
  $('#swipe').hidden = sheet.scrollWidth <= sheet.clientWidth + 1;
}
new ResizeObserver(updateSwipeHint).observe($('#sheet'));
function render() {
  sync();
  $('#intro').textContent = mode === '학생부 교과 반영방법'
    ? '지정 교과 내 전 과목은 대학이 정한 교과 안에서만 전부 반영한다는 뜻입니다. 학종은 아래 서류평가 행을 따로 확인하세요.'
    : defaultIntro;
  const params = new URLSearchParams();
  selected.forEach(id => params.append('u',id));
  params.set('tab',mode);
  try { sessionStorage.setItem(storageKey,params.toString()); } catch {}
  history.replaceState(null,'','#' + params);
  const schools = [...selected].map(id => COLLEGES.find(d => d.id === id));
  document.querySelectorAll('#compare-tabs button').forEach(b => b.setAttribute('aria-pressed',b.textContent === mode));
  const sheet = $('#sheet');
  sheet.scrollTo(0,0);
  if (!schools.length) {
    $('#swipe').hidden = true;
    sheet.innerHTML = '<div class="empty"><h2>비교할 대학을 선택하세요</h2><p>선택한 순서대로 대학이 나란히 표시됩니다.</p></div>';
    return;
  }
  const rows = mode === '전체'
    ? Object.entries(sections).filter(([name]) => name !== '자료 출처')
        .flatMap(([name, items]) => [[name], ...items])
    : [...sections[mode]];
  if (['전체','수능최저','수시 전형','자료 출처'].includes(mode) && schools.some(d => d.review.checkMinimum)) {
    rows.unshift(['수능최저 확인', d => d.review.checkMinimum
      ? '어디가 2028 수록 전형 기준입니다. ‘최저 없음’은 해당 전형에만 해당하며, 모집단위별 예외는 대학 시행계획에서 추가 확인이 필요합니다.'
      : '—']);
  }
  if (schools.some(d => d.review.warning)) rows.unshift(['확인 사항', d => '<span class="review-warning">' + safe(d.review.warning) + '</span>']);
  sheet.innerHTML = `<table aria-label="${mode} 비교" style="--schools:${schools.length}">
    <colgroup><col><col span="${schools.length}"></colgroup>
    <thead><tr><th scope="col">${mode}</th>${schools.map((d,i) =>
      `<th scope="col"><button data-remove="${i}" aria-label="${safe(d.key)} 제외">×</button>${safe(d.key)}
      <small>${safe(d.location)}${d.partial ? ' · 수시 일부' : ''}</small>${reviewBadge(d.review)}</th>`).join('')}</tr></thead>
    <tbody>${rows.map(([name,format]) => !format
      ? `<tr class="section-row"><th colspan="${schools.length + 1}"><span>${safe(name)}</span></th></tr>`
      : `<tr><th scope="row">${safe(name)}</th>${schools.map(d =>
      '<td>' + format(d) + '</td>').join('')}</tr>`).join('')}</tbody></table>`;
  updateSwipeHint();
}
$('#compare-tabs').innerHTML = tabs.map(name => '<button>' + name + '</button>').join('');
$('#compare-tabs').onclick = e => {
  if (e.target.matches('button')) { mode = e.target.textContent; render(); }
};
$('#choices').onchange = e => {
  const id = COLLEGES[e.target.value].id;
  if (!e.target.checked) selected.delete(id);
  else if (selected.size < 5) selected.add(id);
  render();
};
$('#sheet').onclick = e => {
  if (!e.target.matches('[data-remove]')) return;
  selected.delete([...selected][e.target.dataset.remove]);
  render();
};
$('#clear').onclick = () => { selected.clear(); $('#search').value = ''; choices(); render(); };
$('#search').oninput = choices;
choices();
render();
