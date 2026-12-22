"""从现稿按逆序核对并还原各次校稿，栏号从一开始。"""
from 录文格式 import read_gy
from pathlib import Path
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
@lru_cache(None)
def changes(n):
    p=ROOT/'校验'/(('十三' if n==13 else '十二' if n==12 else '十一' if n==11 else '〇一二三四五六七八九十'[n])+'校.tsv')
    result={}
    for row in p.read_text().splitlines()[1:]:
        t,k,o,v,note=row.split('\t')
        key=t,int(k)
        assert key not in result and 1<=int(k)<=10 and note,key
        result[key]=(o,v)
    return result

def restore(t,k,line,edition):
    from 构建 import unpoint
    line=unpoint(line)
    key=t,int(k)
    for n in range(13,edition,-1):
        if key in changes(n):
            old,new=changes(n)[key]
            assert line==new,(n,key,line,new)
            line=old
    return line

@lru_cache(None)
def edition_page(t,edition):
    lines=read_gy(next(p for folder in ('录文','初排') if (p:=ROOT/folder/(t+'.gy')).exists()))
    return [lines[0]]+[restore(t,k,s,edition) for k,s in enumerate(lines[1:],1)]
