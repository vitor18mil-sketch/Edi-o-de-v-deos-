# Ficha: Barulho vira música (comercial de um fone que não existe)

**Situação (27/12/2026): ideia e edição aprovadas ("achei criativo", "a edição tá legal"). Visual do teste REPROVADO: "amador demais essas cores ou design, o template e fonte", "não tá com cara de profissional e elegante". Vale a seção "Visual novo" no fim. Prova de imagem e remix APROVADOS em 27/12/2026 ("o remix está muito bom", "pode produzir completo"), com o pedido de limpar as partes "sujas" do remix. Fase: vídeo completo de 30,2 s APROVADO em 27/12/2026 ("Ficou absurdo").**
Pedido dele: "Quero um vídeo produzido nesses níveis, anunciando algum 'produto'", com duas referências.

## O que as referências ensinam (só a característica)
- **Comercial de bebida:** uma pergunta abre e a resposta fecha; o produto nunca sai de cena; as cenas de uso nascem dele; uma cor de destaque.
- **Filme de letras em 3D:** a palavra mora num objeto físico, não flutua; a câmera atravessa os objetos sem corte; borrão forte só no movimento; objeto desmontado no ar no meio do vídeo.
- **Não usar:** lata, rótulo, contador de ml, linha de neon, tevês antigas, pista com portais, câmera de cinema, luz verde ou turquesa com laranja, "comente a palavra".

## Entender
- **Para quem:** qualquer pessoa que venda alguma coisa. Reels.
- **Sentir:** alívio e energia. **Entender:** ele faz comercial de qualquer produto, até de um que não existe.
- **Frase única:** "Esse fone não existe. O comercial, sim."

## Estilo: produto em ação
- **Técnica principal:** o fone é a âncora, numa tomada contínua; a câmera passa por ele e o mundo muda.
- **Apoio 1:** os barulhos dos objetos viram a bateria da música (é a própria promessa do fone).
- **Apoio 2:** fone desmontado no ar, na virada da música (mostra acabamento).
- **Skills:** `padrao-de-animacao`, `espiao-engenharia-reversa` (leitura das referências), `ferramentas-som`.
- **Fora:** personagem, filmagem, glitch, narração, fundo roxo, cartão final separado, números e promessas técnicas inventadas.

## Visual
- **Cor com sentido:** barulho é cinza e frio; quando o fone entra, a cor chega. Um destaque só: **laranja-vermelho** (fone e parede da mesma cor). A furadeira perdeu o verde-limão para não disputar.
- **Fone:** desenho nosso, modelado do zero, sem marca real. Objetos: Poly Haven (CC0), textura por textura conferida.
- **Letra:** Montserrat ExtraBold como peça física da cena. **Aviso:** "projeto demonstrativo • produto fictício" legível o tempo todo.
- **Som:** gravações reais (alarme, martelo, panela, furadeira, grito de "hey" no megafone; o telefone antigo saiu por não se reconhecer rápido); a música nasce delas. A música nunca é cortada: ela começa ali.

## Cena por cena (cerca de 20 s)
| Tempo | Vê | Letra | Som |
|---|---|---|---|
| 0 a 3,5 s | despertador, megafone, martelo, panela e furadeira vindo para cima da câmera | "O mundo é **barulho.**" | cada um com o seu som |
| 3,5 a 5 s | o fone atravessa e fecha; tudo congela no ar | "Coloca." | clique; fica só o ar |
| 5 a 9 s | a cor chega; os mesmos objetos batem no ritmo | "Agora é **música.**" | os barulhos viram bateria |
| 9 a 13 s | o fone se abre em peças no ar e fecha | nenhuma | a música cresce |
| 13 a 16,5 s | tudo orbita o fone no ritmo; close final | nome fictício do fone | auge |
| 16,5 a 21 s | mesma cena, a luz baixa e a logo acende atrás do fone | "Esse fone não existe. **O comercial, sim.**" e a assinatura | cauda |

## Travas
1. Ok do Vitor na ideia. 2. Teste de cerca de 6 s (barulho, fone fecha, primeira batida). 3. Só então o vídeo inteiro.

## Teste de 6 s: números que valem para o vídeo inteiro
- 24 quadros por segundo, 120 batidas por minuto: uma batida a cada 12 quadros. Fone fecha no quadro 60; música e cor entram juntas no 84.
- "Coloca." fica dentro do vão do fone quando ele passa. As letras de "barulho." se soltam para as bordas e param no ar.
- Som: volume final perto de -16, limitador abaixo de 1 dB, sem distorção. Os barulhos reais ficam por cima da música do ElevenLabs.

## Para o vídeo inteiro (apontado pelo inspetor no teste, nota 8,0 na primeira versão)
- Base da música contínua entre as batidas: no teste ela some por instantes perto de 4,9 e 5,1 s.
- Na parte do produto, tirar objetos de perto do fone: os cinco competem com ele.
- Apagar o "CE" do megafone.
- Preencher o centro vazio logo no começo (0,3 a 0,45 s).

# Versão completa (pedido de 27/12/2026)
Ele pediu: fone desmontando peça por peça, som saindo de cada lado em momentos diferentes, paleta específica com cores que combinam, estilos musicais diferentes que viram um remix.

**Estilo continua um só: produto em ação.** Cada pedido entra como coisa que o fone faz, não como efeito solto.
- **Principal:** tomada contínua com o fone de âncora.
- **Apoio 1:** cada som tem um objeto, um lado e uma cor (barulho, estilo musical, lado do fone).
- **Apoio 2:** fone desmontado no ar; cada peça sai numa batida e, ao voltar, traz um estilo. É a montagem que cria o remix.

## Paleta
A paleta "pôr do sol" (vermelhão, coral, violeta chapados) foi descartada junto com o visual do teste. Ver "Visual novo".

## Tempo (24 quadros por segundo, 120 batidas por minuto, compasso de 48 quadros)
| Quadros | Tempo | Vê | Letra | Som |
|---|---|---|---|---|
| 0 a 84 | 0 a 3,5 s | barulho e fone fechando (igual ao teste) | O mundo é barulho. / Coloca. | barulhos, clique |
| 84 a 180 | 3,5 a 7,5 s | cor chega, objetos batem no ritmo | Agora é música. | hip-hop, dos dois lados |
| 180 a 228 | 7,5 a 9,5 s | câmera vai ao alto-falante **esquerdo**, ele pulsa e a onda sai dele | Rock. | rock, só à esquerda |
| 228 a 276 | 9,5 a 11,5 s | passa por dentro do arco até o **direito** | Samba. | samba, só à direita |
| 276 a 324 | 11,5 a 13,5 s | um lado responde ao outro, a cada batida | nenhuma | rock à esquerda, samba à direita, alternando |
| 324 a 420 | 13,5 a 17,5 s | fone se desmonta **peça por peça**, uma por batida | Eletrônica. | eletrônica crescendo |
| 420 a 468 | 17,5 a 19,5 s | peças voltam em sequência, cada uma encaixa num golpe | nenhuma | cada encaixe traz um estilo |
| 468 a 564 | 19,5 a 23,5 s | fone inteiro, as quatro cores na parede, tudo batendo junto | Remix. | os quatro estilos juntos |
| 564 a 676 | 23,5 a 28,2 s | mesma cena, luz baixa no violeta, logo acende atrás | Esse fone não existe. O comercial, sim. + assinatura | final do remix |

**Regras do som:** mesmo tom e mesma velocidade nos quatro estilos; a música nunca para, só troca de lado; nada 100% de um lado só (resto baixo no outro, para quem ouve com um fone ou no alto-falante do celular).
**Fica de fora:** instrumentos flutuando em toda cena, barras de equalizador, neon, glitch, narração, nome de marca inventado ("Remix." ocupa esse lugar).

# Visual novo (27/12/2026)
Pedido dele: profissional e elegante; coisas mudando conforme as músicas, letras remixando, ambiente mudando.

**O que estava amador:** letra gorda em 3D branco, parede laranja chapada, muitas cores fortes juntas, fone com cara de plástico, lente aberta que deforma.
**Regra nova:** fone igual, metal champanhe igual, câmera igual. Só mudam o lugar, o acabamento do fone e a letra, e mudam **com a música**. Um tom por ambiente, luz de estúdio, letra fina e plana.

| Música | Lugar | Fone | Letra |
|---|---|---|---|
| Hip-hop | estúdio preto, círculo de luz âmbar | grafite | Inter Tight 500 |
| Rock (esquerda) | cortina de veludo vinho, luz de palco | couro bordô | Instrument Serif itálica |
| Samba (direita) | parede cor de areia, sol e sombra de folhas | osso e caramelo | Bodoni Moda |
| Eletrônica | preto, barras de luz violeta | cromado | Hanken Grotesk 300, espaçada |
| Remix | a tela em faixas, um ambiente em cada; as faixas trocam de lugar na batida | cada parte do fone num acabamento | cada letra na fonte da sua faixa, trocando na batida |
| Final | preto com um fundo roxo discreto | grafite | Instrument Serif; assinatura com a logo |

**Paleta:** preto quente `#0B0A10`, vinho `#4A0A12`, areia `#D3BDA4`, âmbar `#A9713B`, violeta da marca só como luz `#7A36FF`, champanhe `#C9A882` no metal, creme `#EDE6DA` na letra.
**Fontes:** todas com licença SIL OFL (uso comercial livre). A regra de Montserrat ExtraBold sai **só deste vídeo**, porque ele achou a fonte amadora; a logo não muda.
**Quatro fontes de propósito:** cada uma é a voz de um estilo e o remix depende disso. Fora do remix, uma por cena.
**Começo do vídeo (barulho):** refazer no mesmo padrão: preto, objetos escuros com contorno de luz, letra plana.
**Sai:** paredes chapadas, ondas em relevo, anéis coloridos, letra em 3D, objetos coloridos.

**Prova enviada em 27/12/2026** (6 imagens e rascunho do remix de 27,5 s), **aprovada** no mesmo dia. A corrigir no vídeo: no remix, a barra de luz não pode cruzar o "x"; em toda cena falta pôr o aviso "projeto demonstrativo • produto fictício".

## Produção (27/12/2026)
- **Remix limpo** (`completo/remix2.py`): a sujeira não era afinação, era excesso (três baterias e dois graves juntos, alarme desafinado por cima). Regra: uma bateria, um grave e um instrumento principal por vez; os outros respondem nos espaços.
- **Rascunho em movimento antes do render cheio**: corrigiu faixas finas demais (fiapos), letra do Remix perto da borda e final curto (a assinatura ganhou tempo; o vídeo foi para 28,2 s).
- **Entrou como detalhe do ambiente:** sombras dos objetos do barulho dentro do círculo âmbar, uma por batida (é o barulho virando bateria); no diálogo entre rock e samba, a divisão da tela pende para quem toca.
- **Arquivos:** `roteiro.py` (tempos e faixas), `intro.py` (barulho), `filme.py` (os quatro ambientes e o final), `junta.py` e `fecha2.py` (montagem), `cheio.sh` (render completo, retomável).

## Gancho novo (27/12/2026, ele respondeu "Sim")
"O mundo é barulho" era fraco sem som e não deixava pergunta. Entra uma **abertura de 2 s** antes do despertador: fone nítido e "Esse fone não existe.", completo em cerca de 0,6 s; a resposta "O comercial, sim." só vem no fim. O fone gira um passo a cada tique de relógio (4 tiques, gravação CC0, Freesound 417593) e o **disco dele vira o mostrador do despertador**. O vídeo vai para 30,2 s; nada do que já foi renderizado muda. Arquivos: `abertura.py`, `som_abre.py`.
**Lição para os próximos:** o gancho tem que funcionar no mudo e deixar uma pergunta que só se responde no final.

## Entrega (27/12/2026)
Inspetor: 8,4 antes das correções. Corrigido na montagem (`corrige.py`, `cor_final.py`, `fecha3.py`): logo oficial por cima (dentro do 3D ela saiu com riscos e cor lavada), letras do Remix inteiras (a fonte segue a faixa do centro da letra, a cor inverte sobre a areia), aviso longe da haste do fone, cortina puxada para o vinho, assinatura mais cedo, queda na música perto de 7,1 s preenchida com a cauda dela mesma, rock e samba mais fortes.
**Ponto fraco conhecido:** o fone desmontado (15,7 a 21 s) ficou pequeno e à esquerda; aproximar e centralizar pede novo render de cerca de 3 h. O "CE" do megafone ainda aparece bem apagado. Ponto final nas palavras soltas saiu de propósito.
**Lições:** logo sempre aplicada na montagem, nunca como textura no 3D; letra que muda por faixa vai em camada separada; conferir o rascunho em tamanho de celular antes do render longo.
