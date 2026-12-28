# A terceira cor
Pedido do Vitor (27/12/2026): vídeo no estilo de uma referência dele (duas cores básicas, a terceira revoluciona a imagem), bem autoexplicativo, com bastante luz e identidade própria. "Não quero que copie igualmente, as mesmas cores"; pesquisar outras combinações; templates prontos, não cena completa; não precisa ser carro.
**Fase: teste de 10 s (portal e lago) autorizado em 28/12/2026 ("Pode fazer"). Entregue em 28/12/2026, aguardando ok. O vídeo inteiro só depois do ok dele no teste.**

## Direção atual (28/12/2026): lugares reais, um dentro do outro
Pedido dele: as imagens dos cartazes estavam melhores; "como se fosse entrando em cada cidade, os cenários interligados": um lago, uma rua, um prédio, "uma arquitetura", cada um com as suas cores. Mandou uma rolagem de paletas como gosto de cor: quase todas são tiradas de **foto real**, com luz e muitos tons, nunca cor chapada.
- **Estilo:** filmagem e foto real editada. **Técnica principal:** a câmera entra num lugar e sai no próximo. **Apoio:** a terceira cor é tirada da própria foto e volta (separação de cor), letra curta.
- **Texto:** "Falta uma cor." com um círculo vazio; a cor entra; "Agora sim."

| Lugar | Duas cores | Terceira | Onde ela aparece | Foto (Pexels) |
|---|---|---|---|---|
| Lago | verde-lago + pedra | vermelho | barcos | 9407826 |
| Rua | cal + folha | magenta | flores | 38706786 |
| Prédio | azul-céu + carvão | laranja | teto | 3709351 |
| Japão, primavera | azul-frio + neve | rosa | cerejeiras em frente ao Monte Fuji | 31418360 |
| Japão, outono | azul-tarde + neve | laranja | folhas em frente ao Monte Fuji | 6602634 |
| Portal no mar | areia + índigo | carmim | sol grande atrás do portal e reflexo na água | 4026905 |
| Templo na neve | petróleo + marinho | laranja | lanternas que acendem | 38931866 |
| Marca | preto + branco | roxo | logo oficial, na montagem | - |

- **Ligação proposta:** a água do lago reflete a rua e a câmera atravessa o reflexo; na rua ela entra pela porta do fundo e sai no prédio; entra na parte preta do prédio e a logo acende.
- **Japão** (pedido dele em 28/12/2026: "fica muito bonito, do Monte Fuji", rosa e laranja): o mesmo monte vira de primavera para outono. Prova enviada, aguardando ok. O rosa da foto original é mais claro e foi reforçado; o vermelho das folhas foi puxado para o laranja; um poste foi apagado. Código: `prova/japao.py`.
- **Paletas preferidas dele** (28/12/2026, "foram as que mais gostei"): **areia + índigo + carmim** e **petróleo + marinho + laranja**, as do navio e do carro coberto. Levadas para o portal e o templo; prova enviada, aguardando ok. No templo, os nomes de empresas nas lanternas e as placas foram apagados; no portal, céu, montanha e sol foram refeitos e a água é da foto. Código: `prova/paletas.py`.
- **Teste de 10,2 s** (30 q/s, 100 bpm). Pedidos dele: "bem interativo com as letras e cores", "uma cena encaixar na outra", "quando for pintar as cores, não deixa parecer artificial".
  - **A terceira cor é um personagem:** a bolinha vazia do letreiro cai, vira o sol, a câmera passa pelo portal e entra nele, ele encolhe e vira o ponto do "?", o ponto pinga na água e pinta os barcos.
  - **Letra:** "Falta uma cor." → "Agora sim." / "Cadê a cor?" → "Vermelho." No lago ela nasce da água e tem reflexo.
  - **Pintura:** o final é a cor que já estava na foto; o que se cria é o "antes", pela temperatura de cada pixel (sem contorno de máscara), com a mesma luz e a mesma fibra. A cor chega numa frente larga, a partir da gota.
  - **Mar filmado** (Pexels 17142579) no plano do chão; portal recortado da foto; serra redesenhada para tirar prédios.
  - **Som:** hip-hop com koto (ElevenLabs), abafado pela água no lago e aberto de novo na gota, sem corte. Efeitos do Freesound, CC0: 351256 (passagem), 792932 (ponto pousa), 683102 (gota).
- **Abertura nova (28/12/2026, depois de "tudo azul, parece muito artificial"):** sai o portal em contraluz pintado de índigo, o sol desenhado e a serra refeita. Entra a foto de dia (Pexels 18714898), com a cor dela: névoa + petróleo + vermelhão. O "antes" é a madeira cinza; o ponto da frase cai no mar e o vermelho sobe pelos pilares; a névoa do vão se abre e o lago já está lá. A cidade e o barco do fundo ficam atrás da névoa. Código em `prova/portal2m.py` e `prova/portal2.py`. Prova aprovada em 28/12/2026; **teste versão 2 entregue no mesmo dia, aguardando ok**.
  - Tempo: 0,1 s letra; 1,6 s o ponto fica vermelho; 2,4 s cai no mar, na entrada do grave; 2,5 a 3,5 s o vermelho sobe; 3,1 s "Agora sim."; 3,5 a 4,5 s a câmera passa pelo portal, guiada pelo ponto; 5,4 s ele vira o ponto do "?"; do lago em diante, igual à versão 1.
  - Animação: `prep2.py` separa fundo, mar e portal; as ondas são da própria foto, em movimento; a névoa desliza em duas camadas. Som: gota também em 2,4 s; a música abafa já na passagem.
- **De fora:** neon, cidade em 3D, nome de cidade, rosto, marca real (apagar a plaquinha da rua).
- Código: `prova/lugares.py` (as fotos não ficam no repositório).

## Reprovada (28/12/2026): a cidade que só tinha duas cores
**"Não gostei dessa ideia da rua e do neon, tá muito ruim."**
Pedido dele: "algo mais genial, mais diferente. Com uma cidade, letreiros, e a cidade só existe essas duas cores"; "cenas livres, andando, não parada, como se fosse algo acontecendo mesmo"; "aí a terceira cor entraria, com LEDs"; "cores mais fluorescentes". Gostou do fundo do navio (céu laranja, silhueta azul).
- **Frase única:** duas cores funcionam, a terceira acende tudo.
- **Estilo:** cinema. **Técnica principal:** a terceira cor é um **bonde** que atravessa a cidade e acende o que está em volta. **Apoio:** câmera sempre andando; os letreiros da rua contam a história ("FALTA UMA COR"), sem legenda por cima.
- **Duas cores:** azul-índigo (prédios, chão) e laranja do fim de tarde (céu, reflexo, letras). **Terceira:** rosa fluorescente na prova; testadas também verde e ciano.
- **Final proposto:** o último letreiro, no alto de um prédio, é a logo oficial (aplicada na montagem) acendendo em roxo: "A terceira cor é a sua."
- **De fora:** cartazes parados, poltrona, nome de cidade real, marca real, túnel, texto explicando a cor.
- **Aprendido na prova:** luz laranja em prédio azul vira marrom; a sombra precisa de luz azul própria e a névoa tem que ser azul. Poste não pode ficar na frente das palavras.
- Prédios, postes e ar-condicionado: Poly Haven (CC0). Código: `prova/cidade.py`.

As partes abaixo são da versão em cartazes, guardada como referência.

## O que a referência ensina (30,2 s, ouvida e vista quadro a quadro)
- Mesmo desenho três vezes: cor 1, cor 2, "pode até ficar bom", "agora joga um...", resultado. A repetição faz a pessoa esperar a próxima.
- A cor entra na palavra dela; cada bloco dura cerca de 6 s, e a espera entre a segunda e a terceira cor é de 1,5 a 2 s.
- A terceira cor não é só pintada: ela traz um **elemento novo** na arte.
- **Não usamos:** pessoa apontando, cartões de cor à direita, código da cor, site deitado, banana, carro verde, monge, amarelo/preto/roxo, preto/verde/vermelho, marrom/laranja/dourado, as frases dele.

## Resumo
- **Frase única:** duas cores funcionam, a terceira faz parar.
- **Estilo:** letra e arte em movimento (cartaz que acende). Um só.
- **Assinatura nossa:** a terceira cor é sempre um **círculo de luz** que entra e ilumina a cena: luminária, sol, farol, auréola e, no fim, a luz da marca.
- **Som com a mesma ideia:** duas notas tocam juntas e falta algo; a terceira nota entra com a terceira cor e completa o acorde.

## Cores (trios do dicionário de Sanzo Wada, dados abertos do projeto dictionary-of-colour-combinations, MIT; os tons foram ajustados à luz)
| Arte | Duas cores | Terceira | Trio | Por que muda tudo |
|---|---|---|---|---|
| Poltrona "Fica mais um pouco." | pêssego + telha | azul | 186 | tudo quente, entra a única cor fria |
| Navio "Longe daqui." | areia + índigo | carmim | 232 | cena calma ganha um ponto de calor |
| Carro coberto "Ainda não é a hora." | petróleo + marinho | laranja | 155 | tudo frio e escuro, entra a única cor quente |
| Leão "Sem pedir licença." | vinho + sálvia | ouro | 171 | pedra vira metal |
| Marca | preto + branco | roxo | identidade | é a resposta: a terceira cor é a sua |

## Cena por cena (cerca de 26 s, a conferir com a música)
| Tempo | O que se vê | Letra | Som | Como vira a próxima |
|---|---|---|---|---|
| 0 a 2 | poltrona em duas cores, com um lugar vazio na conta das cores | "Tá bonito. Mas falta uma." | duas notas | a luz desce no lugar vazio |
| 2 a 7 | a luminária azul acende, a poltrona fica azul | "Fica mais um pouco." | terceira nota | o círculo cresce e vira o sol |
| 7 a 12 | navio em duas cores; nasce o sol carmim | "Longe daqui." | volta a duas notas, depois a terceira | o sol encolhe e vira farol |
| 12 a 16,5 | carro coberto; os faróis acendem por baixo do pano | "Ainda não é a hora." | idem | o farol abre em anel |
| 16,5 a 20,5 | leão de pedra; a auréola acende e ele vira ouro | "Sem pedir licença." | idem | o anel fica, o resto apaga |
| 20,5 a 26 | nome em branco no escuro; o anel vira roxo e o VA acende | "A terceira cor é a sua." + @ + "Orçamento na DM" | acorde completo | fim |

## Técnicas
Principal: o círculo de luz que liga tudo. Apoio: arte montada na batida; aproximação lenta de câmera.
**De fora:** narração por cima de tudo (a imagem explica sozinha; só entra se o Vitor pedir), tremidas, falha digital, partículas, triângulos, mais de duas fontes.

## Visual travado
Instrument Serif nos títulos, Inter Tight na legenda das cores. Luz de estúdio, tudo em foco. Letra na montagem, logo oficial na montagem. Legenda das cores no alto (y 262), título até y 640, objeto abaixo.
Objetos: Poly Haven (CC0): mid_century_lounge_chair, dutch_ship_large_01, covered_car, lion_head. Sem marca real.

## Teste da mistura
- [x] Um estilo; começo, meio e fim com a mesma letra, o mesmo desenho e o mesmo círculo
- [x] Funciona no mudo: a legenda das cores mostra dois, depois três
- [ ] Música criada e medida antes de travar os tempos
- [ ] Ok do Vitor
