import cv2,numpy as np,glob,os
from PIL import Image,ImageDraw,ImageFont
a=np.mean([cv2.imread(f'sb{i}.png').astype('f4') for i in range(12)],0).astype('u1');cv2.imwrite('a_monta.png',a)
N=[('a_vazio.png','1. Tela vazia'),('a_monta.png','2. Os pedaços explodem'),('p_gelo.png','3. Gelo'),('p_tecido.png','4. Tecido na neve'),('p_cavalos.png','5. Cavalos na poeira'),('p_espaco.png','6. O astronauta é o pingo do i'),('a_fim.png','7. "edito" vira o seu @')]
w,h,g=720,1280,28;P=Image.new('RGB',(4*w+5*g,2*(h+74)+g),(11,10,16));d=ImageDraw.Draw(P);f=ImageFont.truetype('../pf/txt/montserrat-latin-wght-normal.woff2',32);f.set_variation_by_axes([600])
for i,(p,t) in enumerate(N):
    c,l=(i,0) if i<4 else (i-4,1);x=g+c*(w+g)+(0 if l==0 else (w+g)//2);y=g+l*(h+74);P.paste(Image.open(p).convert('RGB').resize((w,h),Image.LANCZOS),(x,y));d.text((x+4,y+h+12),t,font=f,fill=(245,245,240))
P.save('prancha.jpg',quality=92);[os.remove(p) for p in glob.glob('sb*.png')]
