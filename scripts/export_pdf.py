# Bundles the card images into one PDF per version, one card per page (4:5),
# for LinkedIn document carousels. Run from scripts/: python3 export_pdf.py
import glob
from PIL import Image
for src, out in (('../social/[0-9]*.png', '../social/pdf/buffalo-311-wrapped-classic.pdf'),
                 ('../social/royal/[0-9]*.png', '../social/pdf/buffalo-311-wrapped-royal.pdf')):
    pages = [Image.open(f).convert('RGB') for f in sorted(glob.glob(src))]
    pages[0].save(out, save_all=True, append_images=pages[1:], resolution=144, quality=95)
    print(out, len(pages), 'pages')
