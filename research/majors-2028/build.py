from pathlib import Path
import csv,html,re,os
os.chdir(Path(__file__).parent)
p=Path('index.html')
page=p.read_text()
with open('majors.csv',encoding='utf-8-sig') as f:
 head,*rows=csv.reader(f)
def science_rows(name):
 with open(name,encoding='utf-8-sig') as f:
  return list(csv.reader(f))[1:]
excluded_stem={'건국대','경희대 서울','고려대','국민대','명지대 인문','상명대','서강대','서울대','연세대','한양대','홍익대','중앙대','이화여대','덕성여대','동덕여대','숙명여대','성신여대','서울여대'}
science=science_rows('science.csv')
more=science_rows('science-additions.csv')
more_regions={(r[1],r[2]):r[-1] for r in more}
science.extend(r[:-1] for r in more)
science=[r for r in science if r[1] not in excluded_stem]
stem_keys={(r[1],r[2]) for r in science}
rows.extend(science)
# Keep separately allocated restricted tracks out of the comparison and downloads.
def check_track(label):
 assert not re.search('특성화고|특성화고교|재직자|농어촌',re.sub(r'\s+', '',label)), label
for row in rows:
 check_track(row[6])
 if row[3]:
  assert sum(map(int,re.findall(r'\d+',row[6])))==int(row[3]),row[:3]
assert len({(r[1],r[2]) for r in rows})==len(rows)
with open('path-rates.csv',encoding='utf-8-sig') as f:
 records=list(csv.reader(f))[1:]
 stem_rates=[r for r in science_rows('science-rates.csv') if tuple(r[:2]) in stem_keys]
 records.extend(stem_rates)
 with open('science-visible-rates.csv','w',encoding='utf-8-sig',newline='') as visible:
  csv.writer(visible,lineterminator='\n').writerows([next(csv.reader(open('science-rates.csv',encoding='utf-8-sig')))]+stem_rates)
 for record in records:check_track(record[2]+record[4])
 rates={(u,n,label,year):values for u,n,label,year,*values in records}
 assert len(rates)==len(records)
assert {(u,n) for u,n,_,_ in rates} <= {(r[1],r[2]) for r in rows}
def minimum(u,n,t):
 if (u,n)==("가천대","자유전공"):return "지역균형 없음"
 if u=='수원대':return '교과우수 2합7 / 고교추천 1개 영역 4등급 이내'
 if u=='용인대':return '교과성적우수자 2합8 (국·수·영) / 일반학생 없음'
 if u=='고려대 세종':return '교과 일반·논술 일반 1개 영역 3등급 이내 (국·수·영·탐·한국사 모두 응시)'
 if u=='인하대':return '지역균형·논술우수자 2합6 (탐구 상위 1과목)'
 if u=='가톨릭대 성심':return '지역균형 2합7 (탐구 1과목)'
 if u=='한세대':return '수능최저 없음'
 if u=='한경국립대':return '교과 일반 안성 2합8 (탐구 상위 1과목·한국사 응시) / 평택 없음'
 if u=='세종대':
  tests=[x for x in ('지역균형','논술우수자') if x in t]
  return '·'.join(tests)+' 2합5 (탐구 1과목)' + (' / 학종 없음' if '세종인재' in t else '') if tests else '학종 최저 없음'
 if u.startswith('단국대'):
  if '지역균형' in t:return '지역균형 '+('2합6' if u.endswith('죽전') else '2합8')+' · 탐구 1과목'
  if '교과' in t:return '교과우수자 2합8 · 탐구 1과목'
  return '없음'
 if u in ('경희대 국제','경희대 서울'):
  return '·'.join(x for x in ['지역균형','네오르네상스(서류형)','논술우수자'] if x in t)+' 2합5 · 탐구 상위 1과목 · 한국사 5등급 이내 / 면접형 최저 없음'
 if u=='건국대':
  if not t:return '수시 미선발'
  tests=[x for x in ('KU지역균형','KU논술') if x in t]
  return '·'.join(tests)+' 3합8 (한국사 포함 5개 중 3개)' if tests else '없음'
 if u=='서울시립대':return '지역균형 3합7 · 한국사 4 이내'
 if u=='동덕여대':return '학생부교과우수자·논술우수자 2합7'
 if u=='덕성여대':return '고교추천·논술 2합7'
 if u=='아주대':
  return ('고교추천·ACE서류' if '서류' in t else '고교추천')+(' 2합5' if n in ('금융공학과','디지털미디어학과') else ' 2합6')
 if u=='이화여대':return ('고교추천·' if '추천' in t else '')+'미래인재 서류·논술 3합7'
 if u=='상명대 천안':return '학생부교과 2합10' if '교과' in t else '교과 모집 없음'
 if u=='숙명여대':return '지역균형 없음 / 논술 2합5' if '논술' in t else '지역균형 없음'
 if u=='한양대 ERICA':return ('지역균형·논술' if '논술' in t else '지역균형')+' 2합6 / 서류형 2합7'
 if u=='한국공학대':return '교과우수자 2합8 (한국사 응시) / 지역균형 없음' if '교과우수' in t else '없음'
 if u=='숭실대':return ('교과우수자·논술' if '논술' in t else '교과우수자')+' 2합6'
 if u=='인천대':return '교과성적우수자 '+('2합6' if '동북아' in n else '2합7')
 if u.startswith('경기대'):return '교과성적우수자 2합7 (한국사 6 이내, 영어 1·2등급 동일) / 학교장추천 없음'
 return {'가천대':'학생부우수자·논술 2합6','서울여대':'교과우수자 2합7','명지대 인문':'학교장추천·명지인재서류 2합6','단국대 죽전':'지역균형 2합6','단국대 천안':'교과우수자 2합8'}[u]

all_keys={(r[1],r[2]) for r in rows}
# 대교협 2028 대입정보 119 교과·학종·자연계 논술표 및 대학별 시행계획
def stem_minimum(u,n,t):
 parts=[]
 def add(token,label,value):
  if token in t:parts.append(label+' '+value)
 if u=='가천대':
  add('학생부우수','학생부우수자','2합6')
  add('논술','논술','2합6 (국어 또는 수학 반영 시 2합7)')
 elif u=='가톨릭대 성심':add('지역균형','지역균형','2합7')
 elif u=='강남대':add('지역균형','지역균형','없음' if '야간' in n else '1개 3등급 이내')
 elif u=='경기대 수원':add('교과성적','교과성적우수자','2합7 · 한국사 6 이내 (영어 1·2등급 동일)')
 elif u=='경북대':
  v='없음' if n.startswith('과학기술대학') else '2합5 (수학 포함)' if n.startswith('IT') else '2합5' if n=='자율전공학부' else '2합6' if n.startswith('자연') else '2합6 (수학 포함)'
  add('교과우수','교과우수자',v)
  add('논술','논술',v)
 elif u=='경상국립대':add('교과','교과 일반','없음' if '컴퓨터공학부' in n or '건축공학부' in n else '세부 기준 미확인' if '자율전공' in n else '2합10 · 한국사 응시')
 elif u=='공주대':add('교과','교과','2합11' if '산업과학' in n else '2합10')
 elif u=='광운대':add('지역균형','지역균형','2합6')
 elif u=='동국대':add('논술','논술','2합5 · 한국사 4 이내')
 elif u=='명지대 자연':
  add('학교장추천','학교장추천','2합7')
  add('명지인재서류','명지인재서류','2합7')
 elif u=='부산대':
  add('교과우수','교과우수','2합5 (수학 포함)')
  add('종합 서류','학종 서류','2합6 (수학 포함)')
 elif u=='삼육대':
  add('학교장','학교장추천','2합7')
  add('논술','논술','1개 3등급 이내')
 elif u=='서경대':add('교과우수','교과우수자','2합8')
 elif u=='서울과기대':add('고교추천','고교추천','2합6')
 elif u=='서울시립대':
  add('지역균형','지역균형','3합7 · 한국사 4 이내')
  add('논술','논술','3합7 · 한국사 4 이내')
 elif u=='성균관대 자연':
  high=n in ('자유전공계열','컴퓨터공학과','전자전기정보공학부','반도체융합공학과','지능형소프트웨어학과','반도체시스템공학과')
  add('추천인재','추천인재','3합6' if high else '3합7')
  add('융합인재','융합인재','3합6')
  add('논술','논술',('3합5' if high else '3합6')+(' (언어형 수학 필수)' if '언어형' in t and n!='자유전공계열' else ''))
 elif u=='수원대':
  add('교과우수','교과우수','2합7')
  add('고교추천','고교추천','1개 4등급 이내')
 elif u=='순천향대':add('교과우수','교과우수자','국·수·영 중 1개 5등급 이내')
 elif u=='을지대':return '논술 없음 / 학교장추천 미확인'
 elif u=='인천대':add('교과성적','교과성적우수자','2합7')
 elif u=='전북대':add('일반학생','교과 일반','2합7' if '융합자율전공' in n else '국·수·영·과 중 2합8 (수학 포함)')
 elif u=='제주대':add('교과','교과 일반','2합10')
 elif u=='충남대':
  add('교과','교과 일반','2합7' if '자연과학' in n else '2합6 (수학 필수)' if n.startswith('공과대학') else '2합6')
  add('Ⅰ 서류','학종 서류','없음')
 elif u=='한국외대 글로벌':
  add('학교장추천','학교장추천','2합6')
  add('논술','논술','2합6')
 elif u=='한국항공대':
  add('교과성적','교과성적우수자','2합6')
  add('논술','논술','2합6')
 elif u=='한성대':add('교과우수','교과우수','2합8' if '야간' in n else '2합7 (야간 2합8)')
 elif u=='경희대 국제':return minimum(u,n,t)
 elif u in ('세종대','인하대'):
  for key in ['지역균형','논술']:add(key,key,'2합5' if u=='세종대' else '2합6')
 elif u not in ('신한대','성결대','백석대','청운대'):return '미확인'
 return ' / '.join(parts) or '없음'

regular={}
with open('regular.csv',encoding='utf-8-sig') as f:
 for school,dept,group,kind,count in list(csv.reader(f))[1:]+science_rows('science-regular.csv')+science_rows('science-additions-regular.csv'):
  if school in excluded_stem and (school,dept) not in all_keys:continue
  check_track(kind)
  assert group in ('가군','나군','다군') and (int(count)>0 or (count=='0' and kind=='수시 이월'))
  regular.setdefault((school,dept),[]).append((group,kind,count))
assert set(regular)=={(r[1],r[2]) for r in rows if r[4]}
assert {(u,n,label) for u,n,label,y in rates if label.startswith('정시 ') and not label.endswith('(분리 전)')} <= {
 (u,n,f'정시 {group} {kind}') for (u,n),paths in regular.items() for group,kind,count in paths}
export=[head+['2028 수능최저 요약','수시 전형별 2028 인원 및 과거 경쟁률','정시 군·전형별 2028 인원 및 과거 경쟁률','경쟁률 출처']]

def exam_share(u,n,late,note):
 if '정시 미선발' in note:return ''
 kinds={k for _,k,_ in late}
 lines=[]
 def fixed(*values,label=''):
  assert sum(v for v in values if isinstance(v,int))==100
  subjects=['국어','수학','영어']+(['탐구'] if len(values)==4 else ['통합사회','통합과학'])
  cells=''.join(f'<span>{a} <b>{v}{"%" if isinstance(v,int) else ""}</b></span>' for a,v in zip(subjects,values))
  lines.append(f'{label}<div>{cells}</div>')
 def info(t):lines.append(f'<small style="display:block;white-space:normal;word-break:keep-all">{t}</small>')
 if not late:info('계열 참고 · 모집단위별 적용 확인 필요')
 elif u in ('숙명여대','숭실대','아주대','한양대 ERICA') or (u.startswith('경희대') and '전공학부' not in n) or n in ('디자인공학부','영화예술학과','보건행정학과','자유전공'):
  info('계열 참고 · 적용 계열 및 전형 확인 필요')
 if (u,n) in stem_keys and u not in ('건국대','가천대'):
  if u=='서울과기대':
   if n in ('ST자유전공학부','자유전공학부(기술경영융합대학)'):fixed(30,30,20,10,10)
   else:fixed(20,40,20,5,15)
   info('한국사 4등급부터 감점')
  elif u=='단국대 죽전':
   if '건축학전공' in n:fixed(35,25,20,10,10)
   else:fixed(25,35,20,5,15)
   info('한국사 등급별 가산점')
  elif u=='단국대 천안':
   fixed(20,40,20,20)
   info('탐구 상위 1과목')
  elif u=='아주대':fixed(20,40,10,5,25,label='자연 기준')
  elif u=='숭실대':fixed(25,35,15,10,15,label='자연 기준')
  elif u=='한양대 ERICA':
   if note=='정시 자연2':fixed(25,35,15,25)
   else:fixed(25,35,10,30)
  elif u=='한국공학대':
   fixed(25,35,20,20,label='일반학생1 · 공학')
   if '일반학생2' in kinds:info('일반학생2 · 수학 포함 상위 3영역 순 45%·35%·20%')
  else:raise ValueError((u,n))
 elif u=='가천대':
  info('일반1 · 국어·수학·영어·통합사회·통합과학 중 상위 4영역 순 약 35.71% · 28.57% · 21.43% · 14.29%')
  if '일반전형2' in kinds:info('일반2 · 같은 5영역 중 상위 3영역 순 약 41.67% · 33.33% · 25%')
 elif u=='건국대':
  if '실기' in kinds or n=='영화예술학과':info('국어 45% · 영어 25% · 수학·탐구 중 우수 1개 30%')
  else:info('국어·수학 우수순 45%·35% · 영어 10% · 탐구 상위 1과목 10%')
 elif u.startswith('경희대'):
  if '전공학부' in n:
   info('적용 계열 확인 필요')
   fixed(35,35,'감점',30,label='사회')
   fixed(30,40,'감점',10,20,label='자연')
  elif n in ('글로벌커뮤니케이션학부','일본어학과','국어국문학과','영어영문학과','응용영어통번역학과'):fixed(40,35,'감점',25)
  else:fixed(35,35,'감점',30)
  info('영어 1~2등급 감점 없음 · 3등급 −2점 · 4등급 −4점')
  info('인문·사회 탐구 상위 1과목 · 한국사 감점')
 elif u=='단국대 죽전':
  if n in ('퇴계혁신칼리지','경영학부','국제경영학과','경제학과','무역학과'):fixed(25,35,20,10,10)
  else:fixed(35,25,20,15,5)
  info('한국사 등급별 가산점')
 elif u=='단국대 천안':
  if n in ('율곡혁신칼리지','심리학과'):fixed(30,35,20,15)
  elif n=='식품자원경제학과':fixed(20,40,20,20,label='자연 기준 · 계열 확인 필요')
  else:fixed(35,25,20,20)
  info('탐구 2과목 합산' if n=='심리학과' else '탐구 상위 1과목')
 elif u in ('덕성여대','서울여대'):
  info('국어·수학·영어·탐구(상위 1과목) 우수순 '+('30%·25%·25%·20%' if u=='덕성여대' else '35%·30%·20%·15%'))
 elif u=='동덕여대':info('국어·수학 우수순 35%·25% · 영어 20% · 탐구 상위 1과목 20%')
 elif u=='서울시립대':
  if n in ('경영학부','경제학부','세무학과'):fixed(35,35,'감점',30)
  else:fixed(40,25,'감점',35)
  info('탐구 2과목 · 통합사회 3% 가산 · 한국사 감점')
 elif u=='세종대':
  if '융합형' in kinds:fixed(30,30,20,10,10,label='융합형')
  elif n=='자유전공학부':
   info('수능형 · 유리한 계열 적용')
   fixed(35,30,15,10,10,label='인문')
   fixed(20,40,15,10,15,label='자연')
  else:fixed(35,30,15,10,10,label='수능형')
 elif u=='숙명여대':
  if n in ('일본학과','한국어문학부','아동복지학부','문헌정보학과','문화관광학전공','교육학부','역사문화학과'):fixed(35,20,20,15,10,label='인문1')
  else:fixed(35,25,15,15,10,label='인문2')
 elif u=='숭실대':
  if n in ('경영학부','벤처중소기업학과','경제학과','글로벌통상학과','금융학부'):fixed(25,35,15,15,10)
  elif n=='글로벌미디어학부':fixed(25,35,15,10,15)
  else:fixed(35,20,20,15,10)
 elif u=='아주대':
  if n=='디지털미디어학과':fixed(20,40,10,5,25)
  elif n in ('경영학과','금융공학과','경영인텔리전스학과'):fixed(25,35,15,20,5)
  else:fixed(35,20,15,25,5)
 elif u=='인천대':
  if n=='동북아국제통상전공':fixed(25,35,20,20)
  else:fixed(35,25,20,20)
  info('탐구 상위 1과목')
 elif u in ('한경국립대','상명대 천안'):
  info('국어·수학·영어 중 우수 2개 각 40% · 탐구 상위 1과목 20%')
 elif u=='한국공학대':
  if n=='디자인공학부':fixed(25,35,20,20,label='일반학생1 · 공학')
  else:fixed(30,30,20,20,label='일반학생1 · 경영')
  if '일반학생2' in kinds:info('일반학생2 · 수학 필수, 국어·영어·탐구 중 2개 선택 후 우수순 45%·35%·20%')
 elif u=='한양대 ERICA':
  if n in ('경영학부','경제학부'):fixed(25,35,15,25)
  else:fixed(35,25,15,25,label='인문 기준')
 elif u=='이화여대':
  info('가·나군 국어 30% · 수학 30% · 영어 10%')
  info('수능전형 탐구 우수순 20%·10% / 수능-학생부 탐구 각 15%')
 elif u=='한세대':info('국어·수학 중 1개 40% · 영어 30% · 탐구 1과목 30%')
 elif u.startswith('경기대'):
  if n=='경영학부':fixed(30,35,20,15,label='소프트웨어경영대 기준')
  else:fixed(40,25,20,15,label='인문 기준')
 elif u=='명지대 인문':
  if '경영' in n:fixed(30,30,20,20)
  else:fixed(35,25,20,20)
 elif u=='수원대':
  info('인문 국어 고정 · 우수순 30%·30%·25%·15%')
  info('자연 수학 고정 · 40%·25%·20%·15%')
 elif u=='가톨릭대 성심':fixed(30,25,20,25)
 elif u in ('고려대 세종','인하대'):fixed(35,25,15,25)
 elif u=='용인대':fixed(40,30,20,10)
 else:info('반영비율 확인 필요')
 single=(
  u in ('덕성여대','서울여대','동덕여대','인천대','한경국립대','상명대 천안','한세대','경기대 서울','경기대 수원')
  or (u=='건국대' and '실기' not in kinds and n!='영화예술학과')
  or (u.startswith('경희대') and '전공학부' not in n)
  or (u=='단국대 천안' and n!='심리학과')
  or (u=='한국공학대' and '일반학생1' in kinds)
 )
 if u.startswith('경기대'):info('탐구 상위 1과목')
 if u=='한국공학대':info('일반학생1 · 탐구 1과목')
 attr=' data-one-subject' if single else ''
 return f'<div class="exam-share"{attr}><b>수능 영역별 반영비율</b>'+''.join(lines)+'</div>'

from urllib.parse import quote
import json
def map_data(file,constant):
 line=next(x for x in Path('../../data/generated/'+file+'.js').read_text().splitlines() if x.startswith('const '+constant+' = '))
 return json.loads(line.split(' = ',1)[1].rstrip(';'))
targets={m['key']:region for region,data in map_data('regions','REGIONS').items() if region!='seoul' for m in data.get('markers',[])}
targets.update({m[0]:'seoul' for m in map_data('seoul','SEOUL_MARKERS')})
def campus_cell(u,g):
 key={'서울과기대':'서울과학기술대','명지대 인문':'명지대','경희대 서울':'경희대'}.get(u,u.replace(' ','(')+(')' if ' ' in u else ''))
 if key not in targets and key+'학교' in targets:key+='학교'
 group='<small>'+g.replace(' / ','·')+'</small>'
 if key not in targets:
  print('지도 미등록',u)
  return u+'<br>'+group
 region=targets[key]
 url='../../seoul.html?uni=' if region=='seoul' else '../../index.html?region='+region+'&amp;uni='
 label=u+' 대학 지도와 입시 정보 보기 (새 창)'
 return f'<a class="campus-link" href="{url}{quote(key)}" target="_blank" rel="noopener" title="{label}" aria-label="{label}">{u} <span class="campus-map" aria-hidden="true">↗</span><br>{group}</a>'

out=[]
for row in rows:
 g,u,n,a,b,total,t,note,urls=map(html.escape,row)
 if total:assert int(a)+int(b or ('0' if '정시 미선발' in note else ''))==int(total)
 links=urls.split(' | ')
 assert all(x.startswith('https://') or Path(x).is_file() for x in links)
 refs=' '.join(f'<a target="_blank" rel="noopener" href="{x}">표 {j+1} ↗</a>' for j,x in enumerate(links))
 alias='자율전공 무전공' if (u,n)==('가천대','자유전공') else ''
 if u in ('덕성여대','동덕여대') or (u=='서울시립대' and n=='경영학부'):alias='경영학과 경영학부 경영학전공 '+u.replace('여대','여자대학교')
 if u=='덕성여대':alias+=' 국제통상학전공 심리학전공 국어국문학전공 일어일문학전공 영어영문학전공 중어중문학전공 스페인어전공'
 if re.search('일어|일본',n):alias='일본어 일본어과 일어 일문'
 elif re.search('국어국문|한국어문|한국언어',n):alias='국문학과 국어국문 한국어'
 elif '경제학' in n:alias='경제학과'
 if u=='건국대':
  alias+=' 건국대학교 건대'
  if n=='경영학과':alias+=' 경영학부'
 if u=='경희대 서울' and n=='경영회계계열':alias+=' 경영학과 경영학부 회계학과'
 if u=='서울시립대':
  alias+=' 서울시립대학교 UOS'
  refs=refs.replace('표 1 ↗','모집표 ↗').replace('표 2 ↗','입학처 ↗')
 if '주요 전형 소계' in note:
  refs=refs.replace('표 1 ↗','시행계획 요약 ↗')
  note=note.replace('수시 주요 전형 소계','주요 수시 전형만 합산').replace('주요 전형 소계','주요 수시 전형만 합산')
  if '경영' in n:alias+=' 경영학과 경영학부'
 stem=tuple(row[1:3]) in stem_keys
 additional=tuple(row[1:3]) in more_regions
 if additional:
  alias=''
  refs=refs.replace('모집표 ↗','시행계획 요약 ↗')
 if stem:
  alias+=' '+g.replace(' / ',' ')
  for field,terms in [('컴퓨터','소프트웨어 컴공 SW'),('AI공학','인공지능 AI'),('이공자율전공','자율전공 자유전공 무전공 광역'),('전자공학','전기전자 전자공학 전자과'),('물리','물리학')]:
   if field in g:alias+=' '+terms
 if u=='서울과기대':criterion=('고교추천 2합6 / 논술 없음' if n=='ST자유전공학부' else '고교추천 2합6 / 학종 없음' if t else '수시 미선발')
 elif additional:criterion=stem_minimum(u,n,t)
 elif stem and u=='아주대':criterion=('고교추천·ACE서류' if '서류' in t else '고교추천')+' 2합5'
 elif stem and u=='한양대 ERICA':
  test='·'.join(x for x in ['지역균형','논술'] if x in t)
  criterion=' / '.join(x for x in [(test+' 2합6') if test else '', '서류형 2합7' if '서류' in t else ''] if x) or '면접형 없음'
 else:criterion=minimum(u,n,t)
 sources=set()
 def pathway(label,count,key_label,group=''):
  rendered=[]
  texts=[]
  for year in ('2025','2026','2027'):
   key=(row[1],row[2],key_label,year)
   if key not in rates:
    rendered.append(f'<span class="rate unknown" data-year="{year}" aria-label="{year} 미확인"></span>')
    texts.append(f'{year} 미확인')
    continue
   kind,dept,places,apps,ratio,url=map(html.escape,rates[key])
   assert abs(int(apps.replace(',',''))/int(places)-float(ratio))<0.006
   sources.add(url)
   tip=f'{year}학년도 {dept} {kind} · 모집 {places}명 · 지원 {apps}명'
   texts.append(f'{year} {ratio}:1')
   rendered.append(f'<a class="rate" data-year="{year}" href="{url}" target="_blank" rel="noopener" title="{tip}" aria-label="{tip} 경쟁률 {ratio}대 1 원문">{ratio}:1 ↗</a>')
  badge=f'<span class="group">{group}</span>' if group else ''
  display_count='' if key_label.endswith('(분리 전)') else count+'명'
  line=f'<span class="path">{badge}<span>{label}</span><strong>{display_count}</strong>{"".join(rendered)}</span>'
  if not display_count:
   return line, f'{group} {label} ({" / ".join(texts)})'.strip()
  return line,f'{group} {label} {count}명 ({" / ".join(texts)})'.strip()
 early=[]
 for part in (t.split('·') if t else []):
  label,count,suffix=re.fullmatch(r'(.+?)(\d+)(.*)',part.strip()).groups()
  early.append(pathway(label.strip()+suffix,count,html.unescape(label.strip())))
 late=regular.get((row[1],row[2]),[])
 assert sum(int(count) for _,_,count in late)==int(b or 0)
 assert len({(g,k) for g,k,_ in late})==len(late)
 detail=[pathway(html.escape(k),count,f'정시 {group} {k}',group) for group,k,count in late]
 for prior in sorted({key for school,dept,key,year in rates if school==u and dept==n and key.endswith('(분리 전)')}):
  if prior.startswith('정시 '):
   _,group,display=prior.split(' ',2)
   assert any(gun==group for gun,_,_ in late)
   detail.append(pathway(display,'',prior,group))
  else:
   early.append(pathway(prior,'',prior))
 pathways=''.join(x for x,_ in early) or '<span class="pending">수시 미선발</span>'
 regular_html=''.join(x for x,_ in detail)
 missing='미선발' if '정시 미선발' in note else '공동 배정' if '정시' in note and '공동' in note.split('정시')[-1] else '인원 미확인'
 if not detail:regular_html='' if missing=='인원 미확인' else f'<span class="pending">{missing}</span>'
 export.append(row+[criterion,' | '.join(x for _,x in early),' | '.join(x for _,x in detail) or missing,' | '.join(sorted(sources))])
 share="" if additional and u!="서울과기대" else exam_share(u,n,late,note)
 field_attr=' data-stem="true"' if stem else ''
 if additional:field_attr+=f' data-region="{more_regions[tuple(row[1:3])]}"'
 a,b=(v+'명' if v else '' for v in (a,b))
 out.append(f'<tr{field_attr} data-school="{u}" data-group="{g}" data-alias="{alias}"><td>{campus_cell(u,g)}</td><td><strong>{n}</strong><br><small>{note}</small><br><small>{refs}</small>{share}</td><td>{criterion}</td><td>{a}</td><td>{b}</td><td>{total}</td><td>{pathways}</td><td class="regular">{regular_html}</td></tr>')
p.write_text(re.sub('<tbody>.*?</tbody>','<tbody>\n'+'\n'.join(out)+'\n</tbody>',page,flags=re.S))

with open('comparison.csv','w',encoding='utf-8-sig') as f:
 csv.writer(f).writerows([export[0]]+export[1:1+len(rows)-len(science)])
with open('science-comparison.csv','w',encoding='utf-8-sig') as f:
 csv.writer(f).writerows([export[0]]+export[-len(science):])
