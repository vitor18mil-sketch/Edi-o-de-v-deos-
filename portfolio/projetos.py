"""Roteiro de cada vídeo. `u` é meia batida da trilha: toda duração e todo texto são contados nela."""

BRANCO = '#F7F4EC'


def T(src, ini, cx, u, **k):
    return dict(src=src, ini=ini, cx=cx, u=u, **k)


def L(txt, de, ate, fonte, tam, x, y, cor=BRANCO, **k):
    return dict(txt=txt, de=de, ate=ate, fonte=fonte, tam=tam, x=x, y=y, cor=cor, **k)


PROJETOS = {
    'barbearia': dict(
        u=.3715, musica=('barb1', .65),
        cor=dict(preto=.01, branco=.74, gama=.82, sat=1.18, temp=(1.05, 1, .95), sombra=(-.01, .008, .03),
                 luz=(.05, .02, -.03), contraste=.42, brilho=.6),
        tomadas=[
            T(43222, 2.0, .66, 4, z=(1.02, 1.12)),
            T(43242, .2, .5, 2, z=(1.12, 1.18), cy=.25),
            T(40128, .4, .5, 2, z=(1.05, 1.12), tr='chicote', cor=dict(branco=1, gama=1)),
            T(43222, 6.6, .66, 2, z=(1.3, 1.36), cy=.35),
            T(43232, .2, .42, 2, tr='chicote', cor=dict(branco=1)),
            T(43232, 3.0, .55, 2, z=(1.15, 1.2), cor=dict(branco=.8)),
            T(43227, 4.3, .62, 2, tr='chicote'),
            T(43225, .1, .72, 2, z=(1.12, 1.2), cy=.4, cor=dict(branco=.95, gama=1.05, temp=(1, 1, 1.03), sat=1)),
            T(43235, 6.2, .7, 3, vel=1.3, z=(1.02, 1.1)),
            T(43238, 6.9, .53, 11, vel=.5, z=(1.02, 1.1), tr='clarao'),
        ],
        textos=[
            L('SEXTA,', 0, 4, 'anton', 250, 70, 1010),
            L('18H.', .8, 4, 'anton', 250, 70, 1265),
            L('Dá tempo.', 4, 6, 'playi', 165, 70, 1190, '#FFC46B'),
            L('MÁQUINA', 6, 10, 'anton', 220, 70, 1190),
            L('TESOURA', 10, 14, 'anton', 220, 70, 1190),
            L('BARBA', 14, 18, 'anton', 280, 70, 1130),
            L('PRONTO.', 21.2, 25, 'anton', 290, 70, 1110, '#FFC46B'),
            L('Agende', 25.4, 32, 'playi', 130, 540, 1130, al='m'),
            L('SEU HORÁRIO', 26, 32, 'anton', 130, 540, 1275, al='m', linha='#FFC46B'),
        ],
        efeitos=[('clipper', 0, .10, .5, 2.6), ('whoosh', 5.7, .3, 0, .5), ('clipper', 6, .12, 1, 1.4),
                 ('whoosh', 9.7, .3, 0, .5), ('scissor', 10.1, .4, 0, 1.4), ('whoosh', 13.7, .3, 0, .5),
                 ('impact', 21, .35, 0, 3.5)]),

    'oficina': dict(
        u=.3367, musica=('moto', 28.4),
        cor=dict(preto=.02, branco=.72, gama=.86, sat=1.22, temp=(1.05, 1, .97), sombra=(-.015, .005, .035),
                 luz=(.05, .015, -.03), contraste=.6, brilho=.8),
        tomadas=[
            T(41929, 2.5, .5, 4, z=(1.03, 1.14)),
            T(41933, 3.5, .52, 2, z=(1.1, 1.18)),
            T(41935, .3, .55, 2, tr='chicote'),
            T(41937, .6, .55, 4, z=(1.03, 1.12), tr='chicote'),
            T(41943, .3, .42, 4, vel=1.9, z=(1.72, 1.85), cy=.97, tr='chicote'),
            T(41944, 2.75, .37, 5, z=(1.02, 1.12)),
            T(41946, .2, .5, 3, vel=1.6, tr='chicote'),
            T(41941, .1, .53, 10, vel=.45, z=(1.02, 1.1), tr='clarao', cor=dict(branco=1, brilho=.35)),
        ],
        textos=[
            L('BARULHO', 0, 4, 'barlow', 250, 70, 1010),
            L('ESTRANHO?', .8, 4, 'barlow', 232, 70, 1235, '#FF5A2A'),
            L('A GENTE ABRE.', 4, 8, 'barlow', 180, 70, 1230),
            L('TROCA.', 8, 12, 'barlow', 300, 70, 1130),
            L('TESTA.', 12, 16, 'barlow', 300, 70, 1130),
            L('E ENTREGA', 16, 21, 'barlow', 190, 70, 1100),
            L('NO PONTO.', 17, 21, 'barlow', 240, 70, 1275, '#FF5A2A'),
            L('REVISÃO COMPLETA', 25, 34, 'barlow', 142, 540, 1150, al='m'),
            L('CHAMA NA OFICINA', 26, 34, 'barlow', 142, 540, 1295, '#FF5A2A', al='m', linha=BRANCO),
        ],
        efeitos=[('whoosh', 5.7, .3, 0, .5), ('whoosh', 7.7, .3, 0, .5), ('whoosh', 11.7, .3, 0, .5),
                 ('harley', 12, .4, 0, 3.0), ('whoosh', 20.7, .3, 0, .5), ('impact', 24, .3, 0, 3),
                 ('ducati', 24, .4, 0, 3.3)]),

    'pizzaria': dict(
        u=.3367, musica=('piz1', .7),
        cor=dict(preto=.04, branco=.93, gama=.95, sat=1.3, temp=(1.05, 1, .95), sombra=(.01, 0, .01),
                 luz=(.02, .01, -.015), contraste=.55, brilho=.25),
        tomadas=[
            T(44006, .8, .5, 4, z=(1.05, 1.16), cor=dict(preto=.02, branco=.95, sat=1.05)),
            T(42466, 1.9, .6, 2, z=(1.1, 1.2)),
            T(42467, 4.0, .5, 2),
            T(42472, 1.2, .52, 5, z=(1.0, 1.05), cy=.6, tr='chicote', cor=dict(branco=.72, gama=.85)),
            T(42473, .6, .55, 2, z=(1.05, 1.15), tr='chicote'),
            T(42474, .8, .5, 2, z=(1.12, 1.2)),
            T(42475, 4.0, .4, 2, tr='chicote', cor=dict(branco=.95)),
            T(42477, 1.8, .7, 2),
            T(42481, 2.1, .5, 3, z=(1.04, 1.14), tr='chicote', cor=dict(branco=.8)),
            T(42487, 2.3, .56, 3, z=(1.08, 1.16), tr='clarao', cor=dict(preto=.05, branco=.98, sat=1.1)),
            T(44006, 2.6, .5, 8, vel=.8, z=(1.18, 1.06), cor=dict(preto=.02, branco=.95, sat=1.05)),
        ],
        textos=[
            L('FOME?', .2, 4, 'archivo', 245, 70, 330),
            L('Começa', 4, 8, 'playi', 190, 70, 1080, '#FFC928'),
            L('AQUI.', 4.7, 8, 'archivo', 230, 70, 1260),
            L('MASSA', 8.4, 13, 'archivo', 246, 540, 150, '#FFC928', al='m', atras=True),
            L('MOLHO', 13, 17, 'archivo', 220, 70, 1240),
            L('QUEIJO', 17, 19, 'archivo', 212, 70, 1240),
            L('RECHEIO', 19, 21, 'archivo', 185, 70, 1255),
            L('FORNO', 21, 24, 'archivo', 235, 70, 1230, '#FFC928'),
            L('Saindo agora.', 27, 35, 'playi', 150, 540, 300, '#FFC928', al='m'),
            L('PEÇA A SUA', 28.2, 35, 'archivo', 145, 540, 480, al='m', linha='#FFC928'),
        ],
        efeitos=[('whoosh', 7.7, .3, 0, .5), ('swoosh2', 10, .35, 0, .3), ('whoosh', 12.7, .3, 0, .5),
                 ('whoosh', 16.7, .3, 0, .5), ('whoosh', 20.7, .3, 0, .5), ('fire', 21, .4, 1, 2),
                 ('impact', 24, .25, 0, 2.5)]),

    'petshop': dict(
        u=.302, musica=('pet', .09),
        cor=dict(preto=.06, branco=.8, gama=.88, sat=1.25, temp=(.98, 1, 1.05), sombra=(.01, .005, .02),
                 luz=(.01, .01, .01), contraste=.5, brilho=.2),
        tomadas=[
            T(1662, .1, .66, 5, z=(1.0, 1.07), fundo='#FF6B4A', cor=dict(branco=.72)),
            T(1662, 3.4, .55, 4, z=(1.08, 1.15), fundo='#12A594', cor=dict(branco=.72)),
            T(1661, .4, .5, 4, fundo='#6C4DE6'),
            T(1664, 4.3, .55, 4, z=(1.0, 1.08), fundo='#F0477F'),
            T(1661, 3.6, .5, 4, z=(1.08, 1.15), fundo='#12A594'),
            T(1664, .7, .55, 17, vel=.62, z=(1.0, 1.09), fundo='#FF6B4A'),
        ],
        textos=[
            L('Dia de salão!', .2, 5, 'baloo', 168, 540, 175, al='m'),
            L('Escova', 5, 9, 'baloo', 230, 540, 120, al='m'),
            L('Pente', 9, 13, 'baloo', 230, 540, 120, al='m'),
            L('Capricho', 13, 17, 'baloo', 220, 540, 120, al='m'),
            L('e carinho.', 17, 21, 'baloo', 200, 540, 145, al='m'),
            L('Olha essa carinha', 21.6, 27, 'baloo', 122, 540, 210, al='m'),
            L('Marque o horário', 27, 38, 'baloo', 126, 540, 190, al='m', linha='#FFE14A'),
        ],
        efeitos=[('plop', .2, .3, 0, .3), ('plop', 5, .3, 0, .3), ('plop', 9, .3, 0, .3),
                 ('plop', 13, .3, 0, .3), ('plop', 17, .3, 0, .3), ('puppy', 21.3, .4, 0, 1.4),
                 ('plop', 27, .3, 0, .3)]),
}
