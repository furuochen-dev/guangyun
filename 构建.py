"""将录文目录中的半叶编译为可离线打开的廣韻靜嘉堂藏本.html。"""
from pathlib import Path
from html import escape
from 录文格式 import read_book
from 校次 import EDITIONS, LATEST
import re

ROOT = Path(__file__).resolve().parent
# 花括号内的构字描述与普通字、带异体选择符的字均占一个字位。
MARK = r'\{[^{}\[\]|\s]+\}'
UNIT = MARK + r'|[^{}\[\]|][\ufe00-\ufe0f\U000e0100-\U000e01ef]?'
TOKEN = re.compile(r'\[([^\[\]|]*)(?:\|([^\[\]|]*))?\]|(' + UNIT + ')')
TRACINGS = {key:(desc,path) for key,desc,path in
            (line.split('\t') for line in (ROOT/'字体/摹字.tsv').read_text().splitlines()[1:])}

STOPS = '。，、：；！？'
def unpoint(s):
    return re.sub('[。，、：；！？]', '', s)


def marked_glyphs(s):
    """字后句读随字走。按带标点的字位切分，兼容摹字和异体选择符。"""
    out = []
    for c in re.findall(UNIT, s):
        if c in STOPS:
            if not out or out[-1][-1] in STOPS or out[-1].isspace():
                raise ValueError('句讀須緊跟文字')
            out[-1] += c
        else:
            out.append(c)
    if ''.join(out) != s:
        raise ValueError('字形標記不完整')
    return out


def glyphs(s):
    return [c.rstrip(STOPS) for c in marked_glyphs(s)]


def stop_attr(stop):
    return f' data-stop="{stop}"' if stop else ''


# Unicode 17 扩展 J 的两处字头保留底本摹形，复制和检索使用正式码位。
ENCODED_TRACES = {'𲮮':'⿰隺犬', '𲼨':'⿱芖雨'}

# 摹字保留原刻轮廓。下列单字只用于检索、复制及查音，不声称等同于原刻码位。
TRACE_READINGS = {'{⿱⿰来攵正}':'整', '{⿱丿𠔿}':'𡦼', '{⿱冂父}':'𣅝'}


# Unihan 17.0 kSBGY 是字典位置索引，供查对，不替换原字。
TRACE_SBGY = {'{⿱丿𠔿}':('238.06','𡦼'), '{⿱⿰来攵正}':('318.08','𠢫'), '{⿱冂父}':('479.48','𠬸')}


def ink(char):
    if char in TRACE_READINGS or char in ENCODED_TRACES:
        data=''
        if char in TRACE_READINGS:
            pos,candidate=TRACE_SBGY[char]
            data=f' data-ids="{char[1:-1]}" data-sbgy="{pos}" data-candidate="{candidate}"'
            svg=trace_svg(char)
            kind='variant-trace'
            char=TRACE_READINGS[char]
        else:
            svg=trace_svg('{'+ENCODED_TRACES[char]+'}')
            kind='encoded-trace'
        svg=svg[:svg.index('<title>')]+svg[svg.index('</title>')+8:]
        svg=svg.replace('role="img"', 'aria-hidden="true" style="position:absolute;inset:0"')
        return (f'<span class="{kind}"{data} style="position:relative;display:block;width:1em;height:1em">'
                f'<span style="opacity:0">{char}</span>{svg}</span>')
    if not char.startswith('{'):
        return escape(char)
    return trace_svg(char)


def trace_svg(char):
    key=char[1:-1]
    if key not in TRACINGS:
        raise ValueError('缺少摹字輪廓 '+key)
    desc,path=TRACINGS[key]
    paths=''.join(f'<path d="{escape(group)}"/>' for group in path.split('|'))
    title=escape(key+' · '+desc)
    return (f'<svg class="trace" role="img" aria-label="{title}" viewBox="0 0 100 100" '
            f'width="1em" height="1em" fill="currentColor" fill-rule="evenodd">'
            f'<title>{title}</title>{paths}</svg>')

def lanes_for(right, left=None, *, marked=False):
    split = marked_glyphs if marked else glyphs
    if left is not None:
        return split(right), split(left)
    chars = split(right)
    mid = (len(chars) + 1) // 2
    return chars[:mid], chars[mid:]


def explicit(line):
    """展开简写，便于按字位对照旧稿。"""
    def expand(m):
        right, left, big = m.groups()
        if big or left is not None:
            return m[0]
        a, b = lanes_for(right, marked=True)
        return '[' + ''.join(a) + '|' + ''.join(b) + ']'
    return TOKEN.sub(expand, line)


def body_columns(files, book=None):
    """按页题划出正文字栏，韵末从下一韵起栏反推。"""
    if book is None:
        book = read_book(files)
    titles = {}
    for item in (ROOT/'韵目.tsv').read_text().splitlines():
        _, title, tag = item.split()
        name = '東' if title == '一東' else title.replace('魂', '䰟')
        titles.setdefault(tag, []).append(name)
    result = {}
    prev = None
    for t, leaf in book.items():
        lines = leaf.lines
        cols = {k:False for k,(mode,_) in enumerate(leaf.styles,1)
                if mode=='flex' and not lines[k-1].startswith(('#','%'))}
        if cols:
            result[t] = cols
        starts = set()
        for title in titles.get(t, []):
            matches = [k for k in cols if lines[k-1].replace('○','').startswith(title)]
            if len(matches) != 1:
                raise ValueError(f'{t} 韻目定位失敗 {title}')
            starts.add(matches[0])
        for k in cols:
            if k in starts and prev:
                result[prev[0]][prev[1]] = True
            prev = (t,k)
    if prev:
        result[prev[0]][prev[1]] = True
    if sum(sum(c.values()) for c in result.values()) != sum(map(len,titles.values())):
        raise ValueError('韻末欄數與韻目不符')
    return result


def active_grid(tracks, end, rows):
    """每格按小字高度计。大字先分余量，仅过密或纯小字栏才调小字。"""
    b, s, c = (tracks.count(key) for key in 'bsc')
    room = rows - .35*c
    big, small, blank = 1.4, 1., 0.
    if end and b*big+s <= room:
        blank = room-b*big-s
    else:
        if b:
            big = max(1.1, (room-s)/b)
        if s:
            small = (room-b*big)/s
        if small <= 0 or b*big > room+1e-7:
            raise ValueError('字框超出欄高')
    weights = {'b':big,'s':small,'c':.35}
    rows = [weights[key] for key in tracks]
    if blank > 1e-7:
        rows.append(blank)
    sizes = ' '.join(f'minmax(0,{n:.8g}fr)' for n in rows)
    kind = 'active end' if end else 'active'
    return (f'class="col {kind}" style="--big:{big:.8g};--small:{small:.8g};'
            f'grid-template-rows:{sizes}"')


# 补入的文字本身存于 .gy，校记仅定位标线，不占字格。
SUPPLEMENTS = {}
NOTICES = {}
for record in (ROOT/'补文.tsv').read_text().splitlines()[1:]:
    tag, col, fragment, note = record.split('\t')
    SUPPLEMENTS.setdefault((tag, int(col)), []).append(fragment)
    NOTICES[tag] = note


def mark_supplied(html, fragments):
    cells = list(re.finditer(r'<[bi] [^>]*>(?:<span class="circle">○</span>)?([^<])</[bi]>', html))
    text = ''.join(m[1] for m in cells)
    marks = set()
    for fragment in fragments:
        plain = fragment.replace('【','').replace('】','')
        if text.count(plain) != 1:
            raise ValueError('補文定位不唯一 '+fragment)
        i = text.index(plain)
        inside = '【' not in fragment
        for char in fragment:
            if char in '【】':
                inside = char == '【'
            else:
                if inside:
                    marks.add(i)
                i += 1
    for i in sorted(marks, reverse=True):
        pos = cells[i].start()+2
        html = html[:pos]+' class="supplied"'+html[pos:]
    return html


def layout(line, *, active=False, end=False, rows=None):
    # 卷題和韻目只在錄文中標記，所有欄共用同一套字位。
    if line.startswith(('#', '%')):
        line = line[1:]
    row, pos = 1, 0
    out = []
    tracks = []
    while pos < len(line):
        circle = line[pos] == '○'
        if circle:
            pos += 1
            # 跨栏小韵圈单独放在原栏底格，次栏字头正常排。
            if active:
                tail = pos == len(line)
                cls = 'circle tail-circle' if tail else 'circle'
                out.append(f'<span class="{cls}" style="grid-row:{row}">○</span>')
                tracks.append('c')
                row += 1
                if tail:
                    break
            elif pos==len(line) and out:
                out.append('<span class="circle tail-circle">○</span>')
                row += 1
                break
        token = TOKEN.match(line, pos)
        if not token:
            raise ValueError(f'標記不完整，位置 {pos + 1}')
        pos = token.end()
        right, left, big = token.groups()
        if circle and (not big or big.isspace() or big == '○'):
            raise ValueError('○ 後須緊接小韻首字')
        if big:
            if big in STOPS:
                raise ValueError('孤立句讀')
            stop = line[pos:pos+1] if pos < len(line) and line[pos] in STOPS else ''
            pos += len(stop)
            mark = '<span class="circle">○</span>' if circle and not active else ''
            span = '' if active else '/span 2'
            out.append(f'<b{stop_attr(stop)} style="grid-row:{row}{span}">{mark}{ink(big)}</b>')
            tracks.append('b')
            row += 1 if active else 2
        else:
            lanes = lanes_for(right, left, marked=True)
            height = max(map(len, lanes))
            if not height:
                raise ValueError('空小注')
            for col, lane in enumerate(lanes, 1):
                for y, char in enumerate(lane, row):
                    stop = char[-1] if char[-1] in STOPS else ''
                    char = char.rstrip(STOPS)
                    out.append(f'<i{stop_attr(stop)} style="grid-area:{y}/{col}">{ink(char)}</i>')
            tracks.extend('s'*height)
            row += height
    if active:
        if rows is None:
            raise ValueError('活動欄未指定格數')
        return rows, '<div '+active_grid(tracks, end, rows)+'>'+''.join(out)+'</div>' 
    return row - 1, '<div class="col">' + ''.join(out) + '</div>'


def link_contents(col, line, v, index):
    # 原刻每项自反切起，至下一反切前，含韵名、序数、独用或同用注。
    # display:contents 保留各字格和留白位置，整项共用一个链接。
    cells = list(re.finditer(r'<[bi] [^>]*>(.)</[bi]>', col))
    plain = re.sub(r'[][|]', '', line[1:])
    assert plain == ''.join(m[1] for m in cells)
    end = len(plain)
    for match in reversed(list(re.finditer(r'\[[^\]]+\].第([一二三四五六七八九十]+)', line))):
        tag, order, title = index[v, match[1]]
        start = len(re.sub(r'[][|]', '', line[1:match.start()]))
        while plain[end-1]=='　':
            end -= 1
        left, right = cells[start].start(), cells[end-1].end()
        link = (f'<a data-jump="{tag}~{order}" role="link" tabindex="0" '
                f'aria-label="跳至{title}">')
        col = col[:left]+link+col[left:right]+'</a>'+col[right:]
        end = start
    return col


def leaf_head_size(cols):
    """每个非空大字计一次，按原字号求平均。上限随所选字体变化。"""
    from collections import Counter
    sizes = Counter()
    for rows, col in cols:
        glyphs = re.findall(r'<b [^>]*>(.*?)</b>', col)
        count = sum(bool(g.strip()) for g in glyphs)
        if not count:
            continue
        match = re.search(r'--big:([^;]+);', col)
        if match:
            sizes[f'min(var(--head-limit),var(--head-scale-height) / {rows} * {match[1]})'] += count
        else:
            circles = sum('<span class="circle">' in g for g in glyphs)
            sizes[f'min(var(--regular-limit),var(--regular-height) / {rows})'] += count - circles
            sizes[f'min(var(--circle-limit),var(--circle-height) / {rows})'] += circles
    total = sum(sizes.values())
    if not total:
        return ''
    terms = ' + '.join(f'{n} * {size}' for size,n in sizes.items() if n)
    return f';--page-mean:calc(({terms}) / {total})'


def page(path, body=None, index=None, prefixes=None, leaf=None):
    if leaf is None:
        leaf = read_book(sources())[path.stem]
    label = escape(leaf.title)
    cols = []
    page_rows = leaf.styles[0][1]
    for n, (line, (mode, rows)) in enumerate(zip(leaf.lines,leaf.styles), 1):
        try:
            active = mode=='flex'
            height, col = layout(line, active=active, rows=rows, end=active and (body or {}).get(n, False))
            if rows != page_rows:
                if active:
                    col = col.replace('style="', f'style="--rows:{rows};', 1)
                else:
                    col = col.replace('class="col"', f'class="col" style="--rows:{rows}"', 1)
            if not active and height > rows:
                raise ValueError(f'需要 {height} 格，超過指定的 {rows} 格')
            if fragments := SUPPLEMENTS.get((path.stem, n)):
                col = mark_supplied(col, fragments)
            if index and line.startswith('%'):
                col = link_contents(col,line,volume(path.stem),index)
            if active and line.startswith(('#','%')):
                col = col.replace('class="col active"', 'class="col active meta"', 1)
            elif active and prefixes is not None:
                # 只标字头，排除韵序、卷题、目录和割注。
                skip = prefixes.get((path.stem,n),0)
                cells = col.split('<b ')
                col = cells[0]+''.join(('<b ' if i<=skip else '<b data-head ')+cell
                                       for i,cell in enumerate(cells[1:],1))
            cols.append((rows, col))
        except ValueError as error:
            raise ValueError(f'{path} 第 {n} 欄 {error}') from error
    html = ''.join(col for _, col in cols)
    # 校次指全书稿本版本，各轮按专题核查。
    status = EDITIONS[LATEST] + '校稿'
    if path.stem in NOTICES:
        status += ' · ' + NOTICES[path.stem]
    section = f'<section><div class="leaf" style="--rows:{page_rows}{leaf_head_size(cols)}">{html}</div></section>'
    return article(path.stem, label, status, section)


def article(tag, label, status, section=''):
    scan = f'<img alt="{label}書影">'
    return (f'<article id="p{tag}">{section}{scan}'
            f'<footer>靜嘉堂藏本　·　{label}　·　{status}</footer></article>')


COVERS = {
    '001C':(0,'上平','一'), '069C':(2,'下平','二'), '127C':(3,'上聲','三'),
    '187C':(4,'去聲','四'), '248C':(5,'入聲','五終'),
}


def cover(tag):
    _, tone, number = COVERS[tag]
    label = f'廣韻　{tone}　{number}'
    return (f'<article id="p{tag}" class="binding"><section>'
            f'<div class="cover" role="img" aria-label="{label}">'
            f'<div class="slip">廣韻<span>{tone}</span><small>{number}</small></div>'
            '<div class="thread"><i></i><i></i><i></i><i></i></div>'
            f'</div></section><img alt="{label}封面原圖">'
            f'<footer>靜嘉堂藏本　·　{label}　·　封面摹繪</footer></article>')


def volume(tag):
    if tag in COVERS:
        return COVERS[tag][0]
    n = int(tag[:-1])
    for v, (start, end) in enumerate([(10,65),(72,123),(130,183),(190,244),(251,301)], 1):
        if start <= n <= end and not (n == 301 and tag[-1] == 'L'):
            return v
    return 0 if n < 10 else 6


def sources():
    return {p.stem:p for folder in ['初排','录文'] for p in (ROOT/folder).glob('*.gy')}


def plain_text():
    # 保留书影顺序、十栏及圈号，割注按右行、左行顺读。
    blocks = []
    for tag,leaf in read_book(sources()).items():
        blocks.append(f'〔{tag}　{leaf.title}〕')
        blocks.extend(re.sub(r'[][|%#]', '', line) for line in leaf.lines)
    return '\n'.join(blocks)+'\n'


def check_circles(book):
    prev=None
    for t,leaf in book.items():
        for k,line in enumerate(leaf.lines,1):
            if prev:
                tok=TOKEN.match(line)
                if not tok or not tok[3] or tok[3] in '○　#%' or tok[3].isspace():
                    raise ValueError(f'{prev} 欄末圈後缺少下一欄大字')
            prev=f'{t}-{k}' if line.endswith('○') else None
    if prev:
        raise ValueError(f'{prev} 書末孤圈')


def mark_fanqie(pages):
    """沿右、左小行的排印顺序定位切上字与切下字，允许跨栏、跨半叶。"""
    trail=[]
    menu=False
    marks=[{} for _ in pages]
    digits='一二三四五六七八九十'
    for j,page_html in enumerate(pages):
        if 'class="binding"' in page_html:
            trail.clear()
        tag=page_html.split('data-tag="')[1][:4]
        appendix=volume(tag)==6
        for match in re.finditer(r'<b |<i ([^>]*)>([^<])</i>|<a data-jump="[^"]+"',page_html):
            if not match[2]:
                trail.clear()
                menu=match[0].startswith('<a ')
                continue
            ch=match[2]
            if ch.isspace():
                trail.clear()
                continue
            if menu and len(trail)<2:
                marks[j][match.start()+2]=len(trail)
            if ch=='切' or (appendix and ch=='反'):
                # 释文中的动词及引文「朋友切切偲偲」。
                context=''.join(t[0] for t in trail)
                if ch=='切' and context.endswith(('朋友','朋友切','兩手相','䫴䶖','又細','秦人云')):
                    trail.clear()
                    continue
                seq=trail
                n=1
                if seq and seq[-1][0] in '二三四五六七八九兩':
                    n=2 if seq[-1][0]=='兩' else digits.index(seq[-1][0])+1
                    seq=seq[:-1]
                if len(seq)>=n*2:
                    for ix,(_,p,pos,_) in enumerate(seq[-2*n:]):
                        marks[p][pos]=ix%2
            stop=re.search(r'data-stop="(.)"',match[1])
            trail.append((ch,j,match.start()+2,stop))
            trail=trail[-20:]
            if stop and stop[1]!='、':
                trail.clear()
    for j,entries in enumerate(marks):
        if not entries:continue
        old=pages[j]
        parts=[]
        start=0
        for pos,side in sorted(entries.items()):
            parts.extend((old[start:pos],f' data-fan="{side}"'))
            start=pos
        pages[j]=''.join(parts)+old[start:]


def small_rhymes(pages, prefixes):
    """按正文格序定位小韵首字和首条割注，页界不打断小韵。"""
    offsets, groups = {}, []
    count = 0
    start = False
    note = None
    for page_html in pages:
        tag = page_html.split('data-tag="')[1][:4]
        offsets[tag] = count
        for k, col in enumerate(page_html.split('<div class="col')[1:], 1):
            if not col.startswith(' active') or col.startswith(' active meta'):
                continue
            if (tag,k) in prefixes:
                start = True
            for m in re.finditer(r'<span class="circle|<b data-head [^>]*>(.*?)</b>|<i [^>]*>(.*?)</i>', col):
                if m[0].startswith('<span'):
                    start = True
                    continue
                if m[1]:
                    note = None
                    if start:
                        note = []
                        groups.append((count, re.sub('<[^>]+>', '', m[1]), note))
                        start = False
                elif note is not None:
                    note.append(m[2] if len(m[2]) == 1 else '□')
                count += 1
    rows = []
    for pos, head, note in groups:
        text = ''.join(note)
        # 这些首条先有释文动词「切」、部件注音或《说文》本音。
        if head == '𪒠' and '切' not in text:
            reading = '音黯去聲'
        else:
            matches = list(re.finditer('..切', text))
            reading = matches[-1 if head in '捼臠舛䫴劒𨰉莫' else 0][0]
        rows.append((pos, head, pos+1+text.index(reading), reading))
    return offsets, rows


def mark_dates(pages):
    """按半叶和录文校验纪年，保持原有格序、换栏和句读。"""
    by_page = {}
    dates = []
    for line in (ROOT/'纪年.tsv').read_text().splitlines():
        if not line or line.startswith('#'):
            continue
        tags, text, value, note = line.split('\t')
        for tag in tags.split(','):
            by_page.setdefault(tag, []).append(len(dates))
        dates.append([text, value, note])
    for j, page_html in enumerate(pages):
        tag = page_html.split('data-tag="')[1][:4]
        indices = by_page.pop(tag, [])
        if not indices:
            continue
        cells = list(re.finditer(r'<[bi] [^>]*>(.*?)</[bi]>', page_html))
        plain = ''.join(m[1] if len(m[1]) == 1 else '□' for m in cells)
        marks = {}
        for key in sorted(indices, key=lambda i: -len(dates[i][0])):
            text = dates[key][0]
            hits = [m.start() for m in re.finditer(text, plain)
                    if not any(i in marks for i in range(m.start(), m.end()))]
            if len(hits) != 1:
                raise ValueError(f'{tag} 纪年定位失败 {text} {hits}')
            for i in range(hits[0], hits[0]+len(text)):
                marks[i] = (key, i == hits[0])
        for i in sorted(marks, reverse=True):
            key, first = marks[i]
            pos = cells[i].start(1)-1
            attr = f' data-era="{key}"'
            if first:
                attr += ' tabindex="0" role="button" aria-expanded="false" aria-controls="dateTip" aria-describedby="dateTip"'
            page_html = page_html[:pos]+attr+page_html[pos:]
        pages[j] = page_html
    assert not by_page, by_page
    return dates


def build():
    import json
    files = sources()
    book = read_book(files)
    check_circles(book)
    body = body_columns(files, book)
    tags = set(files) | set(COVERS)
    from 地区字形 import region_data, search_pairs
    rhymes, index, prefixes, chars, heads = [], {}, {}, set(), set()
    for row in (ROOT/'韵目.tsv').read_text().splitlines():
        v,title,tag = row.split()
        order = 1+sum(r[0]==v for r in rhymes)
        index[int(v),title[:-1]] = tag,order,title
        key = '東' if title=='一東' else title.replace('魂','䰟')
        lines = [book[tag].title, *book[tag].lines]
        col, = [k for k in body[tag] if lines[k].replace('○','').startswith(key)]
        prefixes[tag,col]=len(key)-1
        rhymes.append([v,title,tag,col])
    pages = []
    origins = {}
    head_columns = {}
    head_traces = {}
    for tag in sorted(tags, key=lambda t:(t[:-1],t[-1]=='L')):
        if tag in COVERS:
            content = cover(tag)
        elif not re.fullmatch(r'[0-9]{3}[RL]', tag):
            continue
        elif tag in files:
            content = page(files[tag], body.get(tag), index, prefixes, book[tag])
            for target in re.findall(r'data-jump="([^"]+)"',content):
                assert target not in origins
                origins[target]=tag
            chars.update(re.findall(r'<[bi] [^>]*>(?:<span class="circle">○</span>)?([^<])</[bi]>',content))
            if tag in body:
                columns=['']*10
                lines=[book[tag].title, *book[tag].lines]
                ordinal=0
                for k in body[tag]:
                    glyphs=[m[3] for m in TOKEN.finditer(unpoint(lines[k])) if m[3] and m[3]!='○']
                    letters=[]
                    for g in glyphs[prefixes.get((tag,k),0):]:
                        ordinal+=1
                        if g in TRACE_READINGS:
                            head_traces[f'{tag}-{ordinal}']=g[1:-1]
                        letters.append(TRACE_READINGS.get(g,g))
                    assert all(len(c)==1 and not c.isspace() for c in letters)
                    columns[k-1]=''.join(letters)
                    heads.update(letters)
                assert sum(map(len,columns))==content.count('<b data-head '),tag
                head_columns[tag]=columns
        else:
            side = '右' if tag[-1]=='R' else '左'
            content = article(tag, f'第{int(tag[:-1])}頁{side}半', '待錄')
        # 只解析當前視窗及鄰近半葉，避免離線開啟時載入全書的逐字節點及書影。
        pages.append(f'<script type="text/html" data-tag="{tag}" data-volume="{volume(tag)}">{content}</script>')
    mark_fanqie(pages)
    dates=mark_dates(pages)
    template = (ROOT/'模板.html').read_text(encoding='utf8')
    assert len(origins)==len(rhymes)==206
    for row in rhymes:
        v,title,tag,_=row
        order=index[int(v),title[:-1]][1]
        row.append(origins[f'{tag}~{order}'])
    # 先在原始整页定位旧半叶，再扣除半叶的版框外留白。
    crops={}
    for row in (ROOT/'书影裁切.tsv').read_text().splitlines()[1:]:
        tag,*values=row.split()
        crops[tag]=tuple(map(float,values))
    frames={}
    for row in (ROOT/'书影版框.tsv').read_text().splitlines()[1:]:
        tag,*values=row.split()
        w,h,l,t,r,b=map(int,values)
        width,height,x,y,cw,ch=crops[tag]
        left,top=x+cw*l/w,y+ch*t/h
        fw,fh=cw*(w-l-r)/w,ch*(h-t-b)/h
        if not (0<=left<left+fw<=width and 0<=top<top+fh<=height):
            raise ValueError(f'{tag} 書影裁切越界')
        frames[tag]=[round(100*z,5) for z in (width/fw,height/fh,-left/fw,-top/fh)]
    if set(frames)!=set(files) or set(crops)!=set(files):
        raise ValueError('書影裁切、版框與錄文頁碼不一致')
    template=template.replace('{search}',(ROOT/'搜字.js').read_text(encoding='utf8'))
    template=template.replace('{headTraces}',json.dumps(head_traces,ensure_ascii=False))
    template=template.replace('{headColumns}',json.dumps(head_columns,ensure_ascii=False,separators=(',',':')))
    template=template.replace('{pairs}',json.dumps(search_pairs(),ensure_ascii=False))
    template=template.replace('{calendar}',(ROOT/'纪年.js').read_text().replace('{dates}', json.dumps(dates,ensure_ascii=False)))
    template=template.replace('{lookup}',(ROOT/'查字.js').read_text(encoding='utf8'))
    template=template.replace('{smallRhymes}',json.dumps(small_rhymes(pages,prefixes),ensure_ascii=False,separators=(',',':')))
    template=template.replace('{scanFrames}',json.dumps(frames,separators=(',',':')))
    template=template.replace('{regions}',json.dumps(region_data(chars,heads),ensure_ascii=False,separators=(',',':')))
    return template.replace('{rhymes}',json.dumps(rhymes)).replace('{pages}', '\n'.join(pages))


if __name__ == '__main__':
    (ROOT/'廣韻靜嘉堂藏本.html').write_text(build(), encoding='utf8')
    (ROOT/'廣韻.txt').write_text(plain_text(), encoding='utf8')
