# Vídeo 2, versão 3: 5 jeitos de fazer seu cliente parar (24 s, 1080×1920, 30 fps, 120 BPM)

| Tempo | Cena | Passagem para a próxima |
|---|---|---|
| 0–1,5 | Gancho: Vitor 3D com o 5 na mão | o carro entra e empurra o título |
| 1,5–5,5 | 1 Vetorial: roda suja, espuma, jato | a aquarela cobre o carro |
| 5,5–8,5 | 2 Editorial: anel | a câmera atravessa o anel |
| 8,5–11,5 | 3 3D: perfume (three.js) | explosão rasga a tela |
| 11,5–15 | 4 Quadrinho | a imagem vira blocos |
| 15–18 | 5 Pixel | encolhe e vira miniatura |
| 18–21 | Grade dos 5, só número e nome | as miniaturas voam para o celular |
| 21–24 | "Manda ESTILO na DM" e assinatura | |

- Zona segura do Reels: textos entre y 236 e 1500; botões deslocados para a esquerda.
- Capas: `jpg(-1)` 4:5 e `jpg(-2)` 9:16.
- `carro.js` cena vetorial · `cenas.js` estilos 2 a 5 · `video.js` linha do tempo, passagens, resumo, final e capa (`jpg(-1)`).
- Uso: `python3 audio.py` · `./renderizar.sh` · `./montar.sh` · quadro solto: `node render.js still pasta 1,2.5 rapido`.
- Precisa, fora do repositório (público): `assets/` com personagens (ed1, co0, co1, d31, d32, p0, p1), logo, marca d'água, fontes e three; `som/fs/` com os sons; músicas em `../video-2-estilos/audio/`.
- Sons CC0 do Freesound: 532823, 683100, 637161, 535361, 104815, 785934, 785935.
- Lojas, produtos e preços são fictícios. Raios do quadrinho trocam só 2×/s, para não piscar.
