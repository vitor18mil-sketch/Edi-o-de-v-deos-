# Vídeo de apresentação — Vitor Antonio (@vitorantonio.edita)

**Conceito:** o triângulo de play é o protagonista. Ele nasce no hook, vira fatia de pizza, botão, alça de comparação e portal, e pousa como ponto final em "PARAR O DEDO".

**Formato:** 1080×1920, 60 fps, 37 s, H.264 + AAC, 120 BPM (cortes na grade de 0,5 s).
**Paleta:** preto `#0B0A10`, roxo `#7A36FF` (principal), branco `#F5F5F0`, amarelo `#FFD60A` só em detalhe. Marca d'água da logo VA até 30,5 s.

## Roteiro final

| Tempo | Cena | Texto de tela | Narração | Passagem para a próxima |
|---|---|---|---|---|
| 0–2 | Hook palavra a palavra, com cliques e zoom | SEU VÍDEO **PARA** O DEDO? | "Seu vídeo pode até estar bom." | zoom por dentro do "A" de PARA |
| 2–6 | Foto escalada pelo cursor, alças de seleção | VITOR ANTONIO · EDIÇÃO + ANIMAÇÃO DE VÍDEOS | "Mas ele para o dedo de quem está rolando? Eu sou Vitor Antonio." | o play engole a tela |
| 6–10 | **01 Animação**: círculo → pizza → botão → sacola | ANIMADO QUE VENDE | "Edito vídeos profissionais e crio animações que prendem o olhar:" | a sacola vira um clipe de timeline |
| 10–15 | **02 Edição**: P&B, timeline montando, legendas na voz | CORTE. RITMO. IMPACTO. | "cortes no ritmo, legendas que guiam, zooms com intenção e movimento em cada detalhe." | o vídeo se recorta em arco |
| 15–19 | **03 Editorial**: bege, serifa, 3 looks com preço | TAMBÉM SEI SER ELEGANTE | "Para comércios, criadores e marcas que não querem parecer amadores." | o círculo do look se abre |
| 19–23 | **04 Antes × depois**: linha varrendo | O MESMO VÍDEO. OUTRO RESULTADO. | "Animado, editorial, dinâmico" | a linha se abre como porta |
| 23–27 | **05 Cinema**: câmera 3D por camadas e quadros | PROFUNDIDADE EM CADA FRAME | "ou cinematográfico: o estilo muda. A qualidade, não." | a cena recua e vira um card |
| 27–31 | Mosaico dos capítulos | REELS · ANÚNCIOS · VÍDEOS ANIMADOS · THUMBNAILS | "Quer um vídeo assim para o seu negócio?" | os cards colapsam no play |
| 31–37 | Fechamento | EU FAÇO SEU VÍDEO **PARAR** O DEDO. · logo VA · vitor antonio · @vitorantonio.edita · Orçamento na DM | "Me chama na DM." | o play pousa como ponto final |

## Fontes, músicas e imagens (licenças)

| Item | Origem | Licença |
|---|---|---|
| Montserrat ExtraBold, Inter, JetBrains Mono, Playfair Display | Google Fonts / Fontsource | SIL Open Font License 1.1 (uso comercial livre) |
| Narração, voz "Davi Andrei" | ElevenLabs (modelo v4), gerada na conta do Vitor | Uso comercial conforme o plano Creator |
| Trilha (3 trechos: energético, elegante, cinematográfico) | ElevenLabs Music, gerada na conta do Vitor | Uso conforme os termos do ElevenLabs Music para o plano Creator |
| Efeitos sonoros | Sintetizados por código (`audio.py`) | Originais |
| Clipes 4596, 40265, 40276 (boxe), 805, 51651, 5220 (moda e anéis), 796 (café) | Mixkit | Mixkit Stock Video Free License |
| Logo VA (`../identidade/logo-va.png`) | Fornecida pelo Vitor | Marca do Vitor |
| Ilustrações, montanhas 3D e interface | Desenhadas por código | Originais |

Pizzaria, cafeteria, loja, produtos e preços são fictícios e aparecem marcados como exemplo de portfólio.

## Refazer

`python3 audio.py` monta o som. `bash montar.sh <pasta temporária> <arquivo com o áudio> saida.mp4` renderiza e monta tudo.
O mosaico (27–31 s) usa quadros dos capítulos na pasta `pre/`, extraídos do vídeo a 30 fps em 360×640.
