# 3B: Salão animado, "A luz que acompanha o fio" (15 s)
Marca fictícia Studio Luz & Fio. **Versão 3: filmagem inteira, sem recorte** (Pexels 36707549, 3996898, 3996899). Animação só no arco de luz, brilhos, cor e letras. Entregue em 24/12/2026; o Vitor respondeu "Pode continuar".
- Versão 1 (3D), reprovada: "cabelo artificial", "pincel infantil" → `v1-reprovada-3d/`
- Versão 2 (cabelo recortado, sem braços), reprovada: "muitos efeitos sonoros sem sentido", "cortando o cabelo", "parece um fantasma" → `v2-reprovada-recorte/`

Os clipes, a música e o vídeo pronto não ficam aqui (repositório público).
- `prep.py` extrai os quadros e apaga a marca do cabo do pincel · `rvm.py` máscara da pessoa (Robust Video Matting) · `v3.py` monta as cenas (usa funções de `real.py`, `monta.py` e `monta_logo.py`) · `roda3.sh` renderiza em 4 processos · `capa3.py` capa · `som_3b3.py` mixagem · `final3.sh` exporta e confere · `anda3.py` acha saltos e quadros parados · `pisca.py` acha piscadas.
- Quadros da cena da mecha (pasta `k2`): `ffmpeg -ss 3.0 -i 3996898.mp4 -vf trim=start_frame=6:end_frame=46,scale=1404:-2`, usados 1 para 1.
## Lições
- **Nunca recortar o cabelo nem tirar os braços.** Usar a filmagem inteira; a máscara serve só para pôr o arco atrás da pessoa.
- **Cor: um tratamento único e contínuo na imagem toda.** Colorir cabelo, roupa e parede em separado, com máscara dura, cria uma linha em cada divisa, com cara de recorte. Se precisar separar, usar máscara bem difusa (borrão de 16 px ou mais) e a cor do próprio pixel.
- Cor natural: tratamento pesado deixa cabelo e pincel com cara de pintura.
- Som: música e um único efeito, no instante exato em que o pente toca a mecha.
- Câmera lenta por fluxo óptico derrete mão em movimento rápido: ali, usar os quadros reais.
- Letras saem em 4 quadros. Letra meio transparente parada na tela parece defeito.
- Conferir as divisas em tamanho real e com zoom: os defeitos passam pela folha de miniaturas.
- Declarar na tela o efeito simulado (o cabelo apagado é tratamento de cor).
