from pathlib import Path
import csv,json,re,unicodedata,html,os
from collections import defaultdict,Counter
from difflib import SequenceMatcher
os.chdir(Path(__file__).parent)
root=Path('../../../data')
def read(name):
 out=defaultdict(list)
 for prefix in ('../','추가16-'):
  with open(prefix+name+'.csv',encoding='utf-8-sig') as f:
   for k,*x in list(csv.reader(f))[1:]:out[k].append(x)
 return out
def save(name,head,rows):
 with open(name+'.csv','w',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(head);w.writerows(rows)
def norm(s):
 return re.sub('전형$','',re.sub('[^가-힣a-zA-Z0-9]','',unicodedata.normalize('NFKC',s))).lower()
A,B=read('수시'),read('정시수능')
head='대학 권역 기존상태 판정 유형 기존전형 어디가전형 원문캠퍼스 모집단위 기존인원 어디가인원 차이 최저판정 기존최저 어디가최저 전형방법판정 기존방법 어디가방법 PDF쪽'.split()
rows=[];reg=[];summary=[];criteria=[]
for region,info in json.loads((root/'regions.json').read_text()).items():
 for f in sorted((root/region).glob('*.json')):
  o=json.loads(f.read_text());k=o['key'];d=o.get('detail',{});a=A.get(k,[]);s=d.get('susi',[])
  if k not in A and k not in B and k!='육군사관학교':continue
  # Compare against the pre-import baseline, not the same source twice.
  if 'previousAdmissions' in d:
   s=d['previousAdmissions']['susi']
   d={**d,**d['previousAdmissions']}
   d.pop('adiga',None)
  imported=d.get('adiga',{}).get('susi')
  tag='2028 표시' if 'new2028' in d.get('badges',[]) and 'previousAdmissions' not in d else '어디가 이관' if imported else '기존'
  pre=[k,info['name'],tag]
  start=len(rows)
  for x in d.get('minScore',[]):
   criteria.append([k,'어디가 이관' if d.get('adiga') else '기존',*[x.get(z,'') for z in 'name track 국 수 영 탐 req note'.split()]])
  def left(x):return x['type'],norm(x['name'])
  def right(y):return ('종합' if y[2]=='학종' else y[2]),norm(y[3])
  L=Counter(map(left,s));R=Counter(map(right,a))
  pairs={};used=set()
  if imported:
   assert len(s)==len(a)
   pairs={i:(i,'이관 제외') for i in range(len(a))};used=set(pairs)
  else:
   for i,x in enumerate(s):
    t=left(x)
    if L[t]==R[t]==1 and t[1]:
     j=next(j for j,y in enumerate(a) if right(y)==t)
     pairs[i]=(j,'대조');used.add(j)
   opts=[]
   for i,x in enumerate(s):
    if i in pairs:continue
    t,n=left(x)
    for j,y in enumerate(a):
     u,m=right(y)
     if j in used or u!=t or not m or not n:continue
     score=SequenceMatcher(None,n,m).ratio()
     if score>=.55 or (min(len(n),len(m))>=3 and (n in m or m in n)):opts.append((score,i,j))
   for score,i,j in sorted(opts,reverse=True):
    if i not in pairs and j not in used:
     pairs[i]=(j,'명칭·범위 확인');used.add(j)
  def add(x,y,status):
   c,p,t,n,g,h,num,req=y or ['']*8
   old=x.get('count','');flag=x.get('minReq','');method=x.get('method','')
   diff=minimum=how=''
   if status=='대조':
    if not num.replace(',','').isdigit() or not str(old).isdigit():status='인원 조건 확인'
    else:
     delta=int(num.replace(',',''))-int(old)
     status='인원 차이' if delta else '인원 일치'
     diff=f'{delta:+d}' if delta else '0'
    simple=req in ('×','없음','미적용','○','있음') or (t=='교과' and not any(z in req for z in [':','없음','제외','미적용','미확인','적용','△']))
    minimum=('적용 일치' if (flag=='●')==(req not in ('×','없음','미적용')) else '적용 차이') if simple and flag in ('●','—') else '조건 확인'
    how='표기 일치' if re.sub(r'\s','',method)==re.sub(r'\s','',h) else '표기 다름'
   rows.append(pre+[status,x.get('type',t),x.get('name',''),n,c,g,old,num,diff,minimum,flag,req,how,method,h,p])
  for i,x in enumerate(s):
   if i in pairs:
    j,status=pairs[i];add(x,a[j],status)
   else:add(x,None,'추출 범위 밖' if x['type'] not in ('종합','교과') else '기존만 매칭 안 됨')
  for j,y in enumerate(a):
   if j not in used:add({},y,'어디가만 매칭 안 됨')
  total=d.get('total',{})
  for y in B[k] or [['']*12]:
   c,p,*v=y
   reg.append(pre+[total.get('정시',total.get('jeongsi','')),c,*v[:5],v[9],p])
  part=rows[start:];cnt=Counter(r[3] for r in part)
  summary.append(pre+[len(s),len(a),cnt['인원 일치'],cnt['인원 차이'],sum(r[12]=='적용 차이' for r in part),cnt['명칭·범위 확인'],cnt['이관 제외'],len(B[k])])
print(len(summary),sum(bool(r[5]) for r in rows),sum(bool(r[6]) for r in rows),[r[:8] for r in rows if not r[6] and r[7]][:5])
assert len(summary)==116 and sum(bool(r[5]) for r in rows)==396 and sum(bool(r[6]) for r in rows)==609
save('수시대조',head,rows)
save('대학별','대학 권역 기존상태 기존수시행 어디가수시행 인원일치 인원차이 최저적용차이 후보 이관제외 정시자료행'.split(),summary)
save('정시참고','대학 권역 기존상태 기존정시전체 원문캠퍼스 인문 자연 예체능 공통 2028수능전형 2027수능전형 PDF쪽'.split(),reg)
save('최저세부','대학 출처 전형 계열 국 수 영 탐 기준 비고'.split(),criteria)
print(Counter(r[3] for r in rows),Counter(r[12] for r in rows),Counter(r[15] for r in rows))
print(len(set(r[0] for r in rows if r[3]=='인원 차이')),len(set(r[0] for r in rows if r[12]=='적용 차이')))
print([(r[0],r[5],r[9:12]) for r in rows if r[3]=='인원 차이'][:8])
tabs=[('수시대조',head,rows),('대학별',None,summary),('정시참고',None,reg),('최저세부',None,criteria)]
def render(name,h,data):
 if not h:
  with open(name+'.csv',encoding='utf-8-sig') as f:h=next(csv.reader(f))
 order=list(range(len(h)))
 if name=='수시대조':order=[0,3,4,5,6,9,10,11,12,13,14,16,17,15,7,8,18,1,2]
 def row(r,tag):
  return '<tr>'+''.join('<'+tag+'>'+html.escape(str(r[i]))+'</'+tag+'>' for i in order)+'</tr>'
 return '<table hidden><thead>'+row(h,'th')+'</thead><tbody>'+''.join(row(r,'td') for r in data)+'</tbody></table>'
page=Path('template.html').read_text().replace('<!--tables-->',''.join(render(*t) for t in tabs))
Path('index.html').write_text(page)
