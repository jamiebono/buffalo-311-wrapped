# Inlines the JSON into the story sources. Run from scripts/: python3 build_pages.py
from pathlib import Path
j=lambda p:open(p).read().replace('</','<\\/')
w,h=j('../data/wrapped.json'),j('../data/hoods.json')
Path('../classic').mkdir(exist_ok=True)
open('../classic/index.html','w').write(open('../src/page.html').read().replace('__DATA__',w))
open('../v2/index.html','w').write(open('../src/page_v2.html').read().replace('__DATA__',w).replace('__HOODS__',h))
