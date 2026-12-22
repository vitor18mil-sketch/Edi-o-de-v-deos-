import subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=540,960
F=lambda s:ImageFont.truetype('montserrat-800.ttf',s)
src='video-cru.mp4'
p=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-vf','scale=720:1280','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W*2}x{H}','-r','24000/1001','-i','-','-c:v','libx264','-crf','25','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart','-an','antes-depois.mp4'],stdin=subprocess.PIPE)
# plano: inicio, zoom, centro x, centro y
cortes=[(0,1.0,.5,.5),(1.7,1.45,.45,.47),(3.5,1.0,.5,.5),(5.2,1.6,.42,.72),(6.9,1.25,.45,.5),(8.4,1.05,.5,.5)]
falas=[(.15,1.7,[('CAFÉ',.15,'#F5F5F0'),('PASSADO',.5,'#F5F5F0')]),(1.7,3.5,[('NA HORA',1.75,'#F5F5F0')]),
(3.5,5.2,[('O CHEIRO',3.55,'#F5F5F0'),('CHEGA ANTES',3.95,'#F5F5F0')]),(5.2,6.9,[('QUENTINHO',5.25,'#F5F5F0')]),(6.9,8.4,[('SÓ FALTA',6.95,'#F5F5F0'),('VOCÊ',7.35,'#F5F5F0')])]
def grade(a):
    im=Image.fromarray(a).filter(ImageFilter.MedianFilter(3)); x=np.asarray(im).astype(np.float32)/255
    x=np.clip((x-.07)/.70,0,1); x=x**.95
    g=x.mean(2,keepdims=True); x=g+(x-g)*1.55
    x*=np.array([1.07,1.0,.92]); x=np.clip(x,0,1); x=x*x*(3-2*x)*.55+x*.45
    return Image.fromarray((x*255).astype('uint8')).filter(ImageFilter.UnsharpMask(2,70,2))
i=0
while True:
    b=p.stdout.read(720*1280*3)
    if len(b)<720*1280*3:break
    a=np.frombuffer(b,'uint8').reshape(1280,720,3); t=i*1001/24000
    c=[k for k in cortes if k[0]<=t][-1]; z=c[1]*(1+.025*(t-c[0]))+.10*max(0,1-(t-c[0])/.2)**2
    w,h=720/z,1280/z; x=min(max(c[2]*720-w/2,0),720-w); y=min(max(c[3]*1280-h/2,0),1280-h)
    e=grade(a).resize((W,H),Image.LANCZOS,box=(x,y,x+w,y+h)); d=ImageDraw.Draw(e)
    for s,f,ps in falas:
        if s<=t<f:
            yy=600
            for tx,ts,col in ps:
                if t>=ts:
                    k=min(1,(t-ts)/.12); sz=66
                    while F(sz).getlength(tx)>285:sz-=2
                    ft=F(max(8,int(sz*(1.25-.25*k)))); l=ft.getlength(tx)
                    cx=W-40-F(sz).getlength(tx)/2
                    d.rounded_rectangle((cx-l/2-20,yy,cx+l/2+20,yy+sz*1.32),12,fill='#7A36FF' if tx in('PASSADO','NA HORA','CHEGA ANTES','QUENTINHO','VOCÊ') else '#0B0A10')
                    d.text((cx,yy+sz*.66),tx,font=ft,fill=col,anchor='mm')
                yy+=98
    if t>=8.4:
        k=min(1,(t-8.4)/.15); ft=F(int(40*(1.2-.2*k))); l=ft.getlength('PEÇA O SEU')
        cx=W-54-F(40).getlength('PEÇA O SEU')/2; d.rounded_rectangle((cx-l/2-34,636,cx+l/2+34,724),44,fill='#FFD60A'); d.text((cx,680),'PEÇA O SEU',font=ft,fill='#0B0A10',anchor='mm')
    r=Image.fromarray(a).resize((W,H),Image.LANCZOS); s=Image.new('RGB',(W*2,H)); s.paste(r,(0,0)); s.paste(e,(W,0)); o.stdin.write(s.tobytes()); i+=1
o.stdin.close();o.wait();print(i)
