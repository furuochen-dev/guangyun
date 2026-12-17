"""在项目根目录运行，需 fonttools、brotli。按正式字头、正文割注分别计字次。"""
from pathlib import Path
import sys,re
from collections import Counter
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import ControlBoundsPen
sys.path.insert(0,'.')
from 构建 import sources,read_book,body_columns,unpoint,TOKEN,lanes_for,ENCODED_TRACES
folder=Path(__file__).parent
files=sources()
book=read_book(files)
body=body_columns(files,book)
skip={}
for row in Path('韵目.tsv').read_text().splitlines():
    _,name,t=row.split()
    key='東' if name=='一東' else name.replace('魂','䰟')
    k,=[n for n in body[t] if book[t].lines[n-1].replace('○','').startswith(key)]
    skip[t,k]=len(key)-1
big,small,trace=Counter(),Counter(),Counter()
for t,cols in body.items():
    for k in cols:
        n=skip.get((t,k),0)
        for m in TOKEN.finditer(unpoint(book[t].lines[k-1])):
            a,b,g=m.groups()
            if g=='○':continue
            if g and n:
                n-=1
                continue
            for c in [g] if g else sum(lanes_for(a,b),[]):
                if c.isspace():continue
                if c.startswith('{'):trace['大' if g else '小']+=1
                else:(big if g else small)[c]+=1
print('大字、小字、另计摹字',len(big),sum(big.values()),len(small),sum(small.values()),trace)
probes='𡦼𠢫𠬸整𣅝'
wanted=set(big)|set(small)|set(probes)
assert all(len(c)==1 for c in wanted)
def coverage(p):
    with TTFont(p,lazy=True) as f:
        cmap=f.getBestCmap()
        glyf=f.get('glyf')
        glyphs=f.getGlyphSet() if glyf is None else None
        result=set()
        for c in wanted:
            name=cmap.get(ord(c))
            if not name or name=='.notdef':continue
            if glyf is not None:
                if not glyf[name].numberOfContours:continue
            else:
                pen=ControlBoundsPen(glyphs)
                glyphs[name].draw(pen)
                if pen.bounds is None:continue
            result.add(c)
        return result
stack={}
for key,name,pattern in [('song','文津宋體','WenJin*.ttf'),('twkai','全字庫正楷體','TW-Kai*.ttf'),('twsung','全字庫正宋體','TW-Sung*.ttf'),('jigmo','字雲','Jigmo*.ttf'),('hei','思源黑體 SC','SourceHan*.otf'),('plan','遍黑體','Plangothic*.ttf'),('kai','花園子集','Hana*.woff2')]:
    paths=sorted(Path('字体').glob(pattern))
    assert paths
    stack[key]=(name,set.union(*(coverage(p) for p in paths)))
rows=['字体\t字头缺种\t字头缺次\t字头覆盖率\t割注缺种\t割注缺次\t割注覆盖率\t'+'\t'.join(probes)]
for key,(name,chars) in list(stack.items())+[('black',('思源黑體 SC＋遍黑體',stack['hei'][1]|stack['plan'][1]))]:
    row=[name]
    for counter in (big,small):
        missing=counter.keys()-chars
        n=sum(counter[c] for c in missing)
        row.extend([len(missing),n,f'{100*(1-n/sum(counter.values())):.4f}%'])
        if key in ['song','black','twkai','twsung','jigmo']:print(key,''.join(sorted(missing))[:80])
    rows.append('\t'.join(map(str,row+['有' if c in chars else '缺' for c in probes])))
print(*rows,sep='\n')
(folder/'主版覆盖.tsv').write_text('\n'.join(rows)+'\n')
