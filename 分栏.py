import 批排 as g
import 卷端
from pathlib import Path
import sys,bisect,re
def col(a,b,hints,n):
    w=g.W; s=g.S
    target=(w[b]-w[a])/n
    prev={a:(0,[])}
    for k,h in enumerate(hints+['']):
        mid=w[a]+(k+1)*target
        # 有时识读把同栏的左右小行分报成两栏，允许短串前后错一栏。
        options=[(h,0)]+[(hints[j],5) for j in (k-1,k+1) if 0<=j<len(hints) and k<n-1]
        lo,hi=map(int,w.searchsorted([mid-55,mid+55]))
        new={}
        for x in (range(max(a+1,lo),min(hi,b)) if k<n-1 else [b]):
            if not n-1-k <= w[b]-w[x] <= (n-1-k)*98:continue
            match=0
            for text,penalty in options:
                if not text or text=='?':continue
                for m in range(1,len(text)+1):
                    if s[x-m:x]==text[-m:]:match=max(match,min(m,5)*2-penalty+(9 if m==len(text) else 0))
            if x in g.T:match+=46
            for y,(cost,path) in prev.items():
                width=int(w[x]-w[y])
                if not 1<=width<=98:continue
                v=cost+match-((width-target)/(24 if x in g.T or (x==b and b in g.T) else 7))**2
                if x not in new or new[x][0]<v:new[x]=(v,path+[x])
        prev=dict(sorted(new.items(),key=lambda t:-t[1][0])[:18])
    return [a]+prev[b][1]
def load_corrections(folder):
    result={}
    for row in Path(folder,'校改.tsv').read_text().splitlines()[1:]:
        tag,k,old,new,reason=row.split('\t')
        key=tag,int(k)
        assert key not in result and 1<=key[1]<=10 and reason,row
        result[key]=old,new
    return result
corrections=load_corrections('二校')
third=load_corrections('三校')
fourth=load_corrections('四校')
sixth=load_corrections('六校')
seventh=load_corrections('七校')
eighth=load_corrections('八校')
ninth=load_corrections('九校')
tenth=load_corrections('十校')
sixth_cuts=[(t,int(k),int(a),int(b)) for t,k,a,b,*_ in
            (r.split('\t') for r in Path('六校/断点.tsv').read_text().splitlines()[1:])]
fifth=load_corrections('五校')
fifth_cuts=[(t,int(k),int(a),int(b)) for t,k,a,b,*_ in
            (r.split('\t') for r in Path('五校/断点.tsv').read_text().splitlines()[1:])]
fourth_cuts=[(t,int(k),int(a),int(b)) for t,k,a,b in
             (r.split() for r in Path('四校/断点.tsv').read_text().splitlines()[1:])]
def write(t,lines):
    assert len(lines)==10,(t,lines)
    for (tag,k),(old,new) in (*corrections.items(),*third.items(),*fourth.items(),*fifth.items(),*sixth.items(),*seventh.items(),*eighth.items(),*ninth.items(),*tenth.items()):
        if tag==t:
            assert lines[k-1]==old,(t,k,lines[k-1],old)
            lines[k-1]=new
    label='@第'+g.num(int(t[:3]))+'頁'+('右' if t[-1]=='R' else '左')+'半'
    Path('初排',t+'.gy').write_text('\n'.join([label]+lines)+'\n')
def run(v):
 g.setup(v)
 D=g.D
 ends={'144R':1,'027L':2,'021R':4,'022R':2,'023R':-1,'033R':-2,'050R':2}
 data=[l.split()[:3] for l in (D/'分页.txt').read_text().splitlines()]
 hints={}
 for f in sorted(D.glob('识读/B*.txt')):
    for l in f.read_text().splitlines():
        if not l.strip():continue
        t,*row=l.split();assert len(row)==9,(t,row)
        hints[t]=row
 if v==4:
    hints['204L'][1:4]=['厭越以居北','搖冠跋好之','據遼東稱王']
    hints['208L'][2:]=['銳切四櫘','都也本衛國','國滅因氏','从車象','曬乾','音爇笍','又姓出']
    hints['221R'][3:]=['語也䭓飽也','?','手扞又衛也','著亦作銲汗','文曰馬突也','也又關名在']
    hints['230L'][3:]=['忠貞之稱遂','北方謂土爲','賀悅等氏胡','袏襌衣','𧟌婦人衣','商蚵蟲一名蛶']
 if v==2:
    if '083L' in hints:hints['083L'][4:]=['後後漢有大','又苞筍又姓','腹中水府拋','切十一跤','上同鄗']
    if '093R' in hints:hints['093R'][5:]=['尚書郎','膷牛羹商','行賈也典籍','憂皃傷']
 if v==1:
    hints['025R'][3:]=['在細切六','夊行遟皃','叱支切二','羊箠切六','參差亦作','又楚宜切一']
    hints['020R'][5:8]=['甖也','?','切二十九𥾣']
    hints['050L'][5]='豕首草也'
    hints['064L']=['?']+hints['064L'][:8]
    hints['048R']=['?']+hints['048R'][:5]+hints['048R'][6:]
    hints['033L'][7]='又姓晉有'
    hints['026L'][6]='涔𩆂久雨'
    hints['036R'][2]='濟陽二望風'
    hints['042R'][8]='㪆音邸'
    hints['038L'][8]='瘻痀瘻曲脊'
    hints['063L'][5]='古還切六関'
 reviews=[]
 for sheet in sorted(Path('二校/栏界').glob('裁定*.tsv')):
    for row in sheet.read_text().splitlines()[1:]:
        _,tag,k,old,new,*_=row.split()
        reviews.append((tag,int(k),int(old),int(new)))
 for row in Path('三校/断点.tsv').read_text().splitlines()[1:]:
    tag,k,old,new=row.split()
    reviews.append((tag,int(k),int(old),int(new)))
 pos=0;log=[];rhymes=[]
 for t,aa,bb in data:
    a=pos;b=pos=int(bb)+ends.get(t,0)
    for j,name in g.T.items():
        if a<=j<b:rhymes.append(f'{v}\t{name}\t{t}')
    if t in 卷端.ends:
        write(t,卷端.special(g,t,a,b));continue
    if t=='065R':
        cuts=[a]+[g.S.index(c,a)+len(c) for c in ['黫黑色','水皃','陟倫','獸走']]+[b]
        lines=[g.render(x,y) for x,y in zip(cuts,cuts[1:])]
        lines[-1]=lines[-1].replace('𡎻[𡎻門聚]','𡎻[門聚]')
        write(t,lines+['','#廣韻上平聲卷第一','#　　新添類隔今更音和切','卑[必移|切]陴[並之|切]眉[目悲|切]邳[並悲|切]悲[卜眉|切]□[偏林|切]頻[步眞|切]杉[十巾|切]',''])
        continue
    if t not in hints:continue
    cuts=col(a,b,hints[t],10)
    confirmed=set()
    if t=='221R':
        for j,h in enumerate(['語也䭓飽也','烏恨切一','手扞又衛也','著亦作銲汗','文曰馬突也','也又關名在'],4):
            cuts[j]=g.S.index(h,cuts[j-1],b)+len(h)
            confirmed.add(j)
    for row in Path('补录/栏末.txt').read_text().splitlines():
        if not row.strip():continue
        tag,index,tail=row.split()
        if t!=tag:continue
        j=int(index)
        cut=g.S.index(tail,cuts[j-1],cuts[j+1])+len(tail)
        assert cuts[j-1]<cut<cuts[j+1],(t,j,cut,cuts)
        cuts[j]=cut;confirmed.add(j)
    for tag,k,old,new in reviews:
        if t!=tag:continue
        assert cuts[k]==old,(t,k,old,cuts[k])
        cuts[k]=new
        confirmed.add(k)
    # 前三轮校记按原栏核对，四至六校校记含跨栏移字。栏界表记录移字后的参考区间。
    baseline=cuts.copy()
    for ledger,updates in ((fourth,fourth_cuts),(fifth,fifth_cuts),(sixth,sixth_cuts)):
        for tag,j,old,new in updates:
            if tag!=t:continue
            assert cuts[j]==old and (t,j) in ledger and (t,j+1) in ledger
            cuts[j]=new
            confirmed.add(j)
    assert all(i<j for i,j in zip(cuts,cuts[1:])),(t,cuts)
    lines=[]
    for k,(x,y) in enumerate(zip(cuts,cuts[1:])):
        h=(hints[t]+['-'])[k]
        width=int(g.W[y]-g.W[x])
        state='页界' if k==9 else '匹配' if g.S[x:y].endswith(h) and len(h)>=2 else '待核'
        if width<42 or width>65:state+='异常'
        if k+1 in confirmed:state='复看'
        elif y in g.T:state='换韵'
        elif state.startswith('待核') and any(len(r)>=3 and g.S[x:y].endswith(r[-3:]) for r in hints[t][max(0,k-1):k+2]):state='邻栏短串'
        log.append(f'{t}\t{k+1}\t{x}\t{y}\t{width}\t{h}\t{g.S[y-5:y]}\t{state}')
        line=g.render(baseline[k],baseline[k+1])
        if t=='223L' and k==9:
            line='[切]羼[羊相閒也]○㬄[赤也丑晏切二]㾺[牛馬病]'
        lines.append(line)
    for entry in Path('补录/据影校字.tsv').read_text().splitlines():
        tag,index,old,new=entry.split('\t')
        if tag!=t:continue
        j=int(index)-1
        assert lines[j].count(old)==1,(tag,index,old)
        lines[j]=lines[j].replace(old,new)
    write(t,lines)
 (D/'栏界.tsv').write_text('\n'.join(log)+'\n')
 (D/'韵目.tsv').write_text('\n'.join(rhymes)+'\n')
if __name__=='__main__':
 for v in sys.argv[1:]:run(int(v))
 Path('韵目.tsv').write_text('1\t一東\t011R\n1\t二冬\t016R\n'+''.join(p.read_text() for v in range(1,6) if (p:=Path('卷'+g.num(v)+'/韵目.tsv')).exists()))
