"""python3 -B 句读.py 检查 .gy 内联句读，不生成独立标点文件。"""
from 录文格式 import read_book,read_gy
from collections import Counter
import re
from 构建 import ROOT, STOPS, TOKEN, sources, body_columns, layout, unpoint, explicit, plain_text

def check():
    files = sources()
    book = read_book(files)
    body = body_columns(files,book)
    counts = Counter()
    notes = 0
    for tag,path in files.items():
        for k,line in enumerate(book[tag].lines,1):
            cols = body.get(tag,{})
            mode,rows = book[tag].styles[k-1]
            marked = layout(line,active=mode=="flex",rows=rows,end=cols.get(k,False))
            bare = layout(unpoint(line),active=mode=="flex",rows=rows,end=cols.get(k,False))
            assert marked[0] == bare[0],(tag,k)
            assert re.sub(r' data-stop="."','',marked[1]) == bare[1],(tag,k)
            signs = [c for c in line if c in STOPS]
            assert re.findall(r' data-stop="(.)"',marked[1]) == signs,(tag,k)
            assert unpoint(explicit(line)) == explicit(unpoint(line)),(tag,k)
            counts.update(signs)
    # 跨栏续注合起来检查。相邻字头可合用一条注。
    for group in local_notes(files,body):
        if group:
            assert group[-1] in '。！？',group[-30:]
            notes+=1
    assert (ROOT/'廣韻.txt').read_text()==plain_text()
    assert (ROOT/'廣韻靜嘉堂藏本.html').read_text().count(' data-stop="')==sum(counts.values())
    print('正文有注字条',notes,'全书标点',sum(counts.values()),counts)

def local_notes(files,body):
    text=''
    for tag,cols in body.items():
        lines=read_gy(files[tag])
        for k in cols:
            for m in TOKEN.finditer(lines[k]):
                r,l,b=m.groups()
                if b:
                    if b!='○':
                        yield text
                        text=''
                else:
                    text+=r+(l or '')
    yield text

if __name__=='__main__':
    check()
