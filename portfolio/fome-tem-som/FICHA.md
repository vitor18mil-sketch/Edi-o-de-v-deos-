# Ficha do Diretor: Fome tem som

**Situação:** ficha com ok do Vitor em 01/01/2027. **Teste de 5,7 s entregue em 01/01/2027, aguardando ok; não fazer o vídeo inteiro antes.** Código em `teste/`. Destino: portfólio e também perfil (sugestão do Claude).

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

## Cenas (15 s)
| Tempo | Vê | Letra | Som | Vira a próxima |
|---|---|---|---|---|
| 0 a 2 s | carne bem de perto, brilho e fogo | nenhuma | só chapa e fogo | fogo sobe |
| 2 a 5 s | carne grelhada inteira | "Fome tem som" | música entra | fogo cobre a tela |
| 5 a 9 s | crua, grelhada, fogo, em golpes | uma palavra por golpe | batida | mesma forma redonda |
| 9 a 12 s | lanche montado | nenhuma | pão e pausa da própria música | o redondo vira a logo |
| 12 a 15 s | logo fictícia e assinatura | "projeto demonstrativo • marca fictícia" | final da música | volta ao fogo |

## Material (API do Pixabay testada em 01/01/2027: funciona)
- 4K, srb_films: 124823 e 124821 (crua com fogo), 124829 e 124830 (grelhada; são a mesma tomada, contar como uma).
- **Falta:** lanche montado com luz escura. O 36007 é Full HD em cozinha branca e não casa. Achar antes de produzir.
- Licença do Pixabay (resumo lido na fonte em 01/01/2027): livre para usar e adaptar, sem crédito; não pode revender o clipe puro nem usar comercialmente clipe com marca reconhecível. Falta ver se o nome da marca fictícia está livre.
- **Os clipes do srb_films repetem quadros** (dizem 60 por segundo). Usar só os únicos (`teste/u.py`), senão a câmera lenta engasga.
- Fogo filmado vem amarelo-limão: `grade()` em `teste/v.py` leva para âmbar.
- Música: blues do ElevenLabs, 95,7 BPM, golpes em 0,673 / 1,289 / 1,602 / 1,916 s. Chapa e fogo: gravações CC0 do Freesound 468911 (timothyd4y), 244926 (hnhnh), 186374 (samararaine). Chiado gerado por IA mediu como estática: não usar.
