import pypdfium2 as pdfium
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
F=lambda n,s: ImageFont.truetype(f"fonts/{n}.ttf",s)
GOLD=(207,174,107)
def shade(im,top=.35,bot=.85):
    im=ImageEnhance.Color(im).enhance(.85); g=Image.new("L",(1,im.height))
    for y in range(im.height):
        t=y/im.height; a=top+(bot-top)*max(0,(t-.3)/.7); g.putpixel((0,y),int(255*a))
    return Image.composite(Image.new("RGB",im.size,"black"),im,g.resize(im.size))
def center(d,y,text,font,fill,W):
    for line in text.split("\n"):
        w=d.textlength(line,font=font); d.text(((W-w)/2,y),line,font=font,fill=fill); y+=font.size*1.25
    return y
W=[(205449,"DISCIPLINA HOJE.\nLIBERDADE AMANHÃ."),(354680,"NINGUÉM VEM\nTE SALVAR.\nENTÃO VAI."),(220753,"CONSTÂNCIA\nVENCE TALENTO."),
   (382389,"FAÇA EM SILÊNCIO.\nDEIXE O RESULTADO\nFALAR."),(200692,"LUXO É\nCONSEQUÊNCIA.")]
for i,(pid,txt) in enumerate(W,1):
    im=shade(Image.open(f"img/{pid}.jpg").convert("RGB").resize((1080,1920)),.3,.8); d=ImageDraw.Draw(im)
    # sombra
    sh=Image.new("RGBA",im.size,(0,0,0,0)); sd=ImageDraw.Draw(sh); center(sd,1180,txt,F("Cinzel-700",76),(0,0,0,220),1080)
    im.paste(sh.filter(ImageFilter.GaussianBlur(8)),(0,4),sh.filter(ImageFilter.GaussianBlur(8)))
    y=center(d,1180,txt,F("Cinzel-700",76),"white",1080)
    center(d,y+40,"META • PLANO • EXECUÇÃO",F("Montserrat-600",26),GOLD,1080)
    im.save(f"out/wall/Wallpaper_{i:02d}.jpg",quality=92)
# mockups
pdf=pdfium.PdfDocument("out/dark.pdf")
def pg(i,w): im=pdf[i].render(scale=2).to_pil(); return im.resize((w,int(w*im.height/im.width)),Image.LANCZOS)
def card(im,ang):
    a=im.convert("RGBA"); s=Image.new("RGBA",(a.width+80,a.height+80),(0,0,0,0)); sd=ImageDraw.Draw(s)
    sd.rectangle((40,40,40+a.width,40+a.height),fill=(0,0,0,200)); s=s.filter(ImageFilter.GaussianBlur(18)); s.paste(a,(30,30),a)
    return s.rotate(ang,expand=True,resample=Image.BICUBIC)
bg=shade(Image.open("img/296958.jpg").convert("RGB").resize((1080,1920)).crop((0,285,1080,1635)).filter(ImageFilter.GaussianBlur(14)),.75,.9)
m=bg.convert("RGBA")
for i,ang,x,y in [(23,-9,80,330),(20,8,500,330),(0,0,270,250)]:
    c=card(pg(i,470),ang); m.alpha_composite(c,(x,y))
d=ImageDraw.Draw(m)
center(d,60,"PLANNER 2027",F("Montserrat-700",34),GOLD,1080)
center(d,110,"META • PLANO • EXECUÇÃO",F("Cinzel-900",62),"white",1080)
center(d,1150,"38 PÁGINAS  •  CLICÁVEL E PREENCHÍVEL\nNO CELULAR, TABLET OU IMPRESSO  •  NÃO DATADO",F("Montserrat-600",28),"white",1080)
center(d,1250,"+ DESAFIO 31 DIAS + 5 WALLPAPERS",F("Montserrat-800",34),GOLD,1080)
m.convert("RGB").save("out/mock/Mockup_Feed_1080x1350.jpg",quality=92)
# story: grade de páginas
st=shade(Image.open("img/354680.jpg").convert("RGB").resize((1080,1920)).filter(ImageFilter.GaussianBlur(16)),.8,.92).convert("RGBA")
d=ImageDraw.Draw(st); center(d,120,"POR DENTRO DO PLANNER",F("Montserrat-700",32),GOLD,1080)
center(d,170,"META • PLANO\n• EXECUÇÃO •",F("Cinzel-900",70),"white",1080)
idx=[5,8,12,17,21,23,34,35,3]
for k,i in enumerate(idx):
    p=pg(i,300).convert("RGBA"); st.alpha_composite(p,(45+(k%3)*340,420+(k//3)*450))
center(d,1810,"LINK NA BIO  →  @MPX.CLUB",F("Montserrat-800",34),GOLD,1080)
st.convert("RGB").save("out/mock/Mockup_Story_1080x1920.jpg",quality=92)
print("ok")
