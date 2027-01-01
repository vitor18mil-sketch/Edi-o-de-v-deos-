# Ficha do Diretor: Fome tem som

**Situação:** ficha com ok do Vitor em 01/01/2027. Teste de 5,7 s **aprovado** em 01/01/2027. Vídeo inteiro de 17,3 s, versão 2, **aprovado** em 01/01/2027 e guardado como possível portfólio. Código em `teste/` e `completo/`. Destino: portfólio e também perfil (sugestão do Claude).

**Para quem:** hamburgueria e lanchonete. Portfólio do @vitorantonio.edita, Reels.
**Sentir:** fome. **Entender:** um vídeo bem editado vende o lanche antes do preço.
**Frase única:** "Fome tem som."

## Estilo: filmagem real editada
Comida é sempre real (regra do projeto). O ritmo nasce do som da chapa, do fogo e da música.

## Técnicas
- **Principal:** uma forma vira a outra. A carne redonda fica no mesmo lugar e tamanho: crua, grelhada, lanche montado, logo.
- **Apoio 1:** letra dentro da cena, atrás da carne, acesa pelo fogo.
- **Apoio 2:** o fogo cobre a tela e, quando baixa, a cena já é outra.

**Fica de fora:** glitch, tela girando, cores chapadas, 3D, narração, rosto, preço, cidade. Tiram a fome ou a cara de comercial.

## Visual travado
- **Cor:** preto, carne quente, laranja do fogo. Roxo só na assinatura.
- **Letra:** Anton (OFL). **Câmera:** aproxima devagar. **Textura:** grão leve.
- **Música:** original, ElevenLabs. **Efeitos (gravação real):** chapa, fogo e uma mordida ou pão.

## Cenas do vídeo inteiro (17,3 s; termina na pausa da própria música)
Mudança em relação à proposta: cada cena mostra **um som**, com uma palavra só. Prova a frase única.
| Tempo | Vê | Letra | Som | Vira a próxima |
|---|---|---|---|---|
| 0 a 2 s | carne crua de perto | nenhuma | só chapa e fogo | fogo cobre a tela |
| 2 a 4,5 s | carne grelhada | "FOME TEM SOM" | música, um golpe por palavra | golpe |
| 4,5 a 7 s | carne mais perto | "CHIA." | chapa sozinha na pausa da música | fogo |
| 7 a 9,5 s | brasa | "ESTALA." | brasa sozinha na pausa | fogo |
| 9,5 a 12 s | lanche montado, batata caindo no golpe | "CROC." | mordida crocante no impacto | golpe |
| 12 a 14,5 s | golpes: carne crua, brasa, batata; para na carne com fogo | nenhuma | batida, depois chapa sozinha na pausa | fogo |
| 14,5 a 17,3 s | marca "Chiado na Brasa" e assinatura | marca | final da música e chapa | |

"projeto demonstrativo • marca fictícia" só no final, pequeno, embaixo da assinatura (pedido do Vitor em 01/01/2027). Fontes: Anton e Montserrat.

## Material (API do Pixabay testada em 01/01/2027: funciona)
- 4K, srb_films: 124823 e 124821 (crua com fogo), 124829 e 124830 (grelhada; são a mesma tomada, contar como uma).
- Lanche: 79561 (koudyt, real, fundo preto, Full HD). Brasa: 8625 (KlausHausmann, Full HD). Chamas da marca: 132774 (adege, 4K).
- **Fora:** série 381236 a 381248, lanche com fogo muito bonito, mas marcada como IA. Comida é sempre real.
- Nome "Chiado na Brasa": busca simples em 01/01/2027 não achou negócio igual (não é consulta de marca registrada).
- Licença do Pixabay (resumo lido na fonte em 01/01/2027): livre para usar e adaptar, sem crédito; não pode revender o clipe puro nem usar comercialmente clipe com marca reconhecível. Falta ver se o nome da marca fictícia está livre.
- **Os clipes do srb_films repetem quadros** (dizem 60 por segundo). Usar só os únicos (`teste/u.py`), senão a câmera lenta engasga.
- Fogo filmado vem amarelo-limão: `grade()` em `teste/v.py` leva para âmbar.
- Música: blues do ElevenLabs, 95,7 BPM, golpes em 0,673 / 1,289 / 1,602 / 1,916 s. Chapa e fogo: gravações CC0 do Freesound 468911 (timothyd4y), 244926 (hnhnh), 186374 (samararaine). Chiado gerado por IA mediu como estática: não usar.

## Aprendido na revisão
- Lanche filmado em fundo preto fica no fundo preto: trocar o fundo deixou contorno e pareceu colagem. Luz de fundo só somada, bem fraca.
- A carne vende mais que o lanche disponível: lanche em 2,5 s, final volta para a carne.
- Brasa com pouco tratamento: o filtro de fogo apagava a textura dela.
- Sons novos, CC0 do Freesound: brasa 637523 (kyles), croc 364923 (Rudmer_Rotteveel) e 573577 (vibritherabjit123).
- Pontos fracos: as 4 viradas usam a mesma labareda (muda lado e tamanho) e o lanche é simples, sem queijo aparente.
