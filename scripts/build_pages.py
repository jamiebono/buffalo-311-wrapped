# Inlines the JSON into the story sources. Run from scripts/: python3 build_pages.py
from pathlib import Path
R=lambda p:open(p,encoding='utf-8').read()
W=lambda p,t:open(p,'w',encoding='utf-8',newline='\n').write(t)
j=lambda p:R(p).replace('</','<\\/')
w,h=j('../data/wrapped.json'),j('../data/hoods.json')
Path('../classic').mkdir(exist_ok=True)
W('../classic/index.html',R('../src/page.html').replace('__DATA__',w))
W('../v2/index.html',R('../src/page_v2.html').replace('__DATA__',w).replace('__HOODS__',h))
