"""Build a standalone notebook import and files to stage in a sandbox."""
from pathlib import Path
import json
import shutil

root = Path(__file__).resolve().parent
out = root/'dist'
release = out/'Files/fabric-native'
for file in [root/'fabric/Bronze.Lakehouse/shortcuts.metadata.json',
             root/'silver/shared/runtime.py', *sorted((root/'silver/transformations').glob('*.sql'))]:
    dst = release/file.relative_to(root)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(file, dst)
source = (root/'fabric/ExecuteSilver.Notebook/notebook-content.py').read_text()
parts = source.split('# PARAMETERS CELL ********************')[1].split('# CELL ********************')
cells = []
for index, part in enumerate(parts):
    code = part.strip()+'\n'
    compile(code, 'ExecuteSilver', 'exec')
    cells.append(dict(cell_type='code', source=code.splitlines(True), outputs=[],
                      execution_count=None, metadata={'tags':['parameters']} if not index else {}))
notebook = dict(cells=cells, nbformat=4, nbformat_minor=2,
                metadata=dict(kernelspec=dict(name='synapse_pyspark',display_name='Synapse PySpark',language='python')))
(out/'ExecuteSilver.ipynb').write_text(json.dumps(notebook,indent=2)+'\n')
print('Built', out)
