# Ficha: comercial de camisetas para uma loja (30/12/2026)

Pedido do Vitor: "um comercial, não precisa ser longo", para Reels e Stories, e depois: "Faça um comercial bem feito, com uma música muito boa, não precisa ter narração nenhuma".

- **Frase única:** a loja de joias também tem camiseta, com o mesmo cuidado.
- **Gancho:** "Elegância também veste camiseta." **Fecho:** "Qual é a sua?", com as seis camisetas juntas, o nome da loja e o contato.
- **Estilo:** produto em ação, visto de cima. **Duração:** 16,9 s, vertical, 30 quadros por segundo.
- **Técnica principal:** o vento muda a sombra das folhas e, atrás dela, a camiseta vira outra.
- **Apoio:** tecido que cai e assenta com ondas; câmera que chega perto da estampa e recua.
- **Visual:** creme rosado (fundo), marrom-escuro (letra), cobre (destaque), tirados do perfil da loja. Uma mesa só, um sol só, do começo ao fim.
- **Letra:** Cormorant Garamond, Allura e Jost (licença OFL, pacotes @fontsource). A letra é tinta na mesa: recebe a mesma luz e sombra.
- **Música:** "Cat Walk", de Arulo (Mixkit). Licença lida em 30/12/2026: pode em rede social e anúncio na internet, trabalho comercial incluído; não pode em TV, rádio, jogo ou CD. Começa 6 batidas antes da virada, 6 compassos cheios e o final original.
- **Fica de fora:** narração, efeito sonoro, fundo escuro, neon, letra gorda, modelo inventado, preço, "nova coleção" e qualquer qualidade que a cliente não confirmou.

| Batida (0 = virada, 2,77 s) | O que se vê |
|---|---|
| -6 a 0 | camiseta de perto, a frase se escreve na mesa |
| 0 | recua e mostra a primeira inteira |
| 2 | a sombra passa e ela vira a azul |
| 4 a 8 | a verde cai por cima; perto do símbolo |
| 8 a 12 | a estampa grande, de perto, e recuo |
| 12 a 16 | a sombra passa e vira a azul-acinzentada |
| 16 a 20 | a preta cai; perto das letras |
| 20 a 23 | as seis caem na mesa, uma por toque (20, 20,5, 21, 22, 22,5, 23) |
| 23,4 ao fim | "Qual é a sua?", logo da loja e contato |

## Regras da peça
- A imagem reta vem de IA e erra: colocou símbolo de outra marca na gola, embaralhou letras e inventou etiquetas. Comparar sempre com a foto real.
- **A estampa sai da foto real:** endireitar, separar branco e preto do tecido e aplicar na camiseta reta com o interior da estampa da IA apagado (`p_estampas.py`).
- Etiqueta e adesivo somem com a cor da volta mais a trama de um pedaço vizinho (`limpa.py`).
- Assinatura com a logo oficial da loja, tirada da captura do perfil em 30/12/2026 (`logo.py`): em vez de recortar, mede quanto a logo muda a cor do papel e aplica isso na mesa. Fica como impressão, sem contorno, com o brilho original, e recebe a luz da cena.

- Tecido de perto leva trama fina de malha presa à peça: imagem de IA ampliada fica lisa e parece plástico.
- Limpeza de tecido preto não pode borrar as costuras da gola (aconteceu; `tex.py` devolve o detalhe).
- Sombra de peça que cai cresce aos poucos; se nasce pronta, a mesa pisca.
- `cena.py v i n 1` é a resolução cheia; o último número 2 é só prévia em meia resolução.
- Marcas conhecidas nas peças: a loja precisa confirmar que são originais antes de anunciar.

## Arquivos
`amplia.py` aumenta, `limpa.py`, `p_simples.py` e `p_estampas.py` corrigem, `alfa.py` recorta, `tex.py` prepara, `cena.py` anima `trilha.py` monta o som e `junta.sh` grava o MP4 com a cor certa. `base.py`, `estampa.py` e `prova.py` são da primeira camiseta e da prova de imagem.
