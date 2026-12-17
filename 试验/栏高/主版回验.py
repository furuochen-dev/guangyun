"""从根目录运行 python3 -B 试验/栏高/主版回验.py。比对正式排印和独立试算。"""
from 活动框 import rows,boxes,pages
from 构建 import ROOT,body_columns,sources,layout,build,plain_text
import re
from 录文格式 import read_book
book=read_book(sources())
idx=body_columns(sources(),book)
assert {(t,k) for t,ks in idx.items() for k in ks}=={(r[0],r[1]) for r in rows}
for r in rows:
    t,k,b,s,c,end,_,tail=r
    assert idx[t][k]==end
    line=pages[t][k-1]
    h,html=layout(line,active=True,end=end,rows=book[t].styles[k-1][1])
    assert h==27 and html.count('<b ')==b and html.count('class="circle')==c
    assert html.count('tail-circle')==tail
    actual=re.search('--big:([.0-9]+);--small:([.0-9]+)',html).groups()
    assert all(abs(float(x)-y)<1e-6 for x,y in zip(actual,boxes(r)))
    grid=list(map(float,re.findall(r'minmax\(0,([0-9.]+)fr\)',html)))
    assert abs(sum(grid)-27)<1e-5 and min(grid)>0
    assert len(grid)==b+s+c+int(end and 1.4*b+s+.35*c<27-1e-7)
    for n in re.findall(r'class="circle[^"]*" style="grid-row:(\d+)"',html):
        assert grid[int(n)-1]==.35
assert (ROOT/'廣韻靜嘉堂藏本.html').read_text()==build()
assert (ROOT/'廣韻.txt').read_text()==plain_text()
print('主版 5121 栏、206 韵末、45 栏底圈与试排一致，网页和纯文本已同步。')
