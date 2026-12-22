"""只读测试，参考 https://ctext.org/text.pl?node=288031&if=gb 的東韵，离线运行。"""
import csv
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 构建 import layout, explicit, ROOT
from 核对東韵 import OUT, reconstruct, verify

for short, long in [('[甲乙丙]', '[甲乙|丙]'), ('[𥭗乙]', '[𥭗|乙]'),
                    ('[甲\U000E0100乙丙]', '[甲\U000E0100乙|丙]'), ('[甲]', '[甲|]')]:
    assert explicit(short) == long
    assert layout(short) == layout(long)
assert layout('[白皃|出聲譜]') != layout('[白皃出聲譜]')
for invalid in ['[]','[|]','[甲|乙|丙]','[甲','甲]','○','○[乙]']:
    try:
        layout(invalid)
    except ValueError:
        continue
    raise AssertionError(invalid)
with (OUT/'東.tsv').open(encoding='utf8') as f:
    rows=list(csv.DictReader(f,delimiter='\t'))
assert len(rows)==len({r['条目节点'] for r in rows})==357
assert rows[120]['条目节点']=='317450'
stream=''.join(('○' if r['序号']=='1' else '')+r['字头']+'['+r['净注']+']' for r in rows)
assert stream.count('○')==34 and stream==(OUT/'東.gy').read_text(encoding='utf8').strip()
actual=reconstruct()
verify(actual)
assert actual['016R-02'].endswith('𥭗') and actual['016R-03'].startswith('[車軬]篷')
assert actual['016R-06'].endswith('㬝[㬝白皃|出聲譜]')
print('语法、357 条连续录文、101 栏字位与跨栏断点验证通过')
