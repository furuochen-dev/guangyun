"""从韵典提取正文，用于检测漏字、重字。"""
from pathlib import Path
import re
def num(i):
 d='〇一二三四五六七八九'
 if i<10:return d[i]
 if i>=100:return d[i//100]+'百'+('〇' if 0<i%100<10 else '')+(num(i%100) if i%100 else '')
 return (d[i//10] if i>=20 else '')+'十'+(d[i%10] if i%10 else '')
def source(v):
 chars=[]
 n=0;k=0
 for line in Path('基础文本/韵典.txt').read_text().splitlines():
    if line.startswith('#'):
        if line[1] in '東先董送屋':k+=1;n=0
        n+=1
        if k!=v or v==1 and n<3:continue
        chars.extend(num(n))
    elif k==v and (v>1 or n>=3):
        line=re.sub(r'^(?:[a-zA-Z0-9_$@]{3}..)+','',line)
        while re.search('（[^（）]*）',line):line=re.sub('（[^（）]*）','',line)
        for item in line.split('|'):
            chars.extend(re.sub('[a-z]','',item))
 return ''.join(chars)
