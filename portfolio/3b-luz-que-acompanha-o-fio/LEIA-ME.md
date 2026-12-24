# 3B: Salão animado, "A luz que acompanha o fio" (15 s)
Marca fictícia Studio Luz & Fio. **Versão 2: cabelo e pincel filmados de verdade** (Pexels 36707549, 3996898, 3996899); animação só no arco de luz, brilhos, cor e letras. A versão 1, em 3D, foi reprovada ("cabelo artificial", "pincel infantil") e está em `v1-reprovada-3d/`.
Os clipes, a música e o vídeo pronto não ficam aqui (repositório público).
- `prep.py` extrai os quadros e apaga a marca do cabo do pincel · `rvm.py` recorta o cabelo (Robust Video Matting) · `real.py` monta as cenas (usa funções de `monta.py`) · `roda.sh` renderiza em 4 processos · `capa2.py` capa · `som_3b2.py` mixagem · `final2.sh` exporta e confere · `anda.py` acha saltos e quadros parados.
## Lições
- Cor de cabelo: manter a textura natural (gama e tom mel). Contraste local forte deixa com cara de peruca ou desenho.
- RVM recorta fio fino muito bem, mas erra nas mangas e nos vãos entre as mechas. Braços: tirar dos dois lados em todas as cenas (`mangas`). Vãos com o cabelo aberto: manter só o que tem cor de fio (`vaos`). No fim, ficar só com a peça principal (`inteira`). Ponta de dedo na beirada: tirar pela cor rosada (`pele`) e alisar só o contorno (`lateral`).
- Conferir o recorte em tamanho real nas bordas laterais, não só na folha de miniaturas: os dois defeitos graves passaram pela folha e só apareceram na revisão do agente.
- Capa: escolher quadro sem borrão de movimento.
- Câmera lenta a meia velocidade: fluxo óptico em posições .25/.75, para a nitidez não alternar.
- Declarar na tela o efeito simulado (o cabelo apagado é tratamento de cor).
- Chamada com a palavra entre aspas: MANDA “LUZ” NA DM.
