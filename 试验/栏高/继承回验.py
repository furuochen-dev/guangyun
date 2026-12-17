"""从根目录运行 python3 -B 试验/栏高/继承回验.py。"""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
sys.path.insert(0,'.')
from 构建 import COVERS,layout, read_book, sources
from 录文格式 import read_gy

book=read_book(sources())
assert book['011R'].styles==[('grid',40)]*5+[('flex',27)]*5
assert book['011L'].styles==[('flex',27)]*10
assert book['065R'].styles==[('flex',27)]*5+[('grid',32)]*5
previous=None
for tag in sorted(set(book)|set(COVERS),key=lambda t:(t[:-1],t[-1]=='L')):
    if tag in COVERS:
        previous=None
        continue
    for mode,rows in book[tag].styles:
        if mode=='grid' and previous is not None:
            assert rows==previous,(tag,rows,previous)
        previous=rows if mode=='grid' else None
with TemporaryDirectory() as d:
    files={tag:Path(d)/(tag+'.gy') for tag in ['002R','001L','001R']}
    files['001R'].write_text('@右\n!grid 38\n'+'字\n'*10)
    files['001L'].write_text('@左\n\n!flex 31\n'+'字[小|字]\n'*9)
    files['002R'].write_text('@次右\n'+'字\n'*10)
    pages=read_book(files)
    assert pages['001L'].styles==[('grid',38)]+[('flex',31)]*9
    assert pages['002R'].styles==[('flex',31)]*10
    assert read_gy(files['001L'])[1:]==pages['001L'].lines
    h,col=layout(pages['001L'].lines[1],active=True,rows=pages['001L'].styles[1][1])
    assert h==31 and '--big:30;--small:1;' in col
    for directive in ('','!flex 0\n','!grid x\n','!wrong 3\n'):
        files['001R'].write_text('@右\n'+directive+'字\n'*10)
        try:read_book(files)
        except ValueError:continue
        raise AssertionError(directive)
print('跨页继承、空栏、切换、可变栏高与错误指令检查通过')
