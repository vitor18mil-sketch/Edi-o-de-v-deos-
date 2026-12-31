---
name: direcao-visual
description: Direção visual do Vitor - trio de cores, layout de letra, composição, câmera, luz e material. Usar em todo vídeo ou imagem DEPOIS da skill diretor e ANTES de animar, ao escolher paleta, fonte ou enquadramento, e sempre que o Vitor mandar um vídeo ou imagem de referência para aprender.
---
# Direção visual

Criada em 28/12/2026 a partir de 19 vídeos e 1 imagem que o Vitor mandou.
Ordem de uso: `diretor` (o que fazer) → **esta** (como fica na tela) → `padrao-de-animacao` (como se mexe).
Aqui não se repete curva, borrão, batida nem som: isso está na `padrao-de-animacao`.

## 1. Cor: três cores, três funções
| Função | Área | Onde vai |
|---|---|---|
| **Fundo** | cerca de 70% | parede, chão, céu: manda no clima |
| **Apoio** | cerca de 20% | objeto principal e letra normal |
| **Destaque** | cerca de 10% | uma luz, um objeto pequeno e a palavra-chave |

- **O destaque continua sendo um só.** Três cores não são três destaques.
- **A terceira cor vira luz:** ilumina a borda do objeto, reflete no chão e se repete na palavra-chave. Colada só na letra, parece enfeite.
- Preto, branco e cinza de letra pequena não contam como cor.
- Medido no vídeo das 3 cores: fundo 72% e 69%, as outras duas entre 10% e 12% cada. A regra mais citada é 60/30/10. As duas servem; o que importa é a ordem de tamanho.
- Um trio por vídeo. Trocar de trio só quando a troca **é** a virada da história.
- Cliente com cor própria: usar as cores dele e só distribuir as funções.
- Filmagem de comida, pele e cabelo fica na cor natural: o trio entra no fundo, na luz e na letra.

### Escolher o trio
1. Fundo pelo clima (escuro e frio = noite; creme = papel, calma; amarelo = grito).
2. Apoio com muito contraste de claro e escuro com o fundo.
3. Destaque na temperatura oposta à do fundo (fundo frio, destaque quente), mais saturado que o resto. Exceção: trio quente sobre quente, em que o destaque é o mais **claro**.
4. Conferir com `python3 teste/cores.py`: apoio sobre fundo de 4,5 para cima se for letra pequena (3 basta em letra grande); destaque sobre fundo de 3 para cima.
5. Ver em preto e branco. Se destaque e apoio somem um no outro, um deles muda de brilho. Verde e vermelho de mesmo brilho somem para quem é daltônico.

### Trios prontos (testados em cena 3D: `cores-8-trios.jpg`)
| Trio | Fundo | Apoio | Destaque | Serve para |
|---|---|---|---|---|
| **Noite e brasa** | `#06252F` | `#F2D9BC` | `#FF7A2E` | carro, app, evento, noite |
| **Papel e tinta** | `#F1E6D0` | `#17130F` | `#E8442A` | marca, aula, frase forte |
| **Limão-choque** | `#FFF21A` | `#171717` | `#8A3FFF` | lançamento, jovem, ousado |
| Garagem | `#07150F` | `#8FC3A8` | `#E3222B` | oficina, esporte |
| Café e luz | `#3A281B` | `#C8792C` | `#F4D9A0` | café, beleza, luxo quente |
| Entardecer | `#E9CDB0` | `#2B2A66` | `#D92B45` | viagem, história, moda |
| Fresco | `#CFE8DC` | `#0E4D45` | `#E8482A` | saúde, pet, comida leve |
| Marca VA | `#0B0A10` | `#7A36FF` | `#FFD60A` | vídeos do Vitor (amarelo bem abaixo de 10%) |

Os três primeiros são os mais versáteis: maior contraste para ler no celular e destaque que não briga. Isso é escolha nossa, pelo teste e pelo contraste. **Nenhum estudo aponta um "melhor trio do mundo".**
No Café e luz e na Marca VA o apoio tem contraste menor (4,2 e 3,6): letra pequena em branco ou no destaque.

O que a pesquisa diz:
- Cores parecidas parecem mais harmônicas, mas o que faz **gostar** da dupla depende mais do contraste de claro e escuro e das próprias cores ([Schloss e Palmer, 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3037488)).
- A harmonia de três cores é prevista pela média das três duplas ([Ou e outros, 2011](https://plosjournal.deepdyve.com/lp/wiley/additivity-of-colour-harmony-urtO4PREgN)). Por isso conferimos dupla por dupla.
- O diferente é mais lembrado, e mais ainda quando contrasta com o fundo ([efeito Von Restorff](https://en.wikipedia.org/wiki/Von_Restorff_effect)). É a função do destaque.
- 60/30/10 é guia, não lei ([Vision Australia](https://visionaustralia.org/business-consulting/digital-access/Creating-accessible-digital-colour-palettes-60-30-10-design-rule)).

(Fontes lidas por resumo de busca, não o artigo inteiro.)

## 2. Letra (tela de 1080 × 1920)
- **Três tamanhos bem diferentes:** apoio 44 a 64 px, frase 80 a 110 px, palavra-chave 180 a 320 px. A palavra-chave tem de 3 a 5 vezes o apoio. Valores de partida, estimados nos quadros das referências.
- **Duas vozes, no máximo 2 famílias:** uma pesada (Montserrat ExtraBold, Archivo Black, condensada alta) e uma serifada itálica fina para a palavra de emoção.
- **Frase em bloco apertado:** linhas quase encostando, a pequena encaixada no canto da grande.
- **Uma palavra na cor de destaque.** O resto em apoio ou branco.
- **Atrás e na frente:** palavra-chave atrás da pessoa ou do objeto, frase na frente. Nunca cobrir olhos ou boca, e a palavra tem que continuar legível com a parte coberta.
- **Letra em arco** em volta da cabeça ou do objeto: só frase de até 4 palavras.
- **Vazio é parte do layout:** frase curta com metade da tela livre parece mais cara que tela cheia.
- Margem lateral de 80 px; zona segura vertical de y 220 a 1500.

Layouts para escolher **um** por vídeo:
| Layout | Montagem |
|---|---|
| Cartaz calmo | frase em cima, vazio no meio, objeto embaixo com a luz de destaque |
| Palavra gigante | uma palavra de lado a lado, objeto na frente cobrindo parte |
| Revista | serifada itálica, texto miúdo, linhas finas, um objeto recortado |
| Pessoa e legenda | palavra-chave atrás da cabeça, frase no peito |
| Lista que se completa | exemplo no meio, itens entrando um por um ao lado |
| Marca parada | logo fixo no centro, o mundo troca atrás |

## 3. Câmera (um jeito principal por vídeo)
| Jeito | Quando |
|---|---|
| Mergulho: entra na tela, na letra ou no buraco do objeto | passar de um mundo a outro |
| Recuo com giro leve e camadas desfocadas | revelar o todo |
| Macro com luz rasante | mostrar qualidade e material |
| Objeto parado, fundo que troca | variedade, marca |
| Pessoa ao centro, aproximação a cada frase | fala, venda |

Desfoque de fundo só quando há algo no primeiro plano para separar.

## 4. Luz e material
- Um ponto mais claro por cena, no que importa.
- Principal de lado, preenchimento em 30 a 50% dela, e a borda na **cor de destaque**.
- Chão que reflete um pouco: repete o destaque sem pôr mais objeto.
- A mesma forma em materiais diferentes (vidro, pedra, metal) mostra variedade sem trocar de assunto.
- No Blender: transformação de cor "Khronos PBR Neutral" para manter cor forte. Emissão do destaque baixa (0,2 em fundo claro, 0,5 em escuro): acima disso a cor lava e o vermelho vira rosa.

## 5. Conferência
- [ ] Dá para dizer qual cor é fundo, apoio e destaque?
- [ ] O destaque está na luz **e** na palavra-chave, e em mais nada?
- [ ] Funciona em preto e branco e em miniatura de 150 px?
- [ ] Três tamanhos de letra, um layout, um jeito de câmera?
- [ ] Alguém que viu a referência reconheceria o vídeo? Se sim, mudar.

## 5b. Cenário em 3D (lição de 31/12/2026)
- Nenhum prédio só de fachada: lateral, fundo, telhado e outro prédio atrás. Rua com dois lados e ponto de fuga.
- Uma imagem parada bonita não basta: conferir também a câmera. Tudo de lado, com a mesma parada em cada cena, cansa.
- Antes em cinza repetido em toda cena mata a cor do vídeo. Usar uma vez, no máximo.
- Bicho: contar os membros na silhueta. Rabo levantado na frente do corpo parece pata.
- Céu fotografado (HDRI), asfalto que espelha e névoa por distância são o que mais aproxima do real.

## 6. Sempre que o Vitor mandar uma referência (regra permanente, 28/12/2026)
1. Ver quadro a quadro, ouvir a fala e medir cor e trocas.
2. Tirar **pelo menos uma** lição de cada arquivo, mesmo do repetido.
3. Lição que muda o jeito de trabalhar entra nesta skill. O que não for usado agora entra na `moldes/biblioteca-de-templates.md` como **guardado**.
4. Contar para ele, em português simples, o que cada um ensinou.
5. Copiar só a técnica. História, objeto, frase, telas e ordem são nossos.

## Outras skills que ajudam
No repositório `Jogos-e-s-rie-para-o-canal-`: `lighting-design` (luz), `create-game-assets` (coerência de paleta), `game-feel` (peso do impacto), `video-directing` (planos com personagem). No `motor-de-animacao`: `dramaturgia-visual` (roteiro e função do plano). Não ajudam aqui: `camera-systems`, `animation-systems`, `narrative-design` (são para jogo jogável). `shader-programming` só em cena feita em código no navegador.
