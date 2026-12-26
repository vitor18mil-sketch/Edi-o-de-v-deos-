# Ficha do Diretor: A pedra (vídeo inteiro)

Teste de 8 s **aprovado** em 26/12/2026 (visual e música). Os 6 objetos foram aprovados na prévia (26/12/2026) e ele mandou **fazer o vídeo completo direto, sem mandar teste**.

**Para quem:** qualquer pessoa que precise de um vídeo. Reels do @vitorantonio.edita.
**Sentir:** surpresa e um sorriso. **Entender:** se uma pedra fica assim, o meu também fica.
**Frase única:** "Isso é uma pedra. Imagina com o que é seu."
**Duração:** 22 s, 24 quadros por segundo, 1080×1920.

## Estilo: cinema
A piada depende do contraste: tratamento de filme caro numa coisa sem valor nenhum.

## Skills
| Usa | Por quê |
|---|---|
| `padrao-de-animacao` | curva, golpe na batida e conferência |
| `ferramentas-som` | escolher e medir os efeitos |

Não usa: `espiao` (a ideia não vem de vídeo de ninguém), personagem.

## Técnicas
- **Principal:** a luz revela. Ela abre o vídeo, mostra a pedra e faz cada troca.
- **Apoio 1:** a letra é objeto da cena e acende atrás dele, com um pedaço coberto por ele.
- **Apoio 2:** uma coisa vira a outra. O objeto gira, passa pelo lado da sombra e volta para a luz já sendo o próximo.

**Fica de fora, e por quê:** rajada e corte rápido (tiram a calma da piada); glitch e wipe (chamam atenção para o efeito); tela de celular e narração (explicam demais); cenário novo a cada objeto (vira mistura: é o mesmo chão e a mesma luz sempre); comida e cabelo (regra: só filmagem real).

## Qualidade (pedido do Vitor: "renderiza bem, não quero nada com cara de blur ou sem renderizar")
- Render em **resolução cheia**, sem ampliar. Mínimo de 48 amostras na pedra e 32 nos objetos; prova visual antes do render longo.
- **Tudo em foco:** sem fundo nem frente desfocados. Borrão de movimento só nos 3 ou 4 quadros da passagem pela sombra.
- Pedra com detalhe fotografado (`rock_boulder_dry`) por cima da textura escaneada, na cor e no relevo.
- Texturas dos objetos em 2K ou mais; borda facetada recebe subdivisão.
- Sem poeira na frente do objeto (virava ponto solto sem desfoque).

## Visual travado
- **Luz e cor:** fundo azul bem escuro, luz quente de um lado e fria do outro. Cor natural de cada objeto. Roxo e amarelo só na logo do final.
- **Câmera:** aproxima devagar, sem parar. Um tremor curto só em "pedra."
- **Letra:** Playfair itálica no apoio ("sua"), Montserrat na palavra forte ("arte."). Sempre no mesmo lugar.
- **Música:** a aprovada, 90 batidas por minuto. A atual some depois dos 8 s: gerar a continuação no mesmo estilo e emendar no compasso, mantendo a abertura aprovada igual. Nunca silenciar.
- **Efeitos:** 3 no total: luz ligando, letra acendendo e um som grave e curto de giro.

## Cena por cena (1 compasso = 2,67 s)
| Tempo | Vê | Letra | Som | Vira a próxima |
|---|---|---|---|---|
| 0 a 2,7 s | borda de um "planeta", luz mais cedo que no teste | nenhuma | tambores acendem a luz | entra o grave |
| 2,7 a 4 s | silhueta no chão molhado | nenhuma | grave | a luz esfria aos poucos, a pedra mantém o tamanho |
| 4 a 8 s | é só uma pedra | "Isso é uma **pedra.**" | luz ligando; golpe principal em 5,3 | a pedra começa a girar |
| 8 a 9,3 s | busto de mármore (ele também é pedra) | "sua **arte.**" | batida | gira |
| 9,3 a 10,7 s | bola de couro | "seu **time.**" | batida | gira |
| 10,7 a 12 s | despertador, ponteiro andando | "seu **tempo.**" | batida | gira |
| 12 a 13,3 s | baú | "sua **história.**" | batida | gira |
| 13,3 a 14,7 s | ukulele | "sua **música.**" | batida | gira |
| 14,7 a 16 s | pato de borracha | "sua **ideia maluca.**" | respiro da música | gira |
| 16 a 18,7 s | a pedra de volta, igual | "Imagina com **o que é seu.**" | golpe final | a luz respira e a frase dá lugar à logo |
| 18,7 a 22 s | **mesma cena, mesma pedra:** a logo oficial acende atrás da pedra, como as frases | logo, @vitorantonio.edita, "Orçamento na DM" | cauda da música | |

## Materiais e licenças
- Poly Haven, CC0: `moon_rock_02`, `asphalt_02`, `rock_boulder_dry`, `marble_bust_01`, `dirty_football`, `alarm_clock_01`, `treasure_chest`, `Ukulele_01`, `rubber_duck_toy`.
- **Descartada:** `Camera_01`, tem marca real gravada na lente.
- Música e efeitos: ElevenLabs. Fontes: Montserrat e Playfair Display (OFL).

## Teste da mistura
- [x] Estilo em uma palavra: cinema
- [x] Começo, meio e fim com o mesmo chão, luz e letra
- [x] 1 técnica principal e 2 de apoio, cada uma com motivo
- [x] Ideia, objetos, frases e ordem nossos
- [x] Licenças servem para post e anúncio na internet
- [x] Sem cidade, preço, rosto de pessoa, comida ou marca

## Final (pedido do Vitor em 26/12/2026)
O cartão com fundo roxo foi **recusado**: "parece que essa minha identidade do final está quebrando o vídeo", "tem que casar com a imagem". A logo agora é uma peça da cena: mesma posição das frases, atrás da pedra, refletindo no chão, com as cores exatas da marca.

## Entrega (26/12/2026): aguardando ok do Vitor
22 s, 1080x1920, 24 fps, -14 LUFS. Nota do inspetor: 8,5, com um impedimento, corrigido antes de entregar.
- **Pato:** o modelo glTF vem com os vértices separados nas emendas; suavizar abria furos e uma linha no meio. Soldar os vértices **antes** da subdivisão.
- **Ukulele:** a etiqueta interna tinha nome de marca; apagada da textura. Conferir textura por textura, não só o objeto de longe.
- **Cor:** ao codificar, converter mesmo para bt709 (`scale=out_color_matrix=bt709`), não só marcar o arquivo; senão o roxo da marca sai do tom.
- **Pontos fracos conhecidos:** começo escuro (0,7 s) e primeira palavra só em 4,7 s; usar capa clara no post. "time.", "história." e "ideia maluca." ficam menos de 1 s na tela.

## Versão 2 (26/12/2026): aguardando ok do Vitor
19,3 s. Pedido a partir da análise que ele mandou. Nota do inspetor: 9.
| Tempo | Mudou |
|---|---|
| 0 a 1,3 s | abre com o "planeta" já iluminado; "Isso é uma" em 0,7 s, parada na tela |
| 1,3 a 2,7 s | silhueta e pedra de frente passam atrás da frase; "**pedra.**" no golpe em 2,7 s |
| 13,5 a 16,4 s | "Imagina o que dá pra fazer **com o que é seu.**" |
| 16,7 a 19,3 s | logo, @ e "Orçamento na DM", 2,7 s |
- **Música:** nenhum corte no meio; ela começa um compasso depois, num golpe que já existia.
- **Objetos mantidos:** o vídeo não é de nicho (pedido dele); prova de nicho é papel do portfólio.

## Versão 3 (26/12/2026): só o som. **Aprovada pelo Vitor em 26/12/2026**
Ele disse que a música estava "meio estourada" no volume alto. Causa: uma camada de distorção que eu tinha somado aos tambores (1 a 2,5 kHz até 13 dB acima da música original nos golpes). Saiu a distorção, o subgrave ficou mais leve, os efeitos de luz caíram pela metade e o volume foi de -14 para -15 LUFS (`completo/som_v3.py`).
