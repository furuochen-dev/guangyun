"""检查覆盖、栏数、连续参考文本、韵目位置，生成可回查的记录。"""
import re
from collections import Counter
from pathlib import Path
from 校验.参考正文 import num, source
from 录文格式 import read_gy,read_book
from 构建 import page,layout,MARK,unpoint
start={'073R':6,'131L':9,'192R':1,'252R':8}
def plain(line):
    return re.sub(r'[][|○　#%]','',re.sub(MARK,'□',unpoint(line)))
tags={row.split()[0] for row in Path('书影裁切.tsv').read_text().splitlines()[1:]}
assert tags=={row.split()[0] for row in Path('书影版框.tsv').read_text().splitlines()[1:]}
files={p.stem:p for folder in ('初排','录文') for p in Path(folder).glob('*.gy')}
assert tags==set(files),(tags-set(files),set(files)-tags)
expected=set()
for first,last in [(4,65),(72,123),(130,183),(190,244),(251,304)]:
    for i in range(first,last+1):
        if i!=first and i!=10:expected.add(f'{i:03}R')
        if i!=last:expected.add(f'{i:03}L')
assert tags==expected and len(files)==543,tags^expected
index=[l.split() for l in Path('韵目.tsv').read_text().splitlines()]
assert len(index)==206 and len(set((v,n) for v,n,t in index))==206
book=read_book(files)
rows=[];texts={};uncertain=[]
for t in sorted(tags,key=lambda x:(x[:3],x[-1]=='L')):
    p=files[t]
    page(p,leaf=book[t])
    lines=list(map(unpoint,book[t].lines))
    assert any(lines),t
    texts[t]=lines
    heights=[layout(l)[0] for l in lines]
    rows.append((t,len(plain(''.join(lines))),sum(l.count('○') for l in lines),max(heights)))
    for k,l in enumerate(lines,1):
        if '{' in l:uncertain.append((t,k,'摹字待定','、'.join(re.findall(MARK,l))))
        if '□' in l:uncertain.append((t,k,'疑字',str(l.count('□'))))
for v,n,t in index:
    assert t in files
    if n=='一東':n='東'
    assert any(plain(l).startswith(n.replace('魂','䰟')) for l in texts[t]),(v,n,t)
# 邻栏证据来自底本，先逐栏核对本轮补文，再还原十一校的书影读法。
from 校次 import LATEST,changes,restore
for t,k in set().union(*(changes(n) for n in range(12,LATEST+1))):
    texts[t][k-1]=restore(t,k,texts[t][k-1],11)
neighbor_dir=Path('校验/邻栏')
neighbor_reviews=set()
original=[tuple(row.split()[:2]) for row in (neighbor_dir/'原提示.tsv').read_text().splitlines()]
for row in (neighbor_dir/'裁定.tsv').read_text().splitlines()[1:]:
    number,t,k,tail,head=row.split('\t')
    assert original[int(number)-1]==(t,k) and (t,k) not in neighbor_reviews,row
    left,right=texts[t][int(k)-1:int(k)+1]
    assert plain(left).endswith(tail) and plain(right).startswith(head),(row,left,right)
    neighbor_reviews.add((t,k))
assert len(neighbor_reviews)==len(original) and neighbor_reviews==set(original)
# 按校记还原参考本文字，再查重漏。保留排印稿的实际字数。
corrections=changes(2)
for key in set().union(*(changes(n) for n in range(3,12))):
    tag,k=key
    texts[tag][k-1]=restore(tag,k,read_gy(files[tag])[k],2)
for row in Path('校验/十二校.tsv').read_text().splitlines()[1:]:
    t,k,_,_,note=row.split('\t')
    uncertain.append((t,k,'他本拟补' if (t,k) in [('123R','5'),('304R','1')] else '据他本补',note))
for row in Path('校验/存疑.tsv').read_text().splitlines()[1:]:
    t,k,kind,note=row.split('\t')
    assert t in files and 1<=int(k)<=10
    uncertain.append((t,k,kind,note))
for (tag,k),(old,new) in corrections.items():
    assert texts[tag][k-1]==new,(tag,k,new)
    texts[tag][k-1]=old
for entry in Path('校验/据影校字.tsv').read_text().splitlines():
    tag,colnum,old,new=entry.split('\t')
    j=int(colnum)-1
    assert texts[tag][j].count(new)==1,(tag,colnum,new)
    texts[tag][j]=texts[tag][j].replace(new,old)
# 逐一验证页界校记，使用实际排印文字，与还原后的参考正文分开。
page_reviews={}
for row in Path('校验/页界/裁定.tsv').read_text().splitlines()[1:]:
    t,u,tail,head,decision,note=row.split('\t')
    assert t not in page_reviews and decision in ('保留','移页','校字','存疑','字头待核'),row
    page_reviews[t]=(u,tail,head,decision,note)
status=Counter()
for v in range(1,6):
    volume=Path('校验','卷'+num(v))
    parts=[]
    table=[l.split() for l in (volume/'分页.txt').read_text().splitlines()]
    for i,(tag,*_) in enumerate(table):
        lines=texts[tag][start.get(tag,0):]
        if tag in ('065R','183R','244R','301R'):lines=lines[:{'065R':5,'183R':2,'244R':7,'301R':6}[tag]]
        parts.extend(lines)
    ref=source(v)
    if v==4:
        old=ref[27050:27117]
        assert old.startswith('切虥') and old.endswith('牛馬病')
        ref=ref[:27050]+'切羼羊相閒也㬄赤也丑晏切二㾺牛馬病'+ref[27117:]
    if v==1: ref=ref[:-4]+'𡎻門聚' if ref.endswith('𡎻𡎻門聚') else ref
    assert plain(''.join(parts))==ref,(v,len(plain(''.join(parts))),len(ref))
    for line in (volume/'栏界.tsv').read_text().splitlines():
        t,k,a,b,w,h,s,state=line.split()
        if state=='邻栏短串' and (t,k) in neighbor_reviews:
            state='邻栏已核'
        if k!='10':status[state]+=1
        if '异常' in state or state in ('待核','邻栏短串'):
            uncertain.append((t,k,state,h+' → '+s))
    for row,nxt in zip(table,table[1:]):
        t=row[0]
        if t in page_reviews:
            u,tail,head,decision,note=page_reviews.pop(t)
            assert u==nxt[0],(t,u,nxt[0])
            last=plain(read_gy(files[t])[10])
            first=plain(read_gy(files[u])[1])
            assert last.endswith(tail) and first.startswith(head),(t,u,last,first,tail,head)
            if decision=='存疑':uncertain.append((t,10,'页末残字',note))
            if decision=='字头待核':uncertain.append((u,1,decision,note))
        elif int(row[4])<6:uncertain.append((t,10,'页界弱匹配',' '.join(row[5:])))
assert not page_reviews,page_reviews
print('半叶',len(rows),'字位',sum(r[1] for r in rows),'圈号',sum(r[2] for r in rows),'韵目',len(index))
print('内部换栏',sum(status.values()),dict(status),'复核清单',Counter(r[2] for r in uncertain))
print('最高格数',sorted(rows,key=lambda r:-r[3])[:5])
Path('待核.tsv').write_text('半叶\t右起栏\t原因\t记录\n'+''.join('\t'.join(map(str,r))+'\n' for r in sorted(uncertain,key=lambda r:(r[0][:3],r[0][-1]=='L',int(r[1])))))
