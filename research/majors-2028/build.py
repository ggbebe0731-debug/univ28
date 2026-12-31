from pathlib import Path
import csv,html,re,os
os.chdir(Path(__file__).parent)
p=Path('index.html')
page=p.read_text()
with open('majors.csv',encoding='utf-8-sig') as f:
 head,*rows=csv.reader(f)
assert len({(r[1],r[2]) for r in rows})==len(rows)
with open('path-rates.csv',encoding='utf-8-sig') as f:
 records=list(csv.reader(f))[1:]
 rates={(u,n,label,year):values for u,n,label,year,*values in records}
 assert len(rates)==len(records)
assert {(u,n) for u,n,_,_ in rates} <= {(r[1],r[2]) for r in rows}
def minimum(u,n,t):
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

export=[head+['2028 수능최저 요약','전형별 2028 인원 및 과거 경쟁률','경쟁률 출처']]

out=[]
for row in rows:
 g,u,n,a,b,total,t,note,urls=map(html.escape,row)
 if total:assert int(a)+int(b)==int(total)
 links=urls.split(' | ')
 assert all(x.startswith('https://') or Path(x).is_file() for x in links)
 refs=' '.join(f'<a target="_blank" rel="noopener" href="{x}">표 {j+1} ↗</a>' for j,x in enumerate(links))
 alias=''
 if u in ('덕성여대','동덕여대'):alias='경영학과 경영학부 경영학전공 '+u.replace('여대','여자대학교')
 if u=='덕성여대':alias+=' 국제통상학전공 심리학전공 국어국문학전공 일어일문학전공 영어영문학전공 중어중문학전공 스페인어전공'
 if re.search('일어|일본',n):alias='일본어 일본어과 일어 일문'
 elif re.search('국어국문|한국어문|한국언어',n):alias='국문학과 국어국문 한국어'
 elif '경제학' in n:alias='경제학과'
 criterion=minimum(u,n,t)
 parts=[]
 summaries=[]
 sources=set()
 for part in t.split('·'):
  label,count,suffix=re.fullmatch(r'(.+?)(\d+)(.*)',part.strip()).groups()
  label=label.strip()
  rendered=[]
  texts=[]
  for year in ('2026','2027'):
   key=(u,n,label,year)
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
  parts.append(f'<span class="path"><span>{label}{suffix}</span><strong>{count}명</strong>{"".join(rendered)}</span>')
  summaries.append(f'{label} {count}명 ({" / ".join(texts)})')
 pathways=''.join(parts)
 export.append(row+[criterion,' | '.join(summaries),' | '.join(sorted(sources))])
 out.append(f'<tr data-group="{g}" data-alias="{alias}"><td>{u}<br><small>{g.replace(" / ","<br>")}</small></td><td><strong>{n}</strong><br><small>{note}</small><br><small>{refs}</small></td><td>{a or "—"}</td><td>{b or "—"}</td><td>{total or "—"}</td><td>{pathways}</td><td>{criterion}</td></tr>')
p.write_text(re.sub('<tbody>.*?</tbody>','<tbody>\n'+'\n'.join(out)+'\n</tbody>',page,flags=re.S))

with open('comparison.csv','w',encoding='utf-8-sig') as f:
 csv.writer(f).writerows(export)
