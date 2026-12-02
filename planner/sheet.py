import pypdfium2 as pdfium, sys
from PIL import Image
pdf=pdfium.PdfDocument(sys.argv[1]); out=sys.argv[2]; idx=[int(x) for x in sys.argv[3].split(',')]
ims=[pdf[i].render(scale=float(sys.argv[4]) if len(sys.argv)>4 else 1.2).to_pil() for i in idx]
w,h=ims[0].size; cols=min(4,len(ims)); rows=(len(ims)+cols-1)//cols
s=Image.new('RGB',(w*cols,h*rows),'gray')
for i,im in enumerate(ims): s.paste(im,((i%cols)*w,(i//cols)*h))
s.save(out,quality=85)
