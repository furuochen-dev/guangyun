"""python3 提取東韵.py [本地网页]。不传路径时下载指定的「東」韵页。"""
import csv
import re
import sys
from html import unescape
from pathlib import Path
from urllib.request import urlopen
from 构建 import ROOT

URL = 'https://ctext.org/text.pl?node=288031&if=gb'
OUT = ROOT / '基础文本'
PUNCT = str.maketrans('', '', '。，：《》、；！？「」『』')


def extract(source):
    # 网页用 comm 节点标记篇题、小韵和条目。仅取中文单元格。
    blocks = re.findall(r'<div id="comm(\d+)"></div>(.*?)</td>', source, re.S)
    if [int(k) for k, _ in blocks] != [*range(288031, 288163), 317450, *range(288163, 288422)]:
        raise ValueError('页面结构、节点范围或完整性有变化，请检查原网页')
    groups = []
    for k, raw in blocks[1:]:
        if raw.startswith('<table'):
            groups.append((k, []))
            continue
        text = unescape(re.sub(r'<[^>]*>', '', raw)).strip()
        head, sep, note = text.partition('：')
        if not sep or len(head) != 1 or not note or not groups:
            raise ValueError(f'无法解析节点 {k}')
        groups[-1][1].append((k, head, note))
    if len(groups) != 34 or any(not items for _, items in groups):
        raise ValueError('小韵分组有变化，请复核')
    return groups


def generate(groups):
    entries = [['小韵节点','小韵','反切','序号','条目节点','字头','原注','净注','原文链接']]
    sections = []
    for gid, items in groups:
        _, first, note = items[0]
        cuts = re.findall(r'([^，。：、]{2})切', note)
        if not cuts:
            raise ValueError(f'{gid} 缺反切')
        parts = []
        for num, (k, head, raw) in enumerate(items, 1):
            clean = raw.translate(PUNCT)
            if not clean.isalpha():
                raise ValueError(f'{k} 含未处理的标记')
            entries.append([gid, first, cuts[0], num, k, head, raw, clean, URL+'#n'+k])
            parts.append(f'{head}[{clean}]')
        sections.append('○' + ''.join(parts))
    OUT.mkdir(exist_ok=True)
    with (OUT/'東.tsv').open('w',encoding='utf8',newline='') as f:
        csv.writer(f,delimiter='\t',lineterminator='\n').writerows(entries)
    (OUT/'東.gy').write_text(''.join(sections)+'\n', encoding='utf8')
    print(len(groups), '小韵', len(entries)-1, '条', ''.join(g[1][0][1] for g in groups))


if __name__ == '__main__':
    if len(sys.argv)>1:
        source = Path(sys.argv[1]).read_text(encoding='utf8')
    else:
        with urlopen(URL,timeout=30) as response:
            source = response.read().decode('utf8')
    generate(extract(source))
