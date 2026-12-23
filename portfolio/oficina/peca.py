"""Oficina mecânica: 23 s, 120 BPM (batida = 15 quadros). Clipes: Pexels 8987283 a 8987409, uma só gravação."""
NOME = "oficina"; FONTE = "oficina"; COR_TEXTO = (.98, .975, .97); PASSO = 3; ENTRADA = 9; MARCA = 600
COR = dict(exposicao=1.03, gama=1.02, contraste=.62, verde=.75, quente=0, violeta=.75, saturacao=1.02, brilho=.8, base=.45)
def _p(nome, a, b, c, t, j0=(.5, .5, 1), j1=(.5, .5, .94), **k): return dict(nome=nome, a=a, b=b, c=c, t=t, j0=j0, j1=j1, **k)
PLANOS = [_p("capo", 0, 60, 8987287, 1.0, (.5, .5, .98), (.5, .48, .90), exp=1.1),
          _p("vareta", 60, 90, 8987284, 2.6, (.5, .5, .92), (.5, .48, .86)),
          _p("parede", 90, 165, 8987407, .5, (.46, .47, .90), (.46, .45, .78), exp=.86, camada=dict(modo="tinta", cor=(.10, .20, .50), escala=.5, fundo=.40, dur=14, esp=.01,
             linhas=[("PRIMEIRO, O", "oficina", 78, 142, 552, 94), ("DIAGNÓSTICO", "oficina", 190, 138, 722, 102)])),
          _p("luz", 165, 195, 8987402, 7.3, (.45, .42, .84), (.45, .40, .78)),
          _p("embaixo", 195, 225, 8987301, 3.2, (.40, .30, .62), (.40, .28, .56)),
          _p("caixa", 225, 240, 8987298, 1.0, (.45, .40, .74), (.45, .40, .71)),
          _p("faisca", 240, 270, 8987404, 3.3, (.60, .55, .80), (.62, .56, .72), exp=1.15),
          _p("roda", 270, 300, 8987408, 6.2, (.55, .55, .80), (.58, .56, .72), exp=1.1),
          _p("faisca2", 300, 315, 8987404, 8.2, (.66, .52, .62), (.66, .52, .58), exp=1.15),
          _p("freio", 315, 345, 8987409, 5.4, (.55, .40, .92), (.55, .40, .84), exp=1.25),
          _p("catraca", 345, 390, 8987289, .3, (.45, .5, .96), (.45, .5, .88)),
          _p("luva", 390, 435, 8987293, 4.0, (.5, .5, .98), (.5, .48, .90)),
          _p("cabine", 435, 510, 8987285, 6.2, (.5, .5, .98), (.5, .47, .88), exp=1.15),
          _p("dono", 510, 600, 8987283, .5, (.5, .5, .98), (.5, .46, .88), exp=1.0)]
TEXTOS = [(6, 60, 184, 1150, "TODO CARRO"), (15, 60, 184, 1332, "DÁ SINAL."), (349, 390, 200, 1320, "SEM CHUTE."), (394, 435, 164, 1320, "SEM ENROLAÇÃO."),
          (470, 510, 138, 1300, "O MOTOR RESPONDE."), (522, 600, 140, 1200, "SUA OFICINA MERECE"), (537, 600, 140, 1340, "APARECER ASSIM.")]
MIX = (.62, .22, 1.7)
def som(s):
    for k in range(2): s.poe("industrial", 90 + 240 * k, .62, fim=.02, mus=True); s.poe("grave", 90 + 240 * k, .30, fim=.02, mus=True)
    s.poe("industrial", 510, .5, dur=3, fim=.3, mus=True); s.poe("grave", 510, .28, dur=3, fim=.3, mus=True)
    s.vol((0, 1), (425, 1), (434, .12), (505, .10), (510, 1), (590, .9), (600, 0))
    s.poe("caverna", 0, .10, dur=20, ent=.05, fim=1); s.poe("boom", 0, .4, dur=2, fim=1.2)
    s.poe("partida", 2, .55, dur=.95, fim=.12); s.poe("partida", 33, .55, dur=.7, fim=.2)            # tenta ligar e não pega
    s.poe("metal", 60, .35); s.poe("riser", 90, .30, pico=True, fim=1); s.poe("boom", 90, .5, dur=2.4, fim=1.4); s.poe("w10", 102, .3, pico=True)
    s.poe("luz", 165, .4, ini=.06); s.poe("chave", 180, .35); s.poe("catraca2", 197, .4, ini=1.2, dur=.8); s.poe("metal", 225, .4)
    s.poe("esmeril", 239, .42, ini=11.8, dur=1.05, ent=.01, fim=.1, corte=400); s.poe("impacto", 270, .5, ini=.35, dur=.95, fim=.12); s.poe("esmeril", 300, .42, ini=14, dur=.55, fim=.08, corte=400)
    s.poe("chave", 316, .4); s.poe("catraca2", 322, .35, ini=1.2, dur=.7); s.poe("catraca", 345, .5, dur=1.4); s.poe("pano", 392, .3, ini=5, dur=1.2, corte=250); s.poe("mov", 408, .35, pico=True)
    s.poe("partida", 440, .62, fim=.4); s.poe("motor", 466, .42, ini=2.6, dur=4.4, ent=.12, fim=1.2); s.poe("boom", 510, .5, dur=2.4, fim=1.4); s.assinatura(600)
