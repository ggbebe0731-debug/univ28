import csv,json,re,html
from pathlib import Path
from collections import defaultdict
base=Path(__file__).resolve().parent
data=base.parents[1]/'data'
source='https://www.adiga.kr/cmm/com/file/fileDown.do?fileId=00000000000000272226&fileSn=1'
def load(name):
    rows=defaultdict(list)
    with (base/(name+'.csv')).open(encoding='utf-8-sig') as f:
        reader=csv.reader(f)
        next(reader)
        for key,*row in reader: rows[key].append(row)
    return rows
early,regular=load('수시'),load('정시수능')
regions=json.loads((data/'regions.json').read_text())
def esc(s):return html.escape(str(s))
def table(title,heads,rows):
    if not rows:return ''
    return '<h3>'+title+'</h3><div><table><thead><tr>'+''.join('<th>'+s+'</th>' for s in heads.split())+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
blocks=[]
seen=set()
for reg,info in regions.items():
    for f in sorted((data/reg).glob('*.json')):
        obj=json.loads(f.read_text())
        k=obj['key']
        a,b=early.get(k,[]),regular.get(k,[])
        if not (a or b):continue
        assert k not in seen
        seen.add(k)
        orig=obj.get('detail') or {}
        d={x:orig[x] for x in ('fullName','location') if orig.get(x)}
        d['badges']=[reg]
        pages=sorted({r[1] for r in a+b},key=lambda x:int(x.split('–')[0]))
        d['review']=dict(status='pending',type='2028학년도 대입정보 119',source=source,pages=', '.join(pages),note='일부 전형만 수록. 대학별 시행계획 대조 전')
        sr=[];mr=[];jr=[]
        for campus,page,typ,name,track,method,count,req in a:
            label=' · '.join(x for x in [campus if campus!=k else '',name,track] if x)
            typ='종합' if typ=='학종' else typ
            row=dict(type=typ,name=label,method=method)
            if re.fullmatch('[0-9,]+',count):row['count']=int(count.replace(',',''))
            else:row['method']+=' (모집 '+count+')'
            if req not in ('','미확인'):
                no=req in ('×','없음','미적용')
                partial=req.startswith(('×','△')) or '제외' in req or '없음' in req
                row['minReq']='—' if no else '△' if partial else '●'
                if not no and req not in ('○','있음'):
                    criteria=dict(name=name,req=req)
                    group=' · '.join(x for x in [campus if campus!=k else '',track] if x)
                    if group:criteria['track']=group
                    d.setdefault('minScore',[]).append(criteria)
                    mr.append([name,group,req,page])
            d.setdefault('susi',[]).append(row)
            sr.append([typ,label,count,method,req if req!='미확인' else '',page])
        notes=[]
        for campus,page,*nums in b:
            fields='인문 자연 예체능 공통'.split()
            for off in (0,5):
                assert sum(int(x.replace('-','0')) for x in nums[off:off+4])==int(nums[off+4])
            detail=', '.join(t+' '+n+'명' for t,n in zip(fields,nums) if n!='-')
            notes.append(f'{campus} 수능전형 {nums[4]}명'+(f' ({detail})' if detail else ''))
            if nums[4]!=nums[9]:
                d.setdefault('changes',[]).append({'title':campus+' 정시 수능전형 모집인원','from':nums[9]+'명','to':nums[4]+'명'})
            jr.append([campus,*nums[:5],nums[9],page])
        if notes:d['jeongsiNote']='. '.join(notes)+'.'
        path=base/'drafts'/reg/f.name
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps(dict(key=k,detail=d),ensure_ascii=False,indent=2)+'\n')
        title=esc(k+' '+d.get('fullName','')+' '+info['name']+' '+' '.join(r[0] for r in a+b))
        blocks.append(f'<details data-name="{title}"><summary>{esc(k)} <small>{esc(info["name"])}　 PDF {", ".join(pages)}쪽</small></summary>'+
        table('수시','유형 전형·모집단위 인원 전형방법 수능최저 PDF쪽',sr)+table('수능최저 세부 기준·예외','전형 모집단위·캠퍼스 원문 PDF쪽',mr)+table('정시 수능전형 모집인원','대학 인문 자연 예체능 공통 2028합계 2027합계 PDF쪽',jr)+
        f'<p><a href="{esc(path.relative_to(base))}">JSON 초안</a></p></details>')
assert seen==early.keys()|regular.keys()
(base/'index.html').write_text('''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>2028 대입정보 검토</title>
<style>body{max-width:1080px;margin:40px auto;padding:0 16px;font:16px/1.6 system-ui;color:#18332f;background:#f5f8f7}h1{letter-spacing:-1px}small{color:#536864;font-weight:400}input,details{border:1px solid #cadbd6;background:white;border-radius:10px;padding:14px;margin:8px 0}summary{cursor:pointer;font-weight:700}input{font:inherit;width:min(80%,420px)}div{overflow:auto}table{border-collapse:collapse;width:100%;font-size:14px;min-width:650px}td,th{text-align:left;padding:10px;border-bottom:1px solid #dae5df}th{white-space:nowrap;background:#e5f3eb}a,h3{color:#07654a}summary small{margin-left:12px}</style>
<h1>2028 대학별 전형 검토</h1><p>대입정보 119 · 2026년 5월 7일 기준 · 대학 입학처 대조 전</p>
<p>일부 전형만 수록했습니다. 빈칸은 자료 미확인입니다. 정시 합계는 수능전형에 한합니다. 학종 ○ 적용 · × 미적용 · △ 일부 적용 또는 별도 확인</p>
<input type="search" aria-label="대학명 또는 권역" placeholder="대학명 또는 권역 검색"> <span></span> <a href="'''+esc(source)+'''">원문 PDF</a>'''+''.join(blocks)+'''<script>
const q=document.querySelector('input'),items=[...document.querySelectorAll('details')];
function filter(){let n=0;for(const el of items){el.hidden=!el.dataset.name.toLowerCase().includes(q.value.trim().toLowerCase());if(!el.hidden)n++}document.querySelector('span').textContent=n+'곳 · '}
q.oninput=filter;filter()</script></html>''')
print(len(seen))
