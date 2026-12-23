"""Salão, coloração e escova: 23 s, 80 BPM (batida = 22,5 quadros). Clipes: Pexels 3996890 a 3997205, uma só gravação."""
NOME = "salao"; FONTE = "salao"; COR_TEXTO = (1., .975, .94); PASSO = 5; ENTRADA = 22; MARCA = 607
COR = dict(exposicao=1.14, gama=.92, contraste=.52, verde=.5, quente=.72, violeta=.0, saturacao=1.06, brilho=1.15, base=.22)
def _p(nome, a, b, c, t, j0=(.5, .5, 1), j1=(.5, .5, .94), **k): return dict(nome=nome, a=a, b=b, c=c, t=t, j0=j0, j1=j1, **k)
PLANOS = [_p("tinta", 0, 45, 3996890, 2.6, (.46, .41, .82), (.46, .40, .76)),
          _p("espelho", 45, 135, 3996906, .3, (.36, .34, .213), (.39, .34, .205)),
          _p("mistura", 135, 157, 3996901, 36.0, (.5, .5, .2966), (.5, .5, .285)),
          _p("pente", 157, 202, 3996899, 15.6, (.5, .5, .98), (.5, .48, .90)),
          _p("aplica", 202, 225, 3996891, 7.4, (.5, .42, .86), (.5, .42, .82)),
          _p("espuma", 225, 270, 3996974, 1.0, (.50, .5, .2966), (.51, .5, .280), exp=.86),
          _p("enxague", 270, 292, 3996976, 20.6, (.5, .5, .95), (.5, .5, .90), exp=.78),
          _p("corte", 292, 337, 3997173, 11.2, (.5, .5, .98), (.55, .54, .88)),
          _p("escova", 337, 382, 3997176, 7.4, (.5, .5, .98), (.5, .48, .90)),
          _p("secador", 382, 405, 3997180, 10.2, (.5, .5, .92), (.5, .5, .87)),
          _p("fios", 405, 450, 3997168, 4.2, (.47, .5, .2966), (.49, .52, .280), exp=1.08),
          _p("pronta", 450, 517, 3997182, 6.35, (.5, .5, 1), (.5, .5, .96), camada=dict(modo="luz", cor=(1., .955, .88), escala=.35, fundo=.5, dur=26,
             linhas=[("E sai com outra", "salao", 118, 190, 520, 454), ("luz", "salao-it", 640, 210, 1010, 470)])),
          _p("sai", 517, 607, 3997183, .1, (.5, .59, .86), (.5, .60, .80))]
TEXTOS = [(54, 135, 112, 1010, "Ela entra"), (66, 135, 112, 1124, "com uma cor."), (300, 337, 138, 1300, "Cada fio."), (343, 382, 138, 1300, "Cada gesto."),
          (531, 607, 104, 1284, "Seu salão merece"), (546, 607, 104, 1390, "ser visto assim.")]
MIX = (.95, 0, 1.5)
def som(s):
    for k in range(2): s.poe("piano", 360 * k, .62, fim=.05, mus=True)
    s.vol((0, 1), (400, 1), (408, .45), (446, .4), (450, 1.1), (590, 1), (612, .15), (640, 0))
    s.poe("caverna", 0, .05, dur=20, ent=.05, fim=1); s.poe("gotas", 4, .16, ini=.8, dur=1.4); s.poe("mov", 45, .16, pico=True); s.poe("pente", 62, .14, ini=.6, dur=1.6, ent=.1, fim=.4)
    s.poe("batedor", 135, .40, ini=11.4, dur=.8, fim=.15, corte=300); s.poe("pente", 158, .38, ini=8.3, dur=1.4, fim=.3); s.poe("pano", 203, .2, ini=3, dur=.8, corte=300)
    s.poe("esponja", 226, .26, ini=3.4, dur=1.4, ent=.05, fim=.3, corte=250); s.poe("agua", 266, .34, ini=5, dur=1.1, ent=.1, fim=.3, corte=250)
    s.poe("tesoura", 296, .5, ini=1.2, dur=1.3); s.poe("escova", 338, .42, ini=.3, dur=1.5, fim=.3); s.poe("secador", 380, .30, ini=3, dur=1.0, ent=.12, fim=.35, corte=300)
    s.poe("spray", 410, .10, ini=5, dur=.4, fim=.2, corte=900); s.poe("w15", 450, .22, pico=True, fim=1); s.poe("boom", 450, .28, dur=2.6, fim=1.6); s.poe("mov", 517, .18, pico=True)
    s.poe("spray", 520, .09, ini=5, dur=.7, ent=.1, fim=.4, corte=900); s.assinatura(607, .32)
