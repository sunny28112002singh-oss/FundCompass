"""Netlify build: gate public staging until publisher confirms underlying data rights."""
import os, pathlib, shutil, sys
root=pathlib.Path(__file__).resolve().parents[1]
if os.environ.get('DATA_RIGHTS_CONFIRMED')!='true':
    sys.exit('Public deployment blocked: confirm rights to use and redistribute all data first. Set DATA_RIGHTS_CONFIRMED=true only after obtaining permission.')
dist=root/'dist'
if dist.exists():shutil.rmtree(dist)
dist.mkdir()
shutil.copy(root/'index.html',dist/'index.html')
for name in ('assets','data'):shutil.copytree(root/name,dist/name)
