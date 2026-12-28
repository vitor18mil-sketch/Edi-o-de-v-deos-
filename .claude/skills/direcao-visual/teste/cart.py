from cores import T
uso=['carro, app, evento, noite','lançamento, jovem, ousado','oficina, esporte, corrida','café, beleza, luxo quente','marca, aula, frase forte','viagem, história, moda','saúde, pet, comida leve','nossos vídeos']
css='''@font-face{font-family:M;src:url(montserrat.woff2);font-weight:100 900}@font-face{font-family:P;src:url(playfair-display-latin-400-italic.woff2)}
*{box-sizing:border-box;margin:0}body{width:1080px;background:#F1E6D0;font-family:M;color:#17130F}h1{font-weight:800;font-size:66px;line-height:1.02;letter-spacing:-2px}h1 i{font-family:P;font-weight:400;color:#E8442A;letter-spacing:-1px}
.t{position:relative;overflow:hidden}.t img{position:absolute;left:0;width:100%}.n{position:absolute;left:26px;top:22px;font-weight:800;font-size:34px;letter-spacing:-.5px}.u{position:absolute;left:27px;top:66px;font-weight:600;font-size:22px}.b{display:flex;height:52px;font-size:19px;font-weight:700}.b div{display:flex;align-items:center;padding-left:14px}'''
def Yc(h):return sum(int(h[i:i+2],16)*w for i,w in((1,.3),(3,.59),(5,.11)))
tx=lambda h:'#111' if Yc(h)>140 else '#fff'
g=''
for i,(n,a,b,c) in enumerate(T):
    g+=f'<div><div class=t style="height:410px"><img src=r{i}.png style="top:-90px"><div class=n style="color:{tx(a)}">{n}</div><div class=u style="color:{tx(a)}">{uso[i]}</div></div><div class=b><div style="background:{a};color:{tx(a)};width:46%">{a}</div><div style="background:{b};color:{tx(b)};width:29%">{b}</div><div style="background:{c};color:{tx(c)};width:25%">{c}</div></div></div>'
open('p1.html','w').write(f'<meta charset=utf8><style>{css}.g{{display:grid;grid-template-columns:1fr 1fr;gap:14px;padding:0 24px 28px}}</style><div style="padding:44px 30px 32px"><h1>8 trios de cor <i>prontos</i></h1></div><div class=g>{g}</div>')
def par(i):
    n,a,b,c=T[i];k=tx(a);L=lambda s,t,cor:f'<div class=t style="height:560px;background:{a}"><img src={s} style="bottom:0"><div style="position:absolute;top:30px;left:0;width:100%;text-align:center;font-weight:800;font-size:58px;letter-spacing:-2px;color:{b if i!=9 else k}">{t} <span style="color:{cor}">cores</span></div></div>'
    return L(f'r{i}d.png','2',b)+L(f'r{i}.png','3',c)
r=''.join(f'<div style="flex:{w};background:{c};color:{t};padding:26px 22px;min-width:0"><b style="font-size:46px;font-weight:800;letter-spacing:-1px">{p}</b><br><span style="font-size:24px;font-weight:600;line-height:1.25;display:block;margin-top:4px">{d}</span></div>' for w,c,t,p,d in((60,'#06252F','#fff','cerca de 70%','fundo: manda no clima'),(27,'#F2D9BC','#111','20%','objeto e letra'),(20,'#FF7A2E','#111','10%','luz e palavra')))
open('p2.html','w').write(f'<meta charset=utf8><style>{css}</style><div style="padding:48px 40px 34px"><h1>A terceira cor<br>entra como <i>luz</i></h1></div><div style="display:grid;grid-template-columns:1fr 1fr">{par(0)}{par(1)}</div><div style="display:flex">{r}</div>')
