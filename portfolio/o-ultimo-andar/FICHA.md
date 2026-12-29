# Ficha: O último andar

**Situação (29/12/2026): teste de 11,4 s REPROVADO pelo Vitor: "estranho essa estética do elevador", "muita cara de IA amadora", "não está tendo uma conexão com as imagens dentro". Parado. Motivo: cabine em 3D e filmagens têm luz, câmera e textura diferentes, então o mundo parece uma TV na porta; a cabine é parada e a palavra parece colada.**

## Entender
- **Para quem:** qualquer pessoa que passa o dedo no Reels.
- **Sentir:** curiosidade e espanto. **Entender:** um vídeo bem feito leva a pessoa para outro lugar.
- **Frase única:** "Vídeo bom leva longe."
- **Gancho (funciona no mudo):** botoeira de elevador com um bilhete colado: "Não aperte o último!". Alguém aperta. O que tem lá em cima só aparece no fim.
- **Comentário natural:** "em qual andar você descia?"

## História (passo 0 do diretor)
Três ideias pensadas: (1) uma porta de geladeira que dá em lugares diferentes, descartada por parecer truque solto; (2) um rolo de fita que desenrola mundos, descartada por não ter pergunta; (3) **o elevador proibido, escolhida**: tem alguém dentro (quem assiste), um desejo (ver o último andar), um obstáculo (ele para em todos os outros) e um final que o começo preparou.
- **Regra própria do vídeo:** o que tem no andar entra na cabine e deixa marca. A cabine começa limpa e chega ao topo chamuscada, com neve no canto e névoa no chão.
- **Nunca para:** porta aberta, a câmera anda; porta fechada, a cabine sobe. O visor contando os andares segura até o fim.

## Cores (skill direcao-visual)
Fundo aço escuro, apoio creme (bilhete, visor), destaque roxo, sempre luz e só no botão proibido e na seta. Dentro da porta, cada mundo fica na cor natural da filmagem: a troca de cor é a história.

## Estilo: cinema (um cenário só, uma pergunta)
- **Principal:** a porta que abre. O elevador é sempre o mesmo e cada andar é um mundo gigante.
- **Apoio 1:** a luz de cada mundo entra e bate no aço, no chão e no corrimão de verdade (cálculo de luz, não filtro).
- **Apoio 2:** letra que mora dentro do mundo: a lava cobre, o galho passa na frente, a nuvem engole.
- **Fora:** cidade neon, mar de submarino, xícara, linha de edição, letra gorda em 3D, personagem, narração, transição pronta, triângulo, roxo em fundo (só no botão proibido e na seta do visor).

## Por que é um template
O elevador fica pronto uma vez. Para outro vídeo, trocam-se o bilhete, os andares, as palavras e o último andar. A luz se refaz sozinha, porque foi calculada por pedaço da porta.

## Som
Porta fechada: a música toca abafada, como caixinha de elevador. Porta aberta: a mesma música explode cheia. Ela nunca para nem é cortada. Efeitos: botão, sino, porta, e o som de cada mundo.

## Roteiro do vídeo inteiro (cerca de 24 s, 120 batidas por minuto)
| Tempo | Vê | Letra | Entra na cabine |
|---|---|---|---|
| 0 a 2 s | bilhete e botão roxo; o botão afunda | Não aperte o último! | |
| 2 a 4 s | cabine subindo, luz dos andares na fresta | visor contando | |
| 4 a 6 s | andar 12: vulcão | VÍDEO | fagulhas |
| 6 a 7 s | andares 33 e 56 de relance: show, onda | | |
| 7 a 9 s | andar 88: neve | BOM | flocos |
| 9 a 11 s | andar 142: acima das nuvens | LEVA | névoa no chão |
| 11 a 15 s | rajada de andares, cada um numa batida | | cada um deixa algo |
| 15 a 17 s | espaço, a Terra | LONGE | tudo flutua |
| 17 a 18 s | a luz apaga, o visor mostra "?" | | |
| 18 a 21 s | último andar: a porta abre e o elevador inteiro estava dentro da tela de um celular | O último andar é o seu. | |
| 21 a 24 s | assinatura na mesma cena; a tela do celular volta ao bilhete e o vídeo recomeça | logo, @, Orçamento na DM | |

## Material
- Pexels: 13456698 (lava), 6619308 (neve), 12279778 (nuvens), 3941289 (show visto de cima), 2873484 (onda; surfista ao longe, sem rosto), 3051493 (vapor). Uso comercial liberado.
- Elevador, botoeira e bilhete modelados aqui (Blender). Fontes livres: Six Caps, Antonio, Permanent Marker.
- Música e efeitos: ElevenLabs, originais.

## Cuidados
- Cenário, objeto, frase, ordem e final são nossos. Do vídeo do submarino ficou só a lógica: nunca parar, um medidor que avança e um segredo no fim.
- Sem promessa de número de visualizações.

## Teste (código em `teste/`)
- `cab.py` e `bot.py` modelam e renderizam a cabine e a botoeira (Blender). A luz de cada mundo sai de 45 imagens, uma por pedaço da porta (`bl.sh`, cerca de 13 min); depois disso, trocar o mundo não exige render novo.
- `mundo.py` recorta a filmagem e põe a palavra dentro dela; `comp.py` junta tudo; `som.py` mixa; `fim.sh` gera o MP4.
- Medido: 342 quadros a 30 por segundo, -15,1 LUFS, pico -2,8 dB, nenhum quadro parado, sons a menos de 75 ms da imagem.
- **Erro que não pode voltar:** trocar a imagem de textura entre renders com dados persistentes no Blender não atualiza a luz; usar valores no material.
- **Pontos fracos:** 1,5 s de cabine fechada antes da primeira porta (dá para encher com a luz dos andares passando); o surfista aparece pouco.
