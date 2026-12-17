"""从当前 .gy 按栏重算。根目录运行，统计时不修改排印本。"""
from 统计 import D,body,ends,pages,H,starts
from 构建 import TOKEN,lanes_for
import math,statistics as st
import json
rows=[]
for t,k in body:
    line=pages[t][k-1]
    b=s=c=0
    for m in TOKEN.finditer(line):
        r,l,g=m.groups()
        if g=='○':c+=1
        elif g:b+=1
        else:s+=max(map(len,lanes_for(r,l)))
    assert s+2*b+int(line.endswith('○'))==H[t][k-1]
    rows.append([t,k,b,s,c,int((t,k) in ends),int((t,k) in starts),int(line.endswith('○'))])
assert len(rows)==5121 and sum(x[5] for x in rows)==206
def stats(b,c,group):
    L=[v[3]+b*v[2]+(c*v[4] if c!=None else v[7]) for v in group]
    a=st.mean(L);g=st.geometric_mean(L)
    def rms(m):return math.sqrt(st.mean(math.log(m/x)**2 for x in L))*100
    return [a,g,st.pstdev(L),rms(a),rms(g),100*st.quantiles([abs(g/x-1) for x in L],n=10,method='inclusive')[8],100*sum(abs(g/x-1)<=.05 for x in L)/len(L)]
if __name__=='__main__':
    main=[x for x in rows if not x[5]]
    out=['范围\t栏数\t大字\t圈\t算术均值\t几何均值\t标准差\t算术基准对数均方根×100\t几何基准对数均方根×100\t伸缩幅度P90(%)\t伸缩不超5%比例']
    for name,group in [('非韵末',main),('全部正文',rows),('去韵首尾',[x for x in main if not x[6]])]:
        for b,c in [(2,None)]+[(b,c) for b in (2,1.5,1.36) for c in (0,.5,1)]+[(1.36,.35)]:
            out.append('\t'.join([name,str(len(group)),str(b),'仅栏底占1' if c is None else str(c)]+[f'{x:.5f}' for x in stats(b,c,group)]))
    (D/'伸缩.tsv').write_text('\n'.join(out)+'\n')
    print('\n'.join(out[:16]))
    if (D/'伸缩模板.html').exists():
        (D/'伸缩试算.html').write_text((D/'伸缩模板.html').read_text().replace('/*DATA*/',json.dumps(rows,separators=(',',':'))))

def fit(group):
    """最小化 log(栏高) 的方差。每轮对中心化的对数栏高做线性近似。"""
    b,c=1.5,.5
    for _ in range(15):
        h=[s+b*u+c*v for _,_,u,s,v,*_ in group]
        x=[r[2]/l for r,l in zip(group,h)]
        y=[r[4]/l for r,l in zip(group,h)]
        z=list(map(math.log,h))
        def centered(a):
            m=st.fmean(a)
            return [i-m for i in a]
        x,y,z=map(centered,(x,y,z))
        def dot(a,d):return sum(i*j for i,j in zip(a,d))
        xx,yy,xy,xz,yz=dot(x,x),dot(y,y),dot(x,y),dot(x,z),dot(y,z)
        det=xx*yy-xy*xy
        b-=(yy*xz-xy*yz)/det
        c-=(xx*yz-xy*xz)/det
    return b,c

if __name__=='__main__':
    for label,group in [('非韵末',main),('奇数页',[r for r in main if int(r[0][:3])%2]),('偶数页',[r for r in main if not int(r[0][:3])%2])]:
        b,c=fit(group)
        print(label,len(group),b,c,stats(b,c,group))
    print(stats(1.4,.35,main))
