# 대학진학 PreView — 2028 대입전형 시행계획

2028학년도부터 5등급 체제로 전환되며 입시제도가 전면 개편됩니다.
전국 대학의 변경된 전형 정보를 지역별 지도 인터랙션으로 한눈에 정리하는 프로젝트입니다.

---

## 파일 구조

```
sen-landing/
├── data/                   ← 권역별 대학 JSON 원본 및 generated/ 자동 생성본
├── scripts/build-data.mjs  ← 데이터 검사 및 화면용 파일 생성
├── index.html              ← 메인: 전국 SVG 지도 + 수능최저 필터 탭
├── style.css               ← 공통 스타일
├── seoul.html              ← 서울 지도 페이지
├── seoul-detail.html       ← 서울 대학 상세 (iframe용)
├── gyeonggi-detail.html    ← 경기·인천 대학 상세
├── gangwon-detail.html     ← 강원 상세
├── chungcheong-detail.html ← 충청·대전·세종 상세
├── gyeongsang-detail.html  ← 경상·대구·부산 상세
├── jeolla-detail.html      ← 전라·광주 상세
├── jeju-detail.html        ← 제주 상세
├── images/enrollment/      ← 모집요강 이미지
├── skill.md                ← 기술 패턴·로직 상세 문서
└── README.md               ← 이 파일
```

---

## 페이지 구조

| 지역 | 진입 방식 | 상세 페이지 |
|------|-----------|-------------|
| **서울** | index.html → seoul.html 이동 | seoul-detail.html |
| **경기·인천** | index.html SVG 줌 | gyeonggi-detail.html |
| 강원~제주 | index.html SVG 줌 | *-detail.html |

> 서울만 대학 수가 많아 별도 HTML로 분리. 나머지는 SVG 줌 + iframe.

---

## 대학 정보 고치기

예를 들어 서울여대 전형이 바뀌면 [서울여대 파일](data/seoul/서울여대.json)의 `detail`을 고친다.
지역별 폴더 이름은 [권역 목록](data/regions.json)에서 찾을 수 있다.

1. 대학별 JSON 파일을 수정한다. 새 대학은 같은 권역의 비슷한 파일을 복사하고 기존 대학의 전형과 좌표가 남지 않게 확인한다.
2. 프로젝트 폴더에서 Node.js로 아래 명령을 실행한다. 별도 패키지 설치는 필요 없다.

```bash
node scripts/build-data.mjs
```

3. 모집인원 경고가 나오면 원문에서 별도 모집 인원 등을 확인한다. 경고가 있어도 원래 숫자를 유지한다.
4. index.html을 열어 목록, 지도, 상세 화면을 확인한다. 수능최저 탭도 함께 생성된다. 전형별 조건과 비고가 맞게 표시되는지 확인한다.
5. 배포할 때는 data/generated 폴더도 함께 올린다. 이 폴더는 직접 편집하지 않는다. `node scripts/build-data.mjs --check`로 최신 상태인지 검사할 수 있다.

| 필드 | 쓰임 |
|---|---|
| key | 권역 안에서 캠퍼스를 구분하는 고유 이름. 기존 링크 유지를 위해 변경에 주의한다. |
| detail | 정식 명칭, 위치, 전형과 모집인원. 준비 중인 학교는 생략 가능하다. |
| detail.badges | 2028 정보를 반영한 뒤 new2028을 넣으면 홈 집계와 지도 표시가 갱신된다. |
| card | 전국 화면의 목록 및 업데이트 카드. 업데이트 대학은 필수다. |
| marker | 전국 지도에서 지역을 확대했을 때의 표시 이름과 좌표 |
| localMarker | 서울·경기 별도 지도와 목록에 쓰는 좌표와 라벨 방향 |

[통합 당시 차이가 있었던 항목](data/migration.md)도 참고한다.

---

## 로컬 개발

```bash
cd sen-landing
python3 -m http.server 8080
open http://localhost:8080
```

## 출처와 검증 상태 관리

대학 JSON의 `detail.review`에 기록한다. [서울여대 예시](data/seoul/서울여대.json)를 참고한다.
값이 없으면 원문 미확인으로 표시한다. 홈의 N은 2028 자료가 입력됐다는 뜻이다.

| 필드 | 입력 방법 |
|---|---|
| status | pending 원문 미확인, reviewing 대조 중, verified 원문 대조 완료 |
| type | 자료명과 판본. 예를 들어 2028학년도 수시 모집요강 정정본 |
| source | 대학 입학처의 해당 공지 또는 원문 PDF 주소 |
| pages | 참고한 쪽. 예를 들어 12~15쪽 |
| updatedAt | 데이터를 수정할 때마다 수정일을 YYYY-MM-DD로 입력 |
| updatedBy | 이전 README에 정확한 날짜 없이 ‘~ 2026-05-04’로 남은 기록. 수정일을 입력할 때 삭제 |
| checkedAt | 원문을 직접 대조한 날짜. 데이터 입력일과 구분 |
| note | 화면에 공개할 주의사항. 개인 정보는 입력하지 않는다. |

원문을 대조한 뒤에만 verified로 변경한다. 일부만 확인했다면 reviewing으로 두고 확인 범위를 note에 적는다.
문서가 바뀌면 상태를 되돌리고 날짜와 출처를 갱신한다. 데이터 생성 시 완료 상태에는 2028 표시, 자료명, 링크, 수정일, 확인일이 필요하다.
모집인원 합계가 다르거나 완료 후 수정일이 확인일보다 늦으면 재확인 필요로 표시한다. 날짜는 자동 기록되지 않는다.
기존 자료의 출처와 확인일은 추정하지 않았다. 업데이트 날짜는 통합 전 README의 2028 업데이트 현황에서 가져왔다.

검사 명령은 `node --test scripts/*.test.mjs`와 `node scripts/build-data.mjs --check`이다.

## 대학별 전형 비교

상단 ‘대학비교표’로 compare.html을 열고 ‘관심학과별 대학비교’로 학과별 모집인원을 확인한다. 2028 업데이트 대학과 data/compare-additions.json에 등록한 수시 일부 반영 대학 중 최대 5개 캠퍼스를 선택하면 선택 순서대로 표시된다. 주소의 # 뒤에 선택 항목이 저장되어 새로고침하거나 같은 주소를 북마크하면 다시 볼 수 있다. 선택 초기화로 해제한다.

비교 자료는 기존 생성 명령으로 data/generated/compare.js에 함께 생성된다. 모집인원은 등록된 총계를 사용하며 빈칸을 0명으로 계산하지 않는다. 수능최저 비교 탭에는 홈 필터에서 제외한 의약학 전형도 포함된다.
