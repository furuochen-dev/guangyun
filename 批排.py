from pathlib import Path
import re,sys,bisect
import numpy as np
def num(i):
 d='〇一二三四五六七八九'
 if i<10:return d[i]
 if i>=100:return d[i//100]+'百'+('〇' if 0<i%100<10 else '')+(num(i%100) if i%100 else '')
 return (d[i//10] if i>=20 else '')+'十'+(d[i%10] if i%10 else '')
def source(v):
 chars=[];heads=[];marks=[];titles={}
 n=0;k=0
 for line in Path('基础文本/韵典.txt').read_text().splitlines():
    if line.startswith('#'):
        if line[1] in '東先董送屋':k+=1;n=0
        n+=1
        if k!=v or v==1 and n<3:continue
        titles[len(chars)]=num(n)+line[1]
        for c in num(n):chars.append(c);heads.append(True);marks.append(False)
        first=True
    elif k==v and (v>1 or n>=3):
        line=re.sub(r'^(?:[a-zA-Z0-9_$@]{3}..)+','',line)
        while re.search('（[^（）]*）',line):line=re.sub('（[^（）]*）','',line)
        for i,item in enumerate(line.split('|')):
            item=re.sub('[a-z]','',item)
            for j,c in enumerate(item):
                chars.append(c);heads.append(j==0);marks.append(i==j==0 and (not first or v!=1 or n not in (3,4,5,7)))
        first=False
 return ''.join(chars),heads,marks,titles
def render(a,b):
 out=''
 for i in range(a,b):
    if H[i]:out+=('○' if M[i] else '')+S[i]
    elif out.endswith(']'):out=out[:-1]+S[i]+']'
    else:out+='['+S[i]+']'
 return out
def pages():
 data=[l.split() for f in sorted(D.glob('识读/A*.txt')) for l in f.read_text().splitlines() if l.strip()]
 tags=[a for a,b,c in data]
 u=np.array(list(S))
 first,avg={1:(520,535),2:(225,545),3:(48,505),4:(475,548),5:(255,554)}[V]
 prev={0:(0,[])}
 for i,(_,st,en) in enumerate(data[:-1]):
    nxt=data[i+1][1]
    score=np.zeros(len(S)+1)
    for j,c in enumerate(en+nxt,-len(en)):
        if c in '□?':continue
        if j<0:score[-j:]+=(u[:len(score)+j]==c)
        else:score[:len(S)-j]+=(u[j:]==c)
    d={}
    for a,(cost,path) in prev.items():
        lo,hi=np.searchsorted(W,[W[a]+(5 if i==0 else 285),W[a]+690])
        if hi<=lo:continue
        points=score[lo:hi]-((W[lo:hi]-W[a]-(first if i==0 else avg))/(85 if i==0 else 51))**2
        for x in np.argsort(points)[-6:]:
            b=lo+x; val=cost+points[x]
            if b not in d or d[b][0]<val:d[b]=(val,path+[b])
    prev=dict(sorted(d.items(),key=lambda p:-p[1][0])[:24])
 cuts=[0]+max(prev.values())[1]+[len(S)]
 for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
    q=data[i][2];r=data[i+1][1] if i+1<len(data) else ''
    m=sum(x==y for x,y in zip(q+r,S[b-len(q):b+len(r)]))
    print(tags[i],a,b,W[b]-W[a],m,q,r,S[b-len(q):b],S[b:b+len(r)])
 return tags,cuts
def setup(v):
 global S,H,M,T,W,D,V
 V=v
 D=Path('卷'+num(v))
 S,H,M,T=source(v)
 odd=False;w=[0]
 for h in H:
    w.append(w[-1]+(3 if h else 0 if odd else 2))
    odd=False if h else not odd
 W=np.array(w)
if __name__=='__main__':
 setup(int(sys.argv[1]))
 tags,cuts=pages()
 (D/'候选').mkdir(exist_ok=True)
 for t,a,b in zip(tags,cuts,cuts[1:]):
    lines=[]
    for i in range(1,10):
        j=np.searchsorted(W,W[a]+(W[b]-W[a])*i/10)
        lines.append(f'{i} '+render(max(a,j-21),min(j+21,b)))
    (D/'候选'/f'{t}.txt').write_text('\n'.join(lines))
