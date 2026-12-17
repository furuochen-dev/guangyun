"""将東韵连续文本与试排稿按条目对照，记录宋本栏界，绝不改动录文。"""
import csv
import json
from difflib import SequenceMatcher
from 录文格式 import read_gy
from 构建 import unpoint, ROOT, TOKEN, glyphs, layout
from 提取東韵 import OUT


def song_entries():
    entries = []
    files = sorted((ROOT/'录文').glob('*.gy'), key=lambda p: (int(p.stem[:-1]), p.stem[-1]=='L'))
    for p in files:
        if not '011' <= p.stem[:-1] <= '016' or p.stem == '016L':
            continue
        for col, line in enumerate(read_gy(p)[1:], 1):
            if p.stem == '016R' and col == 7:
                return entries
            if line.startswith(('#','%')):
                continue
            layout(line)
            addr = f'{p.stem}-{col:02}'
            for m in TOKEN.finditer(line):
                a, b, head = m.groups()
                if head == '○':
                    continue
                if head:
                    entries.append(dict(head=head, note='', start=addr, end=addr, breaks=[], manual={},
                                        circle=line[max(0,m.start()-1):m.start()]=='○'))
                else:
                    if b is not None:
                        entries[-1]['manual'][addr] = len(glyphs(a))
                    entries[-1]['note'] += a+(b or '')
                    entries[-1]['end'] = addr
            entries[-1]['breaks'].append((addr,len(glyphs(entries[-1]['note']))))
    raise ValueError('未找到東韵终点')


def changes(a, b):
    diff = SequenceMatcher(None, a, b, autojunk=False)
    return ' '.join(f'{i+1}({a[i:j] or "∅"}→{b[m:n] or "∅"})'
                    for tag,i,j,m,n in diff.get_opcodes() if tag!='equal')


def compare():
    song = song_entries()
    with (OUT/'東.tsv').open(encoding='utf8') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    if len(song)!=len(rows):
        raise ValueError('条目数不符，停止按序匹配')
    table=[['序号','条目节点','起栏','末栏','栏尾已排注字数','宋本初校字头','网页字头',
            '宋本圈','网页小韵首','字头差异','注文差异（初校→网页）','初校注文','网页净注','链接']]
    for i,(s,r) in enumerate(zip(song,rows),1):
        table.append([i,r['条目节点'],s['start'],s['end'],' '.join(f'{addr}={n}' for addr,n in s['breaks']),s['head'],r['字头'],
                      '○' if s['circle'] else '', '○' if r['序号']=='1' else '',
                      '异' if s['head']!=r['字头'] else '',changes(s['note'],r['净注']),
                      s['note'],r['净注'],r['原文链接']])
    with (OUT/'東-对照.tsv').open('w', encoding='utf8', newline='') as f:
        csv.writer(f,delimiter='\t',lineterminator='\n').writerows(table)
    bounds = [['半叶及栏号','网页条目节点','宋本栏尾字头','该条已排小字数','栏尾片段']]
    for item,row in zip(song,rows):
        for addr,n in item['breaks']:
            if item['end']!=addr and len(item['note'])!=len(row['净注']):
                raise ValueError(f'{addr} 跨栏异文需人工确认')
            bounds.append([addr,row['条目节点'],item['head'],n,item['note'][:n][-6:] or '仅字头'])
    with (OUT/'東-栏界.tsv').open('w',encoding='utf8',newline='') as f:
        csv.writer(f,delimiter='\t',lineterminator='\n').writerows(bounds)
    print('总数、字头差异、注差异、圈差异、栏尾',
          len(song),sum(bool(r[9]) for r in table[1:]),sum(bool(r[10]) for r in table[1:]),
          sum(r[7]!=r[8] for r in table[1:]),len(bounds)-1)
    patches = {}
    for item,row in zip(song,rows):
        patch = {}
        for key,original in [('head',row['字头']),('note',row['净注']),('circle',row['序号']=='1'),('manual',{})]:
            if item[key]!=original:
                patch[key] = item[key]
        if patch:
            patches[row['条目节点']] = patch
    (OUT/'東-初校差异.json').write_text(json.dumps(patches,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    verify(reconstruct())


def reconstruct():
    # 仅依赖基础文本、差异和栏界，不读取分叶录文。
    patches=json.loads((OUT/'東-初校差异.json').read_text(encoding='utf8'))
    with (OUT/'東-栏界.tsv').open(encoding='utf8') as f:
        bounds=list(csv.reader(f,delimiter='\t'))[1:]
    with (OUT/'東.tsv').open(encoding='utf8') as f:
        rows=list(csv.DictReader(f,delimiter='\t'))
    text = ''
    actual = {}
    current = 0
    for row in rows:
        item = patches.get(row['条目节点'],{})
        head = item.get('head', row['字头'])
        note = item.get('note', row['净注'])
        text += ('○' if item.get('circle',row['序号']=='1') else '') + head
        chars = glyphs(note)
        start = 0
        while start <= len(chars):
            addr, node, _, end, _ = bounds[current]
            finish = node == row['条目节点']
            end = int(end) if finish else len(chars)
            if not start <= end <= len(chars):
                raise ValueError(f'{addr} 栏尾偏移量越界')
            if end>start:
                segment = chars[start:end]
                if addr in item.get('manual',{}):
                    segment.insert(item['manual'][addr], '|')
                text += '[' + ''.join(segment) + ']'
            if not finish:
                break
            actual[addr] = text
            text = ''
            current += 1
            if end == len(chars):
                break
            start = end
    if not current == len(bounds) == len(actual) or text:
        raise ValueError('栏界未能覆盖全部字条')
    return actual


def verify(actual):
    if len(actual)!=101:
        raise ValueError('東韵应有 101 栏')
    for addr, line in actual.items():
        leaf,col = addr.split('-')
        expected = read_gy((ROOT/'录文'/f'{leaf}.gy'))[int(col)]
        if layout(line)!=layout(unpoint(expected)):
            raise ValueError(f'{addr} 的字位无法复原')


if __name__=='__main__':
    compare()
