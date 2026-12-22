from pathlib import Path as P
from collections import Counter,defaultdict
import sys,re,statistics as st
sys.path.insert(0,'.')
from 录文格式 import read_gy
from 构建 import layout,MARK
D=P('试验/栏高')
f={p.stem:p for d in ('初排','录文') for p in P(d).glob('*.gy')}
pages={t:read_gy(p)[1:] for t,p in f.items()}
def plain(s):return re.sub(r'[][○|%#　]','',re.sub(MARK,'□',s))
H={t:[layout(l)[0] for l in page] for t,page in pages.items()}
B={t:max(27,*h) for t,h in H.items()}
every=[(t,k) for t in pages for k in range(1,11)]
body=[];ends=set()
for v in '一二三四五':
 tags=[l.split()[0] for l in P('校验/卷'+v+'/分页.txt').read_text().splitlines()]
 if v=='一':tags=[f'{i:03}{side}' for i in range(11,17) for side in 'RL']+tags
 body.extend((t,k) for t in tags for k in range(1,1+{'065R':5,'183R':2,'244R':7,'301R':6}.get(t,10)) if not pages[t][k-1].startswith('%'))
 ends.add(body[-1])
starts=set()
for r in P('韵目.tsv').read_text().splitlines():
 v,title,t=r.split()
 title='東' if title=='一東' else title.replace('魂','䰟')
 opts=[k for k,l in enumerate(pages[t],1) if plain(l).startswith(title) and (t,k) in body]
 assert len(opts)==1,(r,opts)
 starts.add((t,opts[0]))
for j,a in enumerate(body):
 if j and a in starts:ends.add(body[j-1])
assert len(ends)==206 and len(body)==len(set(body))
regular=[i for i in body if i not in ends]
def gap(i):return B[i[0]]-H[i[0]][i[1]-1]
def circles(i):return pages[i[0]][i[1]-1].count('○')
def stats(name,L):
 a=[gap(i) for i in L];n=len(a)
 print(name,n,'齐',a.count(0),'差',n-a.count(0),'比例',round(a.count(0)/n*100,2),'空格',Counter(a).most_common(8))
if __name__=='__main__':
 for n,L in [('全部',every),('非空',[i for i in every if H[i[0]][i[1]-1]]),('正文',body),('韵末',ends),('非韵末正文',regular)]:stats(n,L)
 for c in range(5):stats(str(c),[i for i in regular if min(circles(i),4)==c])
 print('面',len(H),sum(min(h)==B[t] for t,h in H.items()))
 print('纯正文十栏面/十栏齐底',sum(n==10 for n in Counter(t for t,k in body).values()),sum(n==10 and min(H[t])==B[t] for t,n in Counter(t for t,k in body).items()))
 def dist(a):
    print(len(a),round(st.mean(a),4),round(st.pvariance(a),4),round(st.pstdev(a),4),[round(x,4) for x in st.quantiles(a,n=10)])
 circled=[i for i in regular if circles(i)]
 print('按圈分余格');dist([gap(i)/circles(i) for i in circled])
 print('一圈');dist([gap(i) for i in regular if circles(i)==1])
 print('每栏同比例放大');dist([B[t]/H[t][k-1]-1 for t,k in regular])
 print('剩余格数',sorted(Counter(gap(i) for i in regular).items()))
 print('需增高超过10%',sum(10*gap(i)>H[i[0]][i[1]-1] for i in regular))
 print('有圈且缺格');dist([gap(i)/circles(i) for i in circled if gap(i)])
 print('大于半格',sum(gap(i)>.5*circles(i) for i in circled))
 def row(i):
    t,k=i;line=pages[t][k-1];n=H[t][k-1];c=circles(i)
    b=layout(line)[1].count('<b ')
    return (t,k,'韵末' if i in ends else '正文',b,n-2*b,c,n,B[t],gap(i),round(gap(i)/c,4) if c else '-',round(B[t]/n-1,5))
 (D/'栏高.tsv').write_text('半叶\t右起栏\t类型\t大字\t割注格\t圈数\t已用格\t半叶格高\t余格\t平均每圈需加格\t整栏需增高比例\n'+''.join('\t'.join(map(str,row(i)))+'\n' for i in body))
