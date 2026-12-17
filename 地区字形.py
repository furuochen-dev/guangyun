"""从公开字表生成单字阅读映射。无网络依赖，不作词汇转换。"""
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
from unicodedata import normalize

D = Path(__file__).parent/'基础文本'/'字形'


def rows(name):
    for line in (D/(name+'.txt')).read_text().splitlines():
        if line and not line.startswith('#'):
            yield line


def opencc(name):
    return {key:value.split() for key,value in (r.split('\t') for r in rows(name))}


def unique(pairs):
    groups = defaultdict(set)
    for src,dst in pairs:
        if len(src)==len(dst)==1:
            groups[src].add(dst)
    return {s:next(iter(t)) for s,t in groups.items() if len(t)==1}


@lru_cache(None)
def tables():
    sets = defaultdict(set)
    for line in rows('repertoire'):
        code,group=line.split()
        sets[group].add(chr(int(code[2:],16)))
    big5=sets['kBigFive']
    taiwan=list(r.split(',') for r in rows('twedu-variants'))
    regular={a for a,_,b in taiwan if len(a)==1}
    tw=unique((b,a) for a,_,b in taiwan if b not in regular)
    tgh=[r.split('\t')[1:4] for r in rows('variants')][1:]
    cn=unique((v,s) for s,t,v in tgh if v!=s)
    ts=opencc('TSCharacters')
    st=opencc('STCharacters')
    tv=opencc('TWVariants')
    hv=opencc('HKVariants')
    jp=opencc('JPShinjitaiCharacters')
    revjp=unique((old,new) for new,olds in jp.items() for old in olds)
    # 只在唯一对应、且原字没有自身通行字身份时借用异体字关系。
    protected=big5|regular
    common=protected | sets['kTGHZ2013'] | sets['kHKGlyph']
    # 两地的单向字表以 OpenCC 繁体为起点。仅反查能唯一回归的地区写法。
    def reverse_variants(table):
        return unique((y,x) for x,values in table.items() for y in values
                      if x!=y and (ts.get(x,[x])[0]==ts.get(y,[y])[0] or tw.get(y)==x))
    from_tw = reverse_variants(tv)
    from_hk = reverse_variants(hv)
    def convert(x):
        base=tw.get(x,x) if x not in common else x
        simple=ts.get(x,[cn.get(x,x)])[0]
        if simple==x and x not in sets['kTGHZ2013']:
            candidate=cn.get(x,ts.get(base,[base])[0])
            if candidate in sets['kTGHZ2013']:
                simple=candidate
        # 避免把本来独立成字的简繁同形字按现代词义强制回转。
        trad=st[x][0] if x not in protected and x in st and len(st[x])==1 else base
        tai_base=tw.get(x,from_hk.get(x,trad)) if x not in protected else trad
        tai=tv.get(x,tv.get(tai_base,[tai_base]))[0]
        hong_base=x if x in sets['kHKGlyph'] else trad
        other=from_tw.get(hong_base)
        if other in hv or (other in sets['kHKGlyph'] and hong_base not in sets['kHKGlyph']):
            hong_base=other
        hong=hv.get(x,hv.get(hong_base,[hong_base]))[0]
        japan=revjp.get(x,x)
        if japan==x and x not in sets['kJoyoKanji'] and x not in sets['kJinmeiyoKanji']:
            candidate=revjp.get(base,base)
            if candidate in sets['kJoyoKanji']:
                japan=candidate
        return simple,tai,hong,japan
    # 简繁表的繁体栏与异体栏分开，保留「后」这类本身就是简化目标的字。
    merged=defaultdict(set)
    for s,t,v in tgh:
        merged[s].add(t)
    for s,items in st.items():
        merged[s].update(t for t in items if ts.get(t,[t])[0]==s)
    return convert, {s for s,g in merged.items() if len(g)>1}


def unified(ch):
    # 不把统一汉字换成兼容表意文字，也不动原有兼容字、异体序列。
    return (len(ch)==1 and not 0xF900<=ord(ch)<=0xFAFF
            and not 0x2F800<=ord(ch)<=0x2FA1F and normalize('NFC',ch)==ch)


def region_data(chars, heads):
    convert,merged=tables()
    maps={key:{} for key in ('cn','tw','hk','jp')}
    for x in sorted(chars):
        if not unified(x):
            continue
        for mapping,y in zip(maps.values(),convert(x)):
            if y!=x and unified(y):
                mapping[x]=y
    # 同一书内实际出现多个字头也标出。用字种而不是出现次数。
    collisions={}
    for key in ('cn','jp'):
        groups=defaultdict(list)
        for x in sorted(heads):
            groups[maps[key].get(x,x)].append(x)
        collisions[key]={y:''.join(g) for y,g in groups.items()
                         if len(g)>1 or (key=='cn' and y in merged)}
    return dict(maps=maps,collisions=collisions)


def search_pairs():
    """每对保留一条可核查的来源。繁简优先，再按原字对排序。"""
    simple,variants={},{}
    def add(group,a,b,source):
        if len(a)==len(b)==1 and a!=b:
            group.setdefault(''.join(sorted((a,b))),source)
    for source in ('STCharacters','TSCharacters','TWVariants','HKVariants','JPShinjitaiCharacters'):
        for a,values in opencc(source).items():
            for b in values:
                add(simple if source in ('STCharacters','TSCharacters') else variants,a,b,source)
    for row in rows('variants'):
        s,t,v=row.split('\t')[1:4]
        add(simple,s,t,'variants')
        add(variants,t,v,'variants')
    for row in rows('twedu-variants'):
        a,_,b=row.split(',')
        add(variants,a,b,'twedu-variants')
    # 两个字之后附一位来源索引，避免逐条重复字表名。
    sources=list(dict.fromkeys([*simple.values(),*variants.values()]))
    def encode(group,keys):
        return ''.join(key+str(sources.index(group[key])) for key in sorted(keys))
    return dict(sources=sources,groups=[encode(simple,simple),encode(variants,variants.keys()-simple.keys())])
