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

## Os 2 posts do dia

### 01: destino do dia (sempre vídeo): `01-destino-<cidade>.json`
- Pegue o **primeiro destino da fila** em `gerador/destinos.md`. Depois mova essa linha para "Já feitos" com a data.
- Busque clipes do lugar: `python3 gerador/coletar_pixabay.py "<termos do destino>"` e use só cenas que sejam
  **realmente daquele lugar**, conferindo pelas miniaturas e tags. Filtre o catálogo por itens cujo `titulo` (as tags)
  contém o nome do lugar e **descarte os que têm "ai generated"** (paisagem inventada não serve para destino real). Use pelo menos 5 cenas variadas: paisagem aérea,
  rua, comida ou café, pôr do sol, detalhe. Use até 2 fotos.
- Na tela, o **nome do lugar** deve aparecer durante o vídeo todo ou na primeira tela. Exemplo de bloco pequeno
  no topo: `{"texto": "santorini, grécia", "tam": 54, "y": 0.14, "estrelas": false, "de": 0, "ate": 13}`.
  O texto principal fica em y 0,30.
- As frases são perguntas que pedem resposta (alterne, nunca repita a combinação do dia anterior):
  - gancho: "você viria pra cá?", "esse lugar existe mesmo", "pov: sua próxima viagem", "um lugar pra ir antes dos 30",
    "dá pra acreditar que isso é real?"
  - meio: algo curto e sensorial do lugar ("pôr do sol mais bonito do mundo", "água de piscina natural")
  - chamada: "quem você traria com você? marca 👇", "nota de 0 a 10 pra esse lugar?", "iria ou ficaria em casa?",
    "comenta *eu vou* se esse é o seu destino de 2027", "já foi ou ainda vai?"
- Na LEGENDA: nome do lugar, uma curiosidade rápida, a mesma pergunta e as hashtags do lugar
  (#santorini #grecia), mais #viagem #viagemdossonhos #destinos #fy.

### 02: feminino, autoajuda, motivação e lei da atração (vídeo **ou** foto)
- Temas que giram: amor-próprio, autocuidado, lei da atração e manifestação, afirmações, motivação, "that girl",
  glow up, rotina, fé e gratidão, independência feminina.
- Pode ser **vídeo** (estrutura de 3 telas acima) ou **post de foto/carrossel** (`"formato": "foto"` com
  `"slides"`; veja `gerador/montar.py`). Faça foto em cerca de 1 a cada 3 dias. Carrossel funciona bem para
  listas ("3 sinais de que…", "5 afirmações para…"). O último slide sempre traz a chamada para comentar.
  O arquivo sai como `02-<tema>-1.jpg`, `-2.jpg`…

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
