const reviewLabels = {
  pending: '원문 미확인', reviewing: '대조 중', attention: '재확인 필요', verified: '원문 대조 완료'
};

function reviewBadge(review) {
  return `<span class="review-badge ${review.state}">${review.checkMinimum ? '원문 추가 확인 필요' : reviewLabels[review.state]}</span>`;
}

function updateDate(review) {
  return review.updatedAt ? '수정 ' + review.updatedAt :
    review.updatedBy ? review.updatedBy + '까지 반영' : '수정일 미기록';
}

function reviewPanel(detail) {
  const r = detail.review;
  const escape = value => String(value).replaceAll('&','&amp;').replaceAll('<','&lt;')
    .replaceAll('>','&gt;').replaceAll('"','&quot;');
  const link = r.source
    ? `<a href="${escape(r.source)}" target="_blank" rel="noopener noreferrer">원문 열기 ↗</a>`
    : '원문 링크 미등록';
  return `<section class="review-panel" aria-label="자료 출처와 검증 상태">
    <div>${reviewBadge(r)} <strong>${r.current ? '2028학년도' : '2028 반영 미확인'} ${escape(r.type)}</strong></div>
    <div>${link}${r.pages ? ' · ' + escape(r.pages) : ''}</div>
    <div>${updateDate(r)} · ${r.checkedAt ? '원문 확인 ' + r.checkedAt : '확인일 미기록'}</div>
    ${r.warning ? '<strong class="review-warning">' + escape(r.warning) + '</strong>' : ''}
    ${r.note ? '<div>' + escape(r.note) + '</div>' : ''}
  </section>`;
}

function adigaMinimumTable(detail) {
  const rows = detail.minScore.map(row => `<tr>
    <td>${row.name}</td><td>${row.track || ''}</td>
    <td style="text-align:left;white-space:normal;overflow-wrap:anywhere">${row.req}</td>
  </tr>`).join('');
  return `<section class="detail-section">
    <div class="detail-section-title" style="--accent:#a78bfa">2028 수시모집 — 최저학력기준</div>
    <table class="adm-table">
      <thead><tr><th>전형</th><th>모집단위·캠퍼스</th><th>수능최저 및 예외</th></tr></thead>
      <tbody>${rows}</tbody>
    </table>
    <small>어디가 대입정보 119 · PDF ${detail.adiga.pages}쪽 · 대학별 원문 대조 전</small>
  </section>`;
}

function adigaAdmissionsNotes(detail) {
  const previous = detail.previousAdmissions;
  const table = (head, rows) => rows.length ? `<table class="adm-table">
    <thead><tr>${head.map(h => `<th>${h}</th>`).join('')}</tr></thead>
    <tbody>${rows.map(row => '<tr>' + row.map(cell =>
      `<td style="white-space:normal;overflow-wrap:anywhere">${cell ?? ''}</td>`).join('') + '</tr>').join('')}</tbody>
  </table>` : '';
  return `<p style="font-size:14px;color:#475569">수능최저　● 적용 · — 미적용 · △ 세부 조건 확인<br>
    어디가 수록 범위 기준입니다. 모집단위별 인원은 대학 전체와 다를 수 있습니다.</p>
    ${detail.minScore?.length ? adigaMinimumTable(detail) : ''}
    ${previous ? `<details class="detail-section">
      <summary style="cursor:pointer;color:#475569">기존 수시 자료 보기 · 학년도 미확인</summary>
      <p>논술·실기 등 이번 자료에 없는 전형도 포함합니다. 2028 표와 중복될 수 있습니다.</p>
      ${table(['구분','전형명','인원','최저','전형방법'],previous.susi.map(r=>[r.type,r.name,r.count,r.minReq,r.method]))}
      ${table(['전형','계열','국','수','영','탐','최저','비고'],previous.minScore.map(r=>[r.name,r.track,r.국,r.수,r.영,r.탐,r.req,r.note]))}
    </details>` : ''}`;
}
