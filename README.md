# Edição de vídeos — mpx.club

Ferramentas para montar vídeos verticais (9:16) de luxo/lifestyle para TikTok e Instagram,
com cortes sincronizados à música.

## Programas

| Arquivo | O que faz |
|---|---|
| `mpx_sync.py` | **Principal.** Monta clipes cortados nos tempos de um `cortes.json`, cor natural escurecida, frase opcional e modo frenético (zoom, flash e RGB a cada compasso). |
| `mpx_frase.py` | Montagem com uma frase fixa ("Um dia você vai entender por que eu sumi"), grade laranja/preto. |
| `mpx_render.py` | Primeira versão: tipografia animada (Meta • Plano • Execução) sobre partículas ou sobre um vídeo de fundo (`BG=`). |
| `biblioteca/build_lib.py`, `build_lib2.py` | Baixam e organizam a biblioteca de luxo (Pexels + Mixkit com licença livre). |
| `biblioteca/build_vert.py` | Baixa só vídeos verticais do Pexels. |
| `configs/*.json` | Cortes e sequências de cenas das edições já feitas ("Me Quedo", "Mirror Mirror on Wall"). |

## Exemplo — `mpx_sync.py`

```bash
# argumentos: música, cortes, pasta de clipes, pasta de fontes, saída
A_START=0 NO_TEXT=1 FX=1 \
BAR_CUTS=configs/mirror_frenetico_compassos.json \
SEQ_JSON=configs/mirror_frenetico_cenas.json \
python3 mpx_sync.py musica.wav configs/mirror_frenetico_cortes.json clips/ fonts/ saida.mp4
```

Variáveis de ambiente:
- `A_START`: segundo do som onde o vídeo começa.
- `DROP`: segundo do flash do drop (`-1` desliga).
- `NO_TEXT=1`: sem frase.
- `FX=1`: modo frenético.
- `GRADE`: filtro de cor do ffmpeg.
- `SEQ_JSON`: lista de cenas no formato `[id_do_clipe, início_no_clipe, centro_do_recorte_0a1]`.

Os clipes ficam em `clipes/<id>.mp4` (os IDs do Mixkit são numéricos; os do Pexels levam o prefixo `px`).

As fontes são Cinzel Bold (`f1.ttf`) e Montserrat Light, SemiBold e ExtraBold (`f2.ttf`, `f3.ttf`, `f4.ttf`), baixadas do Google Fonts.

## Dependências

`ffmpeg`, Python 3 com `numpy`, `Pillow` e `librosa` (análise de BPM/drop). Para sincronizar com a voz: `faster-whisper`.

## Fontes das imagens

Pexels (licença Pexels) e Mixkit (somente "Free License"). Uso gratuito, inclusive comercial, sem crédito obrigatório.

## Perfil feminino: viagem, lei da atração e autocuidado (`gerador/`)

Dois vídeos novos por dia, sem áudio (o som entra no TikTok). Veja `gerador/ROTINA.md`.

| Arquivo | O que faz |
|---|---|
| `gerador/montar.py` | Monta um vídeo 1080x1920 a partir de um roteiro JSON (cenas, cor e frases com tempo). |
| `gerador/folha.py` | Folha de miniaturas do catálogo, para escolher cenas. |
| `gerador/coletar.py` | Acrescenta ao `gerador/catalogo.json` clipes Mixkit com licença livre. |
| `roteiros/AAAA-MM-DD/` | Roteiros do dia. |
| `videos/AAAA-MM-DD/` | Vídeos prontos, capas e `LEGENDAS.md` (legenda, hashtags e comentário fixado). |

Fontes do gerador: Playfair Display, Montserrat e Great Vibes (licença SIL OFL, em `fonts/`).
