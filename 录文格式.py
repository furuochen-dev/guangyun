"""按书影次序读取 .gy，版式指令不占栏，页题不改变版式。"""
from dataclasses import dataclass
import re


@dataclass
class Leaf:
    title: str
    lines: list
    styles: list


def read_gy(path):
    """供仅按栏号校读的工具使用，保留第 0 行页题。"""
    return [s for s in path.read_text(encoding='utf8').splitlines() if not s.startswith('!')]


def read_book(files):
    book = {}
    style = None
    for tag in sorted(files, key=lambda t:(t[:-1], t[-1]=='L')):
        path = files[tag]
        raw = path.read_text(encoding='utf8').splitlines()
        if not raw or not re.fullmatch(r'@[^@\s]+', raw[0]):
            raise ValueError(f'{path} 首行只寫 @頁題')
        lines, styles = [], []
        for i, line in enumerate(raw[1:], 2):
            if line.startswith('!'):
                m = re.fullmatch(r'!(grid|flex) +([1-9][0-9]*)', line)
                if not m:
                    raise ValueError(f'{path}:{i} 版式指令錯誤 {line}')
                style = (m[1], int(m[2]))
                continue
            if style is None:
                raise ValueError(f'{path}:{i} 全書首欄前須先聲明 !grid 或 !flex')
            if line.startswith('@'):
                raise ValueError(f'{path}:{i} 頁題只能在首行')
            lines.append(line)
            styles.append(style)
        if len(lines) != 10:
            raise ValueError(f'{path} 需要十欄錄文，實有 {len(lines)} 欄')
        book[tag] = Leaf(raw[0][1:], lines, styles)
    return book
