#!/usr/bin/env python3
"""Gera o HTML do planner META • PLANO • EXECUÇÃO (tema escuro digital ou claro p/ impressão)."""
import base64, io, math, os, sys
from PIL import Image, ImageEnhance

THEME = sys.argv[1]            # "dark" ou "light"
OUT = sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
DARK = THEME == "dark"


def img(id_, w=1100):
    im = Image.open(f"{HERE}/img/{id_}.jpg").convert("RGB")
    im = ImageEnhance.Color(im).enhance(0.7)
    h = int(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    # escurecimento "assado" na foto (sem transparência no PDF: alguns leitores de celular erram)
    stops = [(0, .35), (.35, .15), (.72, .85), (1, 1)]
    mask = Image.new("L", (1, h))
    for y in range(h):
        t = y / (h - 1)
        for (t0, a0), (t1, a1) in zip(stops, stops[1:]):
            if t0 <= t <= t1:
                a = a0 + (a1 - a0) * (t - t0) / (t1 - t0); break
        mask.putpixel((0, y), int(255 * a))
    im = Image.composite(Image.new("RGB", (w, h), "black"), im, mask.resize((w, h)))
    b = io.BytesIO(); im.save(b, "JPEG", quality=78)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def font(name):
    return "data:font/ttf;base64," + base64.b64encode(open(f"{HERE}/fonts/{name}.ttf", "rb").read()).decode()


C = dict(bg="#0b0b0c", card="#141417", line="#404042", faint="#1f1f21",
         text="#f3f3f3", muted="#a3a3a3", gold="#cfae6b") if DARK else \
    dict(bg="#ffffff", card="#f6f6f6", line="#c9c9c9", faint="#eeeeee", text="#141414", muted="#6b6b6b", gold="#8f6d2c")

css = f"""
@font-face{{font-family:Cinzel;font-weight:500;src:url({font('Cinzel-500')})}}
@font-face{{font-family:Cinzel;font-weight:700;src:url({font('Cinzel-700')})}}
@font-face{{font-family:Cinzel;font-weight:900;src:url({font('Cinzel-900')})}}
@font-face{{font-family:Mont;font-weight:300;src:url({font('Montserrat-300')})}}
@font-face{{font-family:Mont;font-weight:400;src:url({font('Montserrat-400')})}}
@font-face{{font-family:Mont;font-weight:500;src:url({font('Montserrat-500')})}}
@font-face{{font-family:Mont;font-weight:600;src:url({font('Montserrat-600')})}}
@font-face{{font-family:Mont;font-weight:700;src:url({font('Montserrat-700')})}}
@font-face{{font-family:Mont;font-weight:800;src:url({font('Montserrat-800')})}}
@page{{size:A4;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{background:{C['bg']};color:{C['text']};font-family:Mont;font-weight:400;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
a{{color:inherit;text-decoration:none}}
.page{{width:210mm;height:297mm;position:relative;overflow:hidden;page-break-after:always;padding:16mm 15mm 13mm;background:{C['bg']};display:flex;flex-direction:column}}
.nav{{position:absolute;top:0;left:0;right:0;height:9mm;display:flex;justify-content:center;gap:0;border-bottom:1px solid {C['faint']};font-size:7.6pt;letter-spacing:1.2px;font-weight:600}}
.nav a{{padding:3.2mm 2.6mm 0;color:{C['muted']}}}
.nav a.on{{color:{C['gold']}}}
.foot{{position:absolute;bottom:5mm;left:15mm;right:15mm;display:flex;justify-content:space-between;font-size:7.8pt;color:{C['muted']};letter-spacing:2px}}
.kick{{font-size:9.0pt;letter-spacing:4px;color:{C['gold']};font-weight:700;text-transform:uppercase}}
h1{{font-family:Cinzel;font-weight:700;font-size:25pt;letter-spacing:1.5px;line-height:1.1;margin:1.5mm 0 1.5mm}}
h2{{font-family:Cinzel;font-weight:700;font-size:12pt;letter-spacing:1px;margin-bottom:2mm}}
.sub{{font-size:10.8pt;color:{C['muted']};line-height:1.45;margin-bottom:5mm}}
.lbl{{font-size:8.4pt;letter-spacing:2.2px;font-weight:700;text-transform:uppercase;color:{C['gold']};margin-bottom:1.5mm}}
.box{{border:1px solid {C['line']};border-radius:2.5mm;padding:3.5mm 4mm}}
.u{{display:inline-block;height:4.2mm;border-bottom:1px solid {C['line']};vertical-align:baseline}}
.ln{{border-bottom:1px solid {C['line']};height:8mm}}
.grid{{display:grid;gap:3.5mm}}
.g2{{grid-template-columns:1fr 1fr}} .g3{{grid-template-columns:1fr 1fr 1fr}} .g4{{grid-template-columns:repeat(4,1fr)}}
.grow{{flex:1}}
.chk{{display:inline-block;width:3.6mm;height:3.6mm;border:1px solid {C['line']};border-radius:.8mm;vertical-align:middle}}
.cover,.divider{{padding:0;justify-content:flex-end}}
.bgimg{{position:absolute;inset:0;background-size:cover;background-position:center}}
.over{{position:relative;padding:0 16mm 22mm;color:#fff}}
.big{{font-family:Cinzel;font-weight:900;font-size:44pt;line-height:1.02;letter-spacing:2px}}
.dot{{color:{'#cfae6b'}}}
table{{width:100%;border-collapse:collapse;font-size:9.6pt}}
td,th{{border:1px solid {C['line']};height:7.2mm;padding:0 2mm;text-align:left}}
th{{font-size:7.8pt;letter-spacing:1.5px;color:{C['gold']};font-weight:700}}
.ht{{table-layout:fixed}} .ht td,.ht th{{padding:0;text-align:center;height:7mm;font-size:7.0pt}}
.ht td.h{{text-align:left;padding-left:1.5mm;width:30mm;font-size:8.4pt}}
.cal{{display:grid;grid-template-columns:repeat(7,1fr);border-top:1px solid {C['line']};border-left:1px solid {C['line']}}}
.cal div{{border-right:1px solid {C['line']};border-bottom:1px solid {C['line']};height:14mm;font-size:7.2pt;padding:1mm;color:{C['muted']}}}
.cal div.hd{{height:5.5mm;text-align:center;font-weight:700;letter-spacing:1.5px;color:{C['gold']}}}
.quote{{font-family:Cinzel;font-weight:700;font-size:13.2pt;text-align:center;letter-spacing:1px;color:{C['gold']};margin-top:3mm}}
.d31{{display:grid;grid-template-columns:repeat(4,1fr);gap:2.4mm}}
.d31 div{{border:1px solid {C['line']};border-radius:2mm;height:26.6mm;padding:2mm 2.5mm;font-size:8.9pt;line-height:1.3;position:relative}}
.d31 b{{display:block;font-family:Cinzel;font-size:13pt;color:{C['gold']};margin-bottom:.8mm}}
.d31 .chk{{position:absolute;right:2mm;top:2.3mm}}
.cells{{display:grid;grid-template-columns:repeat(10,1fr);gap:1.6mm}}
.cells div{{height:11.3mm;border:1px solid {C['line']};border-radius:1mm;font-size:7.2pt;color:{C['muted']};display:flex;align-items:center;justify-content:center}}
.mtabs{{position:absolute;right:0;top:30mm;display:flex;flex-direction:column;gap:1mm}}
.mtabs a{{font-size:7.6pt;font-weight:700;width:7mm;padding:1.6mm 0;text-align:center;background:{C['card']};color:{C['muted']};border-radius:1.5mm 0 0 1.5mm}}
.mtabs a.on{{background:{C['gold']};color:#000}}
.toc a{{display:flex;justify-content:space-between;border-bottom:1px solid {C['faint']};padding:3.3mm 0;font-size:12.0pt}}
.toc a span:last-child{{color:{C['gold']};font-weight:700}}
.step{{display:flex;gap:4mm;align-items:flex-start;margin-bottom:5mm}}
.step .n{{font-family:Cinzel;font-weight:900;font-size:22pt;color:{C['gold']};width:12mm}}
.step p{{font-size:10.8pt;line-height:1.5;color:{C['muted']}}}
.step h3{{font-size:12.0pt;letter-spacing:2px;margin-bottom:1mm}}
"""

NAV = [("INÍCIO", "indice"), ("METAS", "metas"), ("90 DIAS", "t1"), ("FINANÇAS", "financas"), ("HÁBITOS", "habitos"),
       ("31 DIAS", "d31"), ("MESES", "m1"), ("SEMANA", "semana"), ("DIA", "dia")]
pages = []
pno = [0]


def page(body, pid="", nav_on="", cls="", tabs_on=0, nofoot=False):
    pno[0] += 1
    nav = ""
    if DARK and "cover" not in cls:
        nav = '<div class="nav">' + "".join(
            f'<a href="#{a}" class="{"on" if a == nav_on else ""}">{n}</a>' for n, a in NAV) + "</div>"
    tabs = ""
    if DARK and tabs_on:
        tabs = '<div class="mtabs">' + "".join(
            f'<a href="#m{i}" class="{"on" if i == tabs_on else ""}">{i:02d}</a>' for i in range(1, 13)) + "</div>"
    foot = "" if nofoot else f'<div class="foot"><span>META • PLANO • EXECUÇÃO</span><span>{pno[0]:02d}</span></div>'
    pages.append(f'<section class="page {cls}" id="{pid}">{nav}{tabs}{body}{foot}</section>')


def lines(n, h=8):
    return '<div class="lns">' + "".join(f'<div style="height:{h}mm;border-bottom:1px solid {C["line"]}"></div>' for _ in range(n)) + '</div>'


def head(kick, title, sub=""):
    return f'<div class="kick">{kick}</div><h1>{title}</h1>' + (f'<div class="sub">{sub}</div>' if sub else "")


def divider(pid, num, title, text, photo):
    if DARK:
        body = f'''<div class="bgimg" style="background-image:url({img(photo)})"></div>
        <div class="over"><div class="kick" style="color:#cfae6b">PARTE {num}</div>
        <div class="big" style="font-size:58pt">{title}<span class="dot">.</span></div>
        <div style="font-size:13.2pt;margin-top:4mm;color:#ddd;line-height:1.5;max-width:140mm">{text}</div></div>'''
    else:
        body = f'''<div style="margin:auto 0 30mm"><div class="kick">PARTE {num}</div>
        <div class="big" style="font-size:58pt">{title}<span style="color:{C['gold']}">.</span></div>
        <div style="font-size:13.2pt;margin-top:4mm;color:{C['muted']};line-height:1.5;max-width:140mm">{text}</div></div>'''
    page(body, pid, cls="divider" if DARK else "", nofoot=DARK)


# ---------------- CAPA ----------------
if DARK:
    page(f'''<div class="bgimg" style="background-image:url({img(296958)})"></div>
    <div class="over"><div class="kick" style="color:#cfae6b">PLANNER DE ALTA PERFORMANCE • NÃO DATADO</div>
    <div class="big" style="margin-top:4mm">META<span class="dot">.</span><br>PLANO<span class="dot">.</span><br>EXECUÇÃO<span class="dot">.</span></div>
    <div style="font-size:13.2pt;margin:6mm 0 10mm;color:#ddd;letter-spacing:.5px">Disciplina hoje. Liberdade amanhã.</div>
    <div style="font-size:9.6pt;letter-spacing:2px;color:#bbb">ESTE PLANNER PERTENCE A</div>
    <div style="border-bottom:1px solid #9a9a9a;height:10mm;width:120mm"></div>
    <div style="margin-top:9mm;font-size:9.6pt;letter-spacing:4px;color:#cfae6b">@MPX.CLUB</div></div>''', "capa", cls="cover", nofoot=True)
else:
    page(f'''<div style="margin:auto 0 25mm"><div class="kick">PLANNER DE ALTA PERFORMANCE • NÃO DATADO</div>
    <div class="big" style="margin-top:4mm">META<span style="color:{C['gold']}">.</span><br>PLANO<span style="color:{C['gold']}">.</span><br>EXECUÇÃO<span style="color:{C['gold']}">.</span></div>
    <div style="font-size:13.2pt;margin:6mm 0 12mm;color:{C['muted']}">Disciplina hoje. Liberdade amanhã.</div>
    <div class="lbl">Este planner pertence a</div><div class="ln" style="width:120mm"></div>
    <div style="margin-top:9mm;font-size:9.6pt;letter-spacing:4px;color:{C['gold']}">@MPX.CLUB</div></div>''', "capa", nofoot=True)

# ---------------- BOAS-VINDAS ----------------
page(head("Comece aqui", "Boas-vindas ao seu próximo nível",
          "Este planner não foi feito para ficar bonito na gaveta. Foi feito para ser usado — riscado, preenchido, levado a sério. "
          "Ele é <b>não datado</b>: comece hoje, em qualquer mês, e use por 12 meses.") + '''
<div class="step"><div class="n">1</div><div><h3>META</h3><p>Descubra onde você está (Roda da Vida), desenhe a vida que quer construir e escolha <b>só 3 metas</b> para o ano. Menos metas, mais resultado.</p></div></div>
<div class="step"><div class="n">2</div><div><h3>PLANO</h3><p>Quebre cada meta em 4 blocos de 90 dias, organize seu dinheiro e defina os hábitos que vão te levar até lá.</p></div></div>
<div class="step"><div class="n">3</div><div><h3>EXECUÇÃO</h3><p>Comece pelo Desafio 31 Dias. Depois use as páginas mensais, semanais e diárias. Todo domingo: 15 minutos de revisão.</p></div></div>
<div class="box" style="margin-top:4mm"><div class="lbl">A regra de ouro</div>
<div style="font-family:Cinzel;font-size:15pt;font-weight:700;line-height:1.3">Nunca falhe dois dias seguidos.</div>
<div class="sub" style="margin:2mm 0 0">Errar um dia é normal. Errar dois é o começo de desistir. Se falhou ontem, hoje é inegociável.</div></div>
<div class="box" style="margin-top:4mm"><div class="lbl">Como usar no tablet ou celular</div>
<div class="sub" style="margin:0">Abra o PDF no GoodNotes, Notability, Samsung Notes, Xodo ou similar. Tudo é clicável: o menu do topo leva a cada seção e as abas laterais levam a cada mês. Para mais semanas e dias, duplique a página-modelo.</div></div>
''', "inicio")

# ---------------- ÍNDICE ----------------
toc = [("Contrato comigo", "contrato"), ("Roda da Vida", "roda"), ("A vida que eu vou construir", "visao"),
       ("Minhas 3 metas", "metas"), ("Meta 1 • 2 • 3 em detalhe", "meta1"), ("Planos de 90 dias (T1–T4)", "t1"),
       ("Raio-X financeiro", "financas"), ("Desafio da Reserva", "reserva"), ("Hábitos e identidade", "habitos"),
       ("Rotina de alta performance", "rotina"), ("Desafio 31 Dias", "d31"), ("12 meses", "m1"),
       ("Semana (modelo)", "semana"), ("Dia — Big 3 (modelo)", "dia"), ("Carta para o eu do futuro", "carta")]
page(head("Índice", "O mapa do seu ano", "Toque em qualquer item para ir direto à página.") +
     '<div class="toc">' + "".join(f'<a href="#{a}"><span>{n}</span><span>→</span></a>' for n, a in toc) + "</div>", "indice", "INÍCIO")

# ---------------- CONTRATO ----------------
page(head("Compromisso", "Contrato comigo", "Escreva à mão. Assine. Releia sempre que pensar em desistir.") + f'''
<div class="box grow" style="font-size:12.6pt;line-height:1.5;display:flex;flex-direction:column;gap:3.2mm">
<div style="display:flex;align-items:flex-end;gap:2mm"><span>Eu,</span><span class="ln" style="flex:1;height:7mm"></span></div>
<div>decido que este será o ano em que eu paro de adiar a minha vida.</div>
<div style="display:flex;align-items:flex-end;gap:2mm"><span>Eu me comprometo a</span><span class="ln" style="flex:1;height:7mm"></span></div>
<div class="ln" style="height:8mm"></div><div class="ln" style="height:8mm"></div>
<div style="display:flex;align-items:flex-end;gap:2mm"><span>Mesmo sem vontade, eu vou</span><span class="ln" style="flex:1;height:7mm"></span></div>
<div class="ln" style="height:8mm"></div>
<div style="display:flex;align-items:flex-end;gap:2mm"><span>Eu abro mão de</span><span class="ln" style="flex:1;height:7mm"></span></div>
<div class="ln" style="height:8mm"></div>
<div>Daqui a 12 meses, quero me olhar no espelho e saber que</div>
<div class="ln" style="height:8mm"></div><div class="ln" style="height:8mm"></div>
<div class="grid g2" style="margin-top:8mm"><div><div class="ln"></div><div class="lbl" style="margin-top:2mm">Assinatura</div></div>
<div><div class="ln"></div><div class="lbl" style="margin-top:2mm">Data</div></div></div>
<div class="quote" style="margin-top:auto;margin-bottom:4mm">Ninguém vem te salvar. Então vai.</div></div>''', "contrato")

divider("parte1", "01", "META", "Saiba exatamente onde você está e para onde vai. Quem não sabe o que quer, aceita qualquer coisa.", 354680)

# ---------------- RODA DA VIDA ----------------
areas = ["Finanças", "Carreira", "Saúde e corpo", "Mente", "Relacionamentos", "Família", "Lazer", "Propósito"]
cx = cy = 300; R = 230
svg = [f'<svg viewBox="-70 -10 740 620" style="width:150mm;height:126mm;display:block;margin:0 auto">']
for k in range(10, 0, -1):
    svg.append(f'<circle cx="{cx}" cy="{cy}" r="{R*k/10}" fill="none" stroke="{C["line"]}" stroke-width="{1.6 if k == 10 else .8}"/>')
for i, a in enumerate(areas):
    ang = -math.pi / 2 + i * 2 * math.pi / 8
    svg.append(f'<line x1="{cx}" y1="{cy}" x2="{cx+R*math.cos(ang)}" y2="{cy+R*math.sin(ang)}" stroke="{C["line"]}" stroke-width="1"/>')
    mid = ang + math.pi / 8
    tx, ty = cx + (R + 38) * math.cos(mid), cy + (R + 38) * math.sin(mid)
    svg.append(f'<text x="{tx}" y="{ty}" fill="{C["gold"]}" font-family="Mont" font-weight="700" font-size="18" text-anchor="middle" dominant-baseline="middle" letter-spacing="1">{a.upper()}</text>')
for k in (5, 10):
    svg.append(f'<text x="{cx+4}" y="{cy-R*k/10+12}" fill="{C["muted"]}" font-size="13" font-family="Mont">{k}</text>')
svg.append("</svg>")
page(head("Parte 01 • Meta", "Roda da Vida", "Pinte cada fatia de 0 (centro) a 10 (borda) conforme você está HOJE. As fatias mais vazias mostram onde agir primeiro.")
     + "".join(svg) + '<table style="margin-top:5mm"><tr><th>ÁREA</th><th style="width:22mm">HOJE</th><th style="width:22mm">DAQUI 1 ANO</th><th>O QUE VAI FAZER A NOTA SUBIR</th></tr>'
     + "".join(f"<tr><td>{a}</td><td></td><td></td><td></td></tr>" for a in areas) + "</table>", "roda", "METAS")

# ---------------- VISÃO ----------------
vis = ["Onde eu moro", "Quanto eu ganho por mês", "Como eu me sinto no meu corpo", "Quem está comigo",
       "O que eu conquistei", "A viagem que eu faço"]
page(head("Parte 01 • Meta", "A vida que eu vou construir",
          "Escreva no presente, como se já fosse verdade. Ou cole fotos — vale tudo que te faça sentir que é possível.")
     + '<div class="grid g2 grow" style="grid-template-rows:repeat(3,1fr)">' + "".join(
         f'<div class="box"><div class="lbl">{v}</div></div>' for v in vis) + '</div>'
     + f'<div class="box" style="margin-top:3.5mm"><div class="lbl">Minha frase de poder</div><div class="sub" style="margin:0 0 1mm">Ex.: “Eu sou uma pessoa disciplinada que cumpre o que promete.”</div>{lines(2)}</div>',
     "visao", "METAS")

# ---------------- 3 METAS ----------------
mcard = lambda n: f'''<div class="box grow" style="display:flex;flex-direction:column">
<div style="display:flex;align-items:baseline;gap:4mm"><span style="font-family:Cinzel;font-weight:900;font-size:26pt;color:{C['gold']}">{n}</span>
<span class="lbl" style="margin:0">Meta {n}</span><a href="#meta{n}" style="margin-left:auto;font-size:8.4pt;color:{C['muted']};letter-spacing:1.5px">DETALHAR →</a></div>
{lines(2, 9)}<div class="grid g3" style="margin-top:3mm;font-size:8.4pt;letter-spacing:1.5px;color:{C['muted']}">
<div>ÁREA: ____________</div><div>PRAZO: ___/___/____</div><div>NÚMERO: ___________</div></div></div>'''
page(head("Parte 01 • Meta", "Minhas 3 metas do ano",
          "Só três. Uma meta boa tem número e prazo: não é “ganhar mais”, é “ganhar R$ 5.000 por mês até junho”.")
     + f'<div style="display:flex;flex-direction:column;gap:4mm" class="grow">{mcard(1)}{mcard(2)}{mcard(3)}</div>', "metas", "METAS")

# ---------------- META DETALHADA ----------------
for n in (1, 2, 3):
    page(head(f"Parte 01 • Meta {n}", f"Meta {n} em detalhe") + f'''
<div class="box"><div class="lbl">A meta (o quê + número + prazo)</div>{lines(1)}</div>
<div class="grid g2" style="margin-top:3.5mm"><div class="box"><div class="lbl">Por que isso importa pra mim</div>{lines(3)}</div>
<div class="box"><div class="lbl">Como vou me sentir quando conseguir</div>{lines(3)}</div></div>
<div class="grid g2" style="margin-top:3.5mm"><div class="box"><div class="lbl">O que pode me travar</div>{lines(3)}</div>
<div class="box"><div class="lbl">Como vou vencer cada obstáculo</div>{lines(3)}</div></div>
<div class="lbl" style="margin-top:4.5mm">O plano em 4 blocos de 90 dias</div>
<div class="grid g4 grow">''' + "".join(f'<div class="box"><div class="lbl">T{t}</div></div>' for t in range(1, 5)) + f'''</div>
<div class="grid g2" style="margin-top:3.5mm"><div class="box"><div class="lbl">Primeiro passo (nas próximas 48h)</div>{lines(1)}</div>
<div class="box"><div class="lbl">Minha recompensa</div>{lines(1)}</div></div>
<div class="box" style="margin-top:3.5mm"><div class="lbl">Progresso — pinte a cada 10%</div>
<div style="display:grid;grid-template-columns:repeat(10,1fr);gap:1.5mm">''' + "".join(
        f'<div class="prg" style="height:7mm;border:1px solid {C["line"]};border-radius:1mm;font-size:7.2pt;color:{C["muted"]};display:flex;align-items:center;justify-content:center">{p*10}%</div>' for p in range(1, 11)) + "</div></div>",
         f"meta{n}", "METAS")

divider("parte2", "02", "PLANO", "Uma meta sem plano é só um desejo. Aqui você transforma o ano em blocos de 90 dias, organiza o dinheiro e escolhe os hábitos.", 336059)

# ---------------- 90 DIAS ----------------
for t in range(1, 5):
    rows = "".join(f'<tr><td style="width:15mm;color:{C["gold"]};font-weight:700">S{w:02d}</td><td></td><td style="width:10mm;text-align:center"><span class="chk"></span></td></tr>' for w in range(1, 13))
    page(head("Parte 02 • Plano", f"Plano de 90 dias — T{t}", "90 dias é tempo suficiente para mudar muita coisa e curto o bastante para não perder o foco.") + f'''
<div class="grid g2"><div class="box"><div class="lbl">Foco principal do trimestre</div>{lines(2)}</div>
<div class="box"><div class="lbl">Período</div><div style="font-size:10.8pt;line-height:8mm">De ___/___/____<br>até ___/___/____</div></div></div>
<div class="box" style="margin-top:3.5mm"><div class="lbl">3 resultados que preciso ter no fim dos 90 dias</div>
<div style="font-size:10.8pt;line-height:8mm">1. <span class="u" style="width:160mm"></span><br>2. <span class="u" style="width:160mm"></span><br>3. <span class="u" style="width:160mm"></span></div></div>
<table style="margin-top:3.5mm"><tr><th>SEMANA</th><th>FOCO DA SEMANA</th><th>OK</th></tr>{rows}</table>
<div class="lbl" style="margin-top:3.5mm">Revisão no fim do trimestre</div>
<div class="grid g3 grow"><div class="box"><div class="lbl">Venci</div></div><div class="box"><div class="lbl">Aprendi</div></div><div class="box"><div class="lbl">Vou ajustar</div></div></div>''',
         f"t{t}", "90 DIAS")

# ---------------- FINANÇAS ----------------
fx = "".join(f"<tr><td></td><td style='width:30mm'>R$</td></tr>" for _ in range(9))
page(head("Parte 02 • Plano", "Raio-X financeiro", "Você não controla o que não mede. Preencha com os números reais — sem vergonha, sem julgamento.") + f'''
<div class="grid g3"><div class="box"><div class="lbl">Entra por mês</div><div style="font-size:14pt;font-weight:700">R$</div></div>
<div class="box"><div class="lbl">Sai por mês</div><div style="font-size:14pt;font-weight:700">R$</div></div>
<div class="box"><div class="lbl">Sobra</div><div style="font-size:14pt;font-weight:700">R$</div></div></div>
<div class="grid g2" style="margin-top:3.5mm"><table><tr><th>GASTOS FIXOS</th><th>VALOR</th></tr>{fx}</table>
<table><tr><th>GASTOS VARIÁVEIS</th><th>VALOR</th></tr>{fx}</table></div>
<div class="box" style="margin-top:3.5mm"><div class="lbl">A regra 50 • 30 • 20</div>
<div class="grid g3" style="font-size:10.2pt;line-height:1.5"><div><b style="font-size:16pt;color:{C['gold']}">50%</b><br>Necessidades<br><span style="color:{C['muted']}">moradia, contas, mercado</span><br>Meu valor: R$ ______</div>
<div><b style="font-size:16pt;color:{C['gold']}">30%</b><br>Estilo de vida<br><span style="color:{C['muted']}">lazer, compras, delivery</span><br>Meu valor: R$ ______</div>
<div><b style="font-size:16pt;color:{C['gold']}">20%</b><br>Futuro<br><span style="color:{C['muted']}">reserva, investimento, dívidas</span><br>Meu valor: R$ ______</div></div></div>
<div class="box" style="margin-top:3.5mm"><div class="lbl">3 gastos que vou cortar a partir de hoje</div><div style="font-size:10.8pt;line-height:8mm">1. <span class="u" style="width:160mm"></span><br>2. <span class="u" style="width:160mm"></span><br>3. <span class="u" style="width:160mm"></span></div></div>''',
     "financas", "FINANÇAS")

page(head("Parte 02 • Plano", "Desafio da Reserva",
          "Defina sua meta, divida por 100 e pinte um quadrado a cada parte guardada. Ver a grade enchendo vicia.") + f'''
<div class="grid g3"><div class="box"><div class="lbl">Minha meta</div><div style="font-size:13pt;font-weight:700">R$</div></div>
<div class="box"><div class="lbl">Cada quadrado vale</div><div style="font-size:13pt;font-weight:700">R$</div></div>
<div class="box"><div class="lbl">Prazo</div><div style="font-size:13pt;font-weight:700">___/___/____</div></div></div>
<div class="cells" style="margin-top:4mm">''' + "".join(f"<div>{i}</div>" for i in range(1, 101)) + f'''</div>
<table style="margin-top:4mm"><tr><th>DÍVIDA</th><th style="width:28mm">TOTAL</th><th style="width:28mm">PARCELA</th><th style="width:28mm">QUITADA EM</th></tr>
{"".join("<tr><td></td><td></td><td></td><td></td></tr>" for _ in range(5))}</table>''', "reserva", "FINANÇAS")

# ---------------- HÁBITOS ----------------
page(head("Parte 02 • Plano", "Hábitos e identidade",
          "Você não sobe ao nível das suas metas. Você cai ao nível dos seus hábitos. Escolha poucos e faça todo dia.") + f'''
<div class="box"><div class="lbl">Quem eu estou me tornando</div><div style="font-size:11.4pt;line-height:8mm">Eu sou o tipo de pessoa que ________________________________________________<br>
Eu sou o tipo de pessoa que ________________________________________________<br>Eu sou o tipo de pessoa que ________________________________________________</div></div>
<div class="grid g2" style="margin-top:3.5mm"><table><tr><th>VOU COMEÇAR</th><th style="width:22mm">QUANDO</th></tr>{"".join("<tr><td></td><td></td></tr>" for _ in range(10))}</table>
<table><tr><th>VOU PARAR</th><th style="width:22mm">TROCO POR</th></tr>{"".join("<tr><td></td><td></td></tr>" for _ in range(10))}</table></div>
<div class="box grow" style="margin-top:3.5mm"><div class="lbl">A fórmula do hábito</div>
<div style="font-size:10.8pt;line-height:1.6;color:{C['muted']}">Depois de <b style="color:{C['text']}">[algo que já faço]</b>, eu vou <b style="color:{C['text']}">[novo hábito]</b> durante <b style="color:{C['text']}">[tempo]</b>.<br>Ex.: Depois de escovar os dentes de manhã, eu vou ler 10 páginas.</div>
<div style="font-size:10.8pt;line-height:8mm;margin-top:1mm">1. Depois de ___________________, eu vou ___________________________.<br>2. Depois de ___________________, eu vou ___________________________.<br>3. Depois de ___________________, eu vou ___________________________.</div></div>''',
     "habitos", "HÁBITOS")

hrs = lambda a, b, hh=7.2: "".join(f'<tr><td style="width:16mm;height:{hh}mm;color:{C["gold"]};font-weight:700">{h:02d}:00</td><td></td></tr>' for h in range(a, b))
page(head("Parte 02 • Plano", "Rotina de alta performance",
          "Seu dia ideal, hora a hora. Não precisa ser perfeito — precisa ser repetível.") + f'''
<div class="grid g2 grow"><div><div class="lbl">Manhã — vencer o dia cedo</div><table>{hrs(5, 13, 22.5)}</table></div>
<div><div class="lbl">Tarde e noite — fechar o dia bem</div><table>{hrs(13, 24, 16.3)}</table></div></div>
<div class="grid g3" style="margin-top:3.5mm"><div class="box"><div class="lbl">Acordo às</div><div style="font-size:13pt;font-weight:700">___:___</div></div>
<div class="box"><div class="lbl">Durmo às</div><div style="font-size:13pt;font-weight:700">___:___</div></div>
<div class="box"><div class="lbl">Horas de foco/dia</div><div style="font-size:13pt;font-weight:700">______</div></div></div>''',
     "rotina", "HÁBITOS")

divider("parte3", "03", "EXECUÇÃO", "É aqui que quase todo mundo para. Você não. Comece pelo Desafio 31 Dias e depois siga mês a mês.", 307090)

# ---------------- 31 DIAS ----------------
acts = ["Escreva suas 3 metas e cole onde você vê todo dia", "Acorde 30 min mais cedo", "Anote todos os gastos do dia",
        "1 hora inteira sem redes sociais", "Treine ou caminhe 30 min", "Leia 10 páginas", "Revisão da semana",
        "Cancele um gasto que não te serve", "Beba 2 litros de água", "Arrume seu espaço de trabalho",
        "Aprenda algo novo por 30 min", "Durma antes da meia-noite", "Faça a tarefa que você vem adiando",
        "Revisão da semana", "Guarde qualquer valor, mesmo pequeno", "Dia sem fast food e sem doce",
        "Mande mensagem para alguém que te inspira", "Planeje amanhã antes de dormir", "2 horas de foco total, celular longe",
        "Escreva 10 coisas pelas quais é grato", "Revisão da semana", "Estude uma forma de ganhar mais",
        "Diga não para algo que te distrai", "O treino mais difícil da semana", "Organize as finanças do mês",
        "Ajude alguém sem esperar nada", "Planeje o próximo mês", "Revisão da semana",
        "10 min visualizando sua vida ideal", "Comemore uma vitória, mesmo pequena", "Escreva a carta para o seu eu do futuro"]
page(head("Parte 03 • Execução", "Desafio 31 Dias", "Uma ação por dia. Marque o quadrado quando cumprir. Poste seu progresso com #MetaPlanoExecucao.")
     + '<div class="d31">' + "".join(f'<div><span class="chk"></span><b>{i+1:02d}</b>{a}</div>' for i, a in enumerate(acts))
     + f'<div style="display:flex;align-items:center;justify-content:center;text-align:center;font-family:Cinzel;font-weight:700;color:{C["gold"]};font-size:10.8pt">VOCÊ<br>CONSEGUE.</div></div>',
     "d31", "31 DIAS")

# ---------------- 12 MESES ----------------
frases = ["Disciplina hoje, liberdade amanhã.", "Ninguém vem te salvar. Então vai.", "Feito é melhor que perfeito.",
          "Pequenos passos, todos os dias.", "Você não precisa de motivação. Precisa de rotina.", "Metade do caminho. Não pare agora.",
          "O conforto custa caro.", "Foco no processo. O resultado vem.", "Quem planeja executa. Quem executa conquista.",
          "Faça em silêncio. Deixe o resultado falar.", "Constância vence talento.", "Luxo é consequência."]
dias = ["DOM", "SEG", "TER", "QUA", "QUI", "SEX", "SÁB"]
for m in range(1, 13):
    cal = "".join(f'<div class="hd">{d}</div>' for d in dias) + "<div></div>" * 35
    ht = '<table class="ht" style="table-layout:fixed"><colgroup><col style="width:30mm">' + '<col>' * 31 + '</colgroup><tr><th style="text-align:left;padding-left:1.5mm;width:30mm">HÁBITO</th>' + "".join(f"<th>{d}</th>" for d in range(1, 32)) + "</tr>" \
         + "".join('<tr><td class="h"></td>' + "<td></td>" * 31 + "</tr>" for _ in range(8)) + "</table>"
    page(f'''<div style="display:flex;justify-content:space-between;align-items:flex-end"><div><div class="kick">Mês {m:02d} de 12</div>
<h1 style="font-size:21pt">Mês: ________________</h1></div><div style="font-size:10.8pt;color:{C['muted']};padding-bottom:3mm">Ano: ________</div></div>
<div class="grid" style="grid-template-columns:1.55fr 1fr;margin-top:2mm"><div class="cal">{cal}</div>
<div style="display:flex;flex-direction:column;gap:3mm"><div class="box grow"><div class="lbl">Meta do mês</div></div>
<div class="box grow"><div class="lbl">Top 3 prioridades</div><div style="font-size:10.2pt;line-height:6.6mm"><span class="chk"></span> <span class="u" style="width:52mm"></span><br><span class="chk"></span> <span class="u" style="width:52mm"></span><br><span class="chk"></span> <span class="u" style="width:52mm"></span></div></div></div></div>
<div class="lbl" style="margin-top:3.5mm">Rastreador de hábitos</div>{ht}
<div class="grid g3" style="margin-top:3.5mm"><div class="box"><div class="lbl">Entrou</div><b>R$</b></div><div class="box"><div class="lbl">Saiu</div><b>R$</b></div><div class="box"><div class="lbl">Guardei</div><b>R$</b></div></div>
<div class="grid g2 grow" style="margin-top:3.5mm"><div class="box"><div class="lbl">Vitória do mês</div></div><div class="box"><div class="lbl">No próximo mês eu mudo</div></div></div>
<div class="quote">“{frases[m-1]}”</div>''', f"m{m}", "MESES", tabs_on=m)

# ---------------- SEMANA ----------------
sem = ["SEGUNDA", "TERÇA", "QUARTA", "QUINTA", "SEXTA", "SÁBADO", "DOMINGO"]
page(head("Modelo • Duplique ou imprima quantas quiser", "Semana", "") + f'''
<div class="grid g3" style="margin-top:-1mm"><div class="box"><div class="lbl">Semana de</div>___/___ a ___/___</div>
<div class="box" style="grid-column:span 2"><div class="lbl">A única coisa que precisa acontecer esta semana</div></div></div>
<div class="grid g2 grow" style="margin-top:3.5mm;grid-template-rows:repeat(4,1fr)">''' + "".join(
        f'<div class="box"><div class="lbl">{d}</div></div>' for d in sem) + f'''
<div class="box"><div class="lbl">Revisão de domingo</div><div style="font-size:9.6pt;line-height:6.5mm;color:{C['muted']}">Nota da semana: ___/10<br>Funcionou: <span class="u" style="width:52mm"></span><br>Vou ajustar: <span class="u" style="width:48mm"></span></div></div></div>''',
     "semana", "SEMANA")

# ---------------- DIA ----------------
page(head("Modelo • Duplique ou imprima quantas quiser", "Dia — Big 3", "") + f'''
<div class="grid g3" style="margin-top:-1mm"><div class="box"><div class="lbl">Data</div>___/___/____</div>
<div class="box"><div class="lbl">Acordei às</div>___:___</div><div class="box"><div class="lbl">Energia</div><span class="chk"></span> <span class="chk"></span> <span class="chk"></span> <span class="chk"></span> <span class="chk"></span></div></div>
<div class="box" style="margin-top:3.5mm"><div class="lbl">Big 3 — se só isso acontecer, o dia valeu</div>
<div style="font-size:12.0pt;line-height:9.5mm"><span class="chk"></span> &nbsp;1. <span class="u" style="width:150mm"></span><br><span class="chk"></span> &nbsp;2. <span class="u" style="width:150mm"></span><br><span class="chk"></span> &nbsp;3. <span class="u" style="width:150mm"></span></div></div>
<div class="grid g2 grow" style="margin-top:3.5mm"><div><div class="lbl">Agenda</div><table>{hrs(6, 23, 9.6)}</table></div>
<div style="display:flex;flex-direction:column;gap:3.5mm"><div class="box grow"><div class="lbl">Outras tarefas</div></div>
<div class="box"><div class="lbl">Gastei hoje</div><b>R$</b></div><div class="box grow"><div class="lbl">Sou grato por</div></div>
<div class="box"><div class="lbl">Hoje eu venci porque</div>{lines(2)}</div></div></div>''', "dia", "DIA")

# ---------------- FECHAMENTO ----------------
page(head("Fechamento", "Carta para o eu do futuro",
          "Escreva hoje. Leia daqui a 12 meses. Conte quem você está se tornando e do que você tem orgulho.") +
     f'<div class="box grow">{lines(25)}</div>', "carta")

if DARK:
    page(f'''<div class="bgimg" style="background-image:url({img(382389)})"></div>
    <div class="over"><div class="big" style="font-size:40pt">A JORNADA<br>COMEÇA<br>HOJE<span class="dot">.</span></div>
    <div style="font-size:12.6pt;margin-top:5mm;color:#ddd;line-height:1.6;max-width:150mm">Mostre sua evolução: poste seu Desafio 31 Dias ou sua página de metas e marque <b style="color:#cfae6b">@mpx.club</b> com <b style="color:#cfae6b">#MetaPlanoExecucao</b>. Os melhores aparecem no perfil.</div>
    <div style="margin-top:8mm;font-size:9.6pt;letter-spacing:4px;color:#cfae6b">META • PLANO • EXECUÇÃO</div></div>''', "fim", cls="cover", nofoot=True)
else:
    page(f'''<div style="margin:auto 0 30mm"><div class="big" style="font-size:40pt">A JORNADA<br>COMEÇA<br>HOJE<span style="color:{C['gold']}">.</span></div>
    <div style="font-size:12.6pt;margin-top:5mm;color:{C['muted']};line-height:1.6;max-width:150mm">Mostre sua evolução: poste seu Desafio 31 Dias ou sua página de metas e marque <b>@mpx.club</b> com <b>#MetaPlanoExecucao</b>.</div></div>''', "fim", nofoot=True)

import re
html = "".join(pages)
html = html.replace("R$ ______", 'R$ <span class="u" style="width:22mm"></span>')
html = html.replace("___/___/____", '<span class="u" style="width:24mm"></span>').replace("___/___", '<span class="u" style="width:13mm"></span>').replace("___:___", '<span class="u" style="width:14mm"></span>')
html = re.sub(r"_{3,}", lambda m: f'<span class="u" style="width:{len(m.group(0))*1.55:.1f}mm"></span>', html)
html = re.sub(r"R\$(</div>|</b>)", lambda m: 'R$ <span class="u" style="width:38mm"></span>' + m.group(1), html)
html = html.replace("R$ ______", 'R$ <span class="u" style="width:22mm"></span>')
open(OUT, "w").write(f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Meta Plano Execução</title><style>{css}</style></head><body>{html}</body></html>')
print(OUT, pno[0], "páginas")
