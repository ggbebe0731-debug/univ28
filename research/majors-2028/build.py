from pathlib import Path
import csv,html,re,os
os.chdir(Path(__file__).parent)
p=Path('index.html')
page=p.read_text()
with open('majors.csv',encoding='utf-8-sig') as f:
 head,*rows=csv.reader(f)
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

regular={}
with open('regular.csv',encoding='utf-8-sig') as f:
 for school,dept,group,kind,count in list(csv.reader(f))[1:]:
  check_track(kind)
  assert group in ('가군','나군','다군') and (int(count)>0 or (count=='0' and kind=='수시 이월'))
  regular.setdefault((school,dept),[]).append((group,kind,count))
assert set(regular)=={(r[1],r[2]) for r in rows if r[4]}
assert {(u,n,label) for u,n,label,y in rates if label.startswith('정시 ') and not label.endswith('(분리 전)')} <= {
 (u,n,f'정시 {group} {kind}') for (u,n),paths in regular.items() for group,kind,count in paths}
export=[head+['2028 수능최저 요약','수시 전형별 2028 인원 및 과거 경쟁률','정시 군·전형별 2028 인원 및 과거 경쟁률','경쟁률 출처']]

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
  a+='<small>주요 전형 소계</small>'
  if '경영' in n:alias+=' 경영학과 경영학부'
 criterion=minimum(u,n,t)
 sources=set()
 def pathway(label,count,key_label,group=''):
  rendered=[]
  texts=[]
  for year in ('2026','2027'):
   key=(row[1],row[2],key_label,year)
   if key not in rates:
    rendered.append(f'<span class="rate unknown" data-year="{year}" aria-label="{year} 미확인">—</span>')
    texts.append(f'{year} 미확인')
    continue
   kind,dept,places,apps,ratio,url=map(html.escape,rates[key])
   assert abs(int(apps.replace(',',''))/int(places)-float(ratio))<0.006
   sources.add(url)
   tip=f'{year}학년도 {dept} {kind} · 모집 {places}명 · 지원 {apps}명'
   texts.append(f'{year} {ratio}:1')
   rendered.append(f'<a class="rate" data-year="{year}" href="{url}" target="_blank" rel="noopener" title="{tip}" aria-label="{tip} 경쟁률 {ratio}대 1 원문">{ratio}:1 ↗</a>')
  badge=f'<span class="group">{group}</span>' if group else ''
  display_count='—' if key_label.endswith('(분리 전)') else count+'명'
  line=f'<span class="path">{badge}<span>{label}</span><strong>{display_count}</strong>{"".join(rendered)}</span>'
  if display_count=='—':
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
 if not detail:regular_html=f'<span class="pending">{missing}</span>'
 export.append(row+[criterion,' | '.join(x for _,x in early),' | '.join(x for _,x in detail) or missing,' | '.join(sorted(sources))])
 out.append(f'<tr data-school="{u}" data-group="{g}" data-alias="{alias}"><td>{u}<br><small>{g.replace(" / ","<br>")}</small></td><td><strong>{n}</strong><br><small>{note}</small><br><small>{refs}</small></td><td>{a or "—"}</td><td>{b or "—"}</td><td>{total or "—"}</td><td>{pathways}</td><td>{criterion}</td><td class="regular">{regular_html}</td></tr>')
p.write_text(re.sub('<tbody>.*?</tbody>','<tbody>\n'+'\n'.join(out)+'\n</tbody>',page,flags=re.S))

with open('comparison.csv','w',encoding='utf-8-sig') as f:
 csv.writer(f).writerows(export)
