# Ficha: "São só pedaços" (28/12/2026)

Pedido do Vitor: edição parecida com a referência que ele mandou (troca de imagens no ritmo da música), com material gratuito da internet, **sem copiar**.

## O que a referência ensina (medido)
- 17,5 s, horizontal, 30 fps. Cerca de 143 batidas por minuto, com ataques a cada 0,2 s. 13,5 s de imagem e 4 s de assinatura.
- **A imagem nunca chega inteira.** Ela se monta em pedaços: quadrados, faixas, objetos recortados, cor que acende só num carro. Cada pedaço entra num toque da música.
- **O pedaço sobrevive ao corte.** Um objeto fica no preto e a próxima cena se monta em volta dele.
- Um clarão de negativo de 1 ou 2 quadros marca a chegada do pedaço.
- Depois de 3 a 6 toques a cena fica inteira por cerca de 1 s, para respirar.
- Música: percussão de mão, corda dedilhada e piano antigo, com muito espaço; grave só no fim (12 s).
- Pontos fracos: sem história, sem frase, o nome do autor fica na tela o tempo todo.

## O nosso
- **Frase única:** o que você gravou são pedaços; editar é juntar.
- **Gancho:** "Isso ainda não é um vídeo." A resposta só vem no fim: "Agora é."
- **Para quem:** qualquer pessoa ou negócio, sem nicho. Portfólio da marca.
- **Estilo:** rajada. **Tema:** um dia, do amanhecer ao amanhecer seguinte.
- **Técnica principal:** a imagem se monta em pedaços, na batida. O corte segue a forma de cada foto (serra, xícara, estrada, balão, janela), nunca uma grade igual à da referência.
- **Apoio 1:** um pedaço fica e puxa a cena seguinte. **Apoio 2:** clarão curto na chegada do pedaço.
- **Visual:** fundo quase preto, cor natural de cada foto, tudo em foco. Letra fina (Instrument Serif) branca; roxo só na assinatura.
- **Música:** original, ElevenLabs, 112 batidas por minuto: violão de nylon dedilhado, percussão brasileira e hip-hop com reverb; o grave entra de vez em "Agora é.".
- **Efeitos sonoros:** só uma onda do mar, gravação real (Freesound 720789, CC0); a própria música já marca os pedaços.

| Compasso | Cena | Pedaços | Letra | Como vira a próxima |
|---|---|---|---|---|
| 1 | Pedaços soltos do dia todo | um a cada meia batida | Isso ainda não é um vídeo. | somem, fica a serra |
| 2 | Serra ao amanhecer | camadas, do fundo para a frente | São só pedaços. | o preto fica |
| 3 | Café | xícara, prato, guardanapo, flor, mesa | | a xícara fica |
| 4 | Estrada vista de cima | asfalto curva por curva, floresta | Cada um, | a estrada fica |
| 5 | Balões | balão grande, pequenos, céu | no tempo certo. | o balão fica |
| 6 | Mar visto de cima | areia, espuma, água | | o preto fica |
| 7 | Prédio | janelas acendendo uma a uma | | as janelas ficam |
| 8 | Céu de estrelas | janelas viram estrelas, serra de pinheiros | | |
| 9 | Tudo de volta | um pedaço a cada quarto de batida, já no lugar | | |
| 10 | Amanhecer no mar, inteiro | os pedaços viram a mesma imagem | Agora é. | |
| 11 e 12 | Mesmo mar | | assinatura oficial | |

## Fica de fora, e por quê
Grade 3×3, tênis, rua com carros coloridos, silhueta de pessoa, nome fixo na tela e percussão indiana (são da referência); glitch, 3D, narração, letra grossa, rosto, marca real, preço e cidade.

## Material (Pexels, uso comercial liberado, sem rosto)
Fotos 12203933, 7440376, 11942783, 5026229, 7694705, 27644692. Vídeos 2878084, 6775423, 15813178.

## Como ficou
26,3 s, 1080×1920, 30 fps. A letra também vem em duas metades: na abertura elas ficam desencontradas de propósito e só se encaixam de vez em "Agora é.". Marcas e registros nos balões foram apagados. `prep.py` recorta, `filme.py` anima, `mix.py` monta o remix, `roda.sh` renderiza e confere.

---
# Versão 2: em cima de "Cedar Shed", do Koloto (30/12/2026)

Pedido do Vitor: "Quero que seja feito com essa música, é o que todos estão fazendo. E dá para sincronizar bem melhor."

- **O que não muda:** história, imagens, letras, fonte, assinatura e técnicas. Só o tempo e a música.
- **Medido na música:** 142 batidas por minuto, mas os toques não caem numa grade certinha. Por isso cada peça usa o instante do **toque real**, e não a conta da batida.
- **Peças por toque:** a subida do começo (8 notas) solta os pedaços; a segunda subida (7 s) solta os balões, de baixo para cima; o repique (8,7 a 9,56 s) solta 8 faixas de mar, uma por nota; os acordes graves (3,5 / 7,0 / 10,4 s) trocam de cena.
- **Toque sem peça nova:** a imagem inteira pulsa de leve, para nenhum toque forte passar em branco.
- **"Agora é."** entra na virada (13,815 s), o ponto mais forte.
- **Duração:** 18,9 s (era 26,3 s).
- **Trilha:** o trecho conhecido vai até a virada; depois dela a frase do começo volta no compasso, por baixo da assinatura. Sem corte nem silêncio.
- **Fica de fora:** onda do mar (a música já fecha sozinha) e qualquer efeito sonoro.
- **Onde pode:** é música de artista. Publicar o vídeo **sem som** e pôr a faixa pelo próprio aplicativo; não serve para anúncio. No site continua a versão 1, com música original.
- **Arquivos:** `v2/muda.py` (gera o `filme2.py` a partir do `filme.py`), `v2/trilha.py`, `v2/conf2.py`.
- **Abertura:** cada pedaço solto reacende na nota dele, na segunda metade da subida.
- **Tudo de volta (12,97 a 13,83 s):** 4 faixas nos 4 ataques do repique, mais 4 em sequência e só 3 trocas, acelerando até a virada.
- **Trilha corrigida (30/12/2026):** o Vitor ouviu "travadas no começo e no final". Causa: o áudio do vídeo de referência tinha 0,07 s repetidos aos 1,35 s (toque dobrado), e o final repetia esse trecho. Agora é só a gravação dele, contínua até a virada (13,815 s), com uma única entrada da frase do começo. `v2/cont.py` confere: o atraso contra a gravação é um só em cada parte.
- **Inspetor (30/12/2026):** 8,3 na primeira montagem. Corrigidos: trocas sem toque, faixas de 1 quadro, clarões fortes, furo no guardanapo, toques sem reação em "Agora é." e assinatura curta.
