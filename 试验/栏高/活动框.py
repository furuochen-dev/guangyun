"""从项目根目录执行。仅测试字框分配和圈心位置，不改动排印。"""
from 伸缩 import rows, pages, TOKEN, lanes_for, D
from statistics import mean,median,quantiles
from collections import Counter

def boxes(row,mode='固定',lo=1.1,hi=float('inf')):
    t,k,b,s,c,end,*_=row
    # 韵末按自然高度留空，超高才参与压缩。
    if end and s+b*1.4+c*.35<=27:
        return 1.4,1,.35
    assert s>0
    def circle(h):
        if mode=='随框':return h/4
        if mode=='限幅':return min(.4,max(.32,h/4))
        return .35
    if not b:h=1.4
    elif mode=='固定':h=(27-s-.35*c)/b
    else:
        h=(27-s)/(b+c/4)
        h=(27-s-circle(h)*c)/b
    h=min(hi,max(lo,h))
    w=circle(h)
    return h,(27-h*b-w*c)/s,w

def points():
    index={(r[0],r[1]):r for r in rows if not r[5]}
    for line in (D/'圈位.tsv').read_text().splitlines()[1:]:
        t,k,ch,y,height,*_=line.split()
        row=index.get((t,int(k)))
        if not row:continue
        text=pages[t][int(k)-1]
        b=s=c=0
        matches=[]
        for m in TOKEN.finditer(text):
            r,l,g=m.groups()
            if g=='○':
                if text[m.end():m.end()+1]==ch:matches.append((b,s,c+.5))
                c+=1
            elif g:b+=1
            else:s+=max(map(len,lanes_for(r,l)))
        if len(matches)==1:yield row,matches[0],float(y),int(height)

if __name__=='__main__':
    pts=list(points())
    print('可匹配历史圈心',len(pts))
    for low in (1,1.1,1.2):
        for mode in ('固定','随框','限幅'):
            def get(r):return boxes(r,mode,low)
            errs=[abs(sum(v*w for v,w in zip(get(r),p))/27-y)*height for r,p,y,height in pts]
            cat=Counter()
            for r in rows:
                b,s,c=get(r)
                length=sum(v*w for v,w in zip(r[2:5],(b,s,c)))
                assert min(b,s,c)>0 and length<=27.000001
                if r[5]:continue
                assert abs(length-27)<1e-6
                cat['不动' if abs(s-1)<1e-8 else '压缩' if s<1 else '放宽']+=1
            print(low,mode,cat,'圈心绝对误差px 均值/中位/P90',*(round(x,2) for x in (mean(errs),median(errs),quantiles(errs,n=10)[8])))
    print('韵末需要压缩',sum(r[5] and r[2]*1.4+r[3]+r[4]*.35>27.000001 for r in rows))
    print('小字间距范围',min(boxes(r)[1] for r in rows),max(boxes(r)[1] for r in rows))
    print('超10%',sum(abs(boxes(r)[1]-1)>.100001 for r in rows))
