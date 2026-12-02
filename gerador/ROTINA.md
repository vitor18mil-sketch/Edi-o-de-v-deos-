# Rotina diária — 2 vídeos por dia (perfil viagem · lei da atração · autocuidado)

Público: mulheres de 18 a 35 anos que gostam de manifestação, vida "that girl", viagens e autocuidado.
Os vídeos saem **sem áudio**: a dona do perfil coloca o som em alta direto no TikTok.

## Passo a passo

1. `python3 gerador/coletar.py <temas>`: só se precisar de clipes novos. O catálogo (`gerador/catalogo.json`)
   guarda somente clipes Mixkit com **"Mixkit Stock Video Free License"** (uso comercial, sem crédito obrigatório).
   O Mixkit limita requisições (429). Se isso acontecer, o script espera e tenta de novo; rode com poucos temas.
   **Pixabay** (vídeos e fotos, licença Pixabay: uso comercial liberado, sem crédito):
   `python3 gerador/coletar_pixabay.py --fotos "skincare" "candle bath" "paris night"`. Usa a API oficial e
   precisa da variável `PIXABAY_KEY` no ambiente. Sem a chave, siga só com o Mixkit. Os IDs ficam `pbv…` (vídeo)
   e `pbf…` (foto). Foto vira cena com zoom lento (`"kb": 0.08`; negativo afasta). Use no máximo 2 fotos por
   vídeo e prefira fotos verticais.
2. `python3 gerador/folha.py /tmp/folha.jpg --tema beach --tema spa`: olhe as miniaturas e escolha as cenas.
   Não repita um clipe usado nos últimos 7 dias (veja `roteiros/`).
3. Escreva `roteiros/AAAA-MM-DD/01-<tema>.json` e `02-<tema>.json` (formato descrito em `gerador/montar.py`).
4. `python3 gerador/montar.py roteiros/AAAA-MM-DD/*.json`: gera `videos/AAAA-MM-DD/*.mp4` e a capa.
5. Confira um quadro a cada ~1 s: texto legível, assunto dentro do recorte e nenhum texto sobre rosto.
6. Escreva `videos/AAAA-MM-DD/LEGENDAS.md` com legenda, hashtags, comentário fixado, estilo de som e horário.
7. Faça commit e push.

## Regras de edição

- Entre 9 e 13 s: vídeos curtos fazem a pessoa rever, e isso conta muito no algoritmo.
- Cortes a cada 1,8 a 2,8 s e pelo menos 4 cenas. Nunca use uma cena parada só.
- Estrutura em 3 telas de texto:
  1. **gancho** (0 a 2,8 s): faz a pessoa parar.
  2. **frase de impacto** (o meio).
  3. **chamada para comentar** (as últimas ~4 s).
- Texto em minúsculas, cor creme com estrelinhas (identidade do perfil), com `*destaque*` em itálico.
- Texto no terço superior (y 0,26 a 0,34), fora da área da interface do TikTok (embaixo e à direita).
- Alterne os três pilares: viagem, lei da atração e autocuidado. Por dia, faça 1 vídeo de viagem ou
  vida dos sonhos e 1 de autocuidado ou manifestação.

## Bancos de gancho

- "se esse vídeo apareceu pra você, não é coincidência"
- "o universo te mandou esse vídeo por um motivo"
- "pov: você parou de pedir e começou a agradecer"
- "lembrete pra você que chegou até aqui"
- "salva esse vídeo e assiste quando duvidar de você"
- "3 sinais de que a sua vida vai mudar em 2027"
- "isso não é sorte, é alinhamento"
- "a versão de você que já tem tudo isso"

## Bancos de chamada para comentário

- "comenta *é meu* pra receber"
- "digita *eu recebo* se você aceita"
- "escolhe: 1, 2 ou 3?" (com opções numeradas no vídeo)
- "completa: em 2027 eu vou ___"
- "marca a amiga que vai com você"
- "comenta *amém* se é pra você"
- "qual dessas é a sua? 👇" (o emoji fica só na legenda)

## Calendário especial

- Dezembro até meados de janeiro: manifestação para 2027, vision board, "o ano da virada",
  retrospectiva e metas. É o pico de busca do nicho.
- Datas como lua cheia, lua nova, 11/11 e 12/12 rendem vídeos de "portal" ou "ritual".
