from pathlib import Path
import runpy
runpy.run_path('edit.py')
s=Path('optimized.html').read_text()
assert s.count('1.26.44')==3
Path('web45.html').write_text(s.replace('1.26.44','1.26.45').replace('橋の配置操作と街の表示を改善','起動と4倍速の引っかかりを軽減'))
