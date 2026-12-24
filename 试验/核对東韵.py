"""核对東韵的连续录文和原栏位置。"""
import csv,json
from pathlib import Path
from 录文格式 import read_gy
from 构建 import unpoint, ROOT, glyphs, layout
OUT=Path(__file__).parent/"東韵"
def reconstruct():
    # 仅依赖基础文本、差异和栏界，不读取分叶录文。
    patches=json.loads((OUT/'東-录文差异.json').read_text(encoding='utf8'))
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
