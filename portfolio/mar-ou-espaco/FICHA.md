# Mar ou espaço? (ficha)

Pedidos do Vitor (29/12/2026): ideia de "oceano ou espacial, com cores e movimentos", "algo hipnótico de assistir", em loop, para curtir, comentar e repostar. Depois: "um vídeo que mostre a grandeza do espaço e a beleza do oceano com os animais marinhos", "cores e definições incríveis". Mandou fazer o vídeo completo durante a noite, sem perguntas.

- **Frase única:** o mar e o espaço são o mesmo lugar; muda só de onde você olha.
- **Regra do mundo:** tudo que parece espaço é um bicho do mar. A galáxia é uma água-viva, o planeta com anéis é um cardume, o céu estrelado é a pele de uma baleia, e o rastro dela vira a galáxia do começo.
- **Estilo:** cinema, um plano só, sem corte. Diferente do Abismo: não desce, não tem submarino, medidor nem monstro.
- **Técnica principal:** um mundo inteiro calculado por um programa nosso, com a mesma câmera e a mesma luz do início ao fim. Nada colado, nada gerado por IA de imagem.
- **Apoio:** pulso dos bichos na batida; loop perfeito de imagem e som.
- **Cores:** fundo petróleo quase preto; turquesa, azul e violeta de apoio; destaque laranja-dourado, que é a luz do centro da galáxia e do planeta.
- **Letra:** "Espaço?", "Ou mar?", "É o mesmo lugar." e, no fim, "Olha de novo." Em loop, a pergunta não acaba e vira o comentário. Instrument Serif, branca, com a pontuação dourada. A luz das águas-vivas passa na frente da letra.
- **Assinatura:** cartão final quebraria o loop. Logo oficial pequena e fixa na plaquinha preta do canto, e o @ pequeno embaixo.
- **Som:** só música, sem efeitos. Original (ElevenLabs), 96 batidas por minuto, 12 compassos. Começa com sino e brilho, o peso sobe devagar e a queda entra em 15 s, junto com a baleia. Fim e começo emendam.
- **Fora:** foto colada, túnel, desfoque, cartão final, narração, efeito sonoro, frase de venda.

| Tempo | O que se vê | Letra | Como vira a próxima |
|---|---|---|---|
| 0 a 4 s | galáxia de cima, girando | Espaço? | a câmera desce e os braços viram tentáculos |
| 4 a 9 s | água-viva pulsando, outras ao longe | Ou mar? | a câmera passa por ela rumo a um planeta |
| 9 a 16 s | planeta com anéis: de perto, são peixes; arraias passam | | a câmera passa por baixo do anel e a baleia aparece |
| 16 a 25 s | baleia gigante e filhote, com o céu na pele | É o mesmo lugar. | a cauda deixa um rastro de luz |
| 25 a 30 s | o rastro gira e vira a galáxia | Olha de novo. | o último quadro emenda no primeiro |

1080 × 1920, 30 s.

Entrou durante a produção e combina: raios de luz de superfície (5 a 9,5 s) e galáxias pequenas ao fundo, que são as outras águas-vivas.

**Versão 2 (29/12/2026, pedido do Vitor):** sem frases. Ficam só a logo e o @, pequenos. As letras da tabela acima valem só para a versão 1. Para refazer: `TX=[]` em `codigo/monta.py`.

---

# Versão 3: "O show" (pedido de 29/12/2026)

Pedido dele: pegar o mesmo vídeo, aumentar até a duração da música que ele mandou, "com explosões de cores, vai ser um show visual". A versão 2 fica guardada como está.

- **Duração:** 82,6 s (a música inteira, como ele gravou), um plano só, sem corte, imagem em laço.
- **Música:** escolhida por ele, comercial. Compassos de 1,8645 s, o primeiro em 0,07 s; canto calmo até 54,1 s, subida de 50,3 a 54,1 s e **a explosão em 54,14 s** (compasso 29); depois uma pancada por compasso até o fim, as mais fortes em 59,73, 61,60, 67,20 e 80,29 s. A música não vem para o repositório; publicar com a faixa do próprio aplicativo, sem anúncio.
- **Estilo:** o mesmo, contemplação hipnótica que vira espetáculo. **Técnica principal:** câmera única que atravessa o mundo. **Apoio:** (1) nuvens de cor com volume, sombra e luz do miolo; (2) uma coisa vira outra.
- **Regra do mundo, ampliada:** tudo que parece espaço é bicho do mar, e **a cor é a água deste mundo**: é dela que a baleia salta e é nela que cai.
- **Cor:** até 54 s, a paleta escura de antes, com florações pequenas em cada frase cantada. Depois, cada pancada tem um trio próprio (fogo, coral, lima, ciano, violeta, rosa), nunca tudo da mesma cor.

| Tempo | O que se vê | Música |
|---|---|---|
| 0 a 9,2 | galáxia vista de cima se fecha e vira água-viva | primeira frase |
| 9,2 a 18,7 | jardim de águas-vivas, a câmera passa entre elas | respiro |
| 18,7 a 29,9 | o planeta com anel de peixes acende; arraias passam | segunda frase |
| 29,9 a 44,8 | a baleia surge por trás do anel; golfinhos de luz a acompanham | terceira frase |
| 44,8 a 54,1 | a baleia passa rente à câmera e segue para uma estrela; tudo escurece e a luz é sugada | "estou a caminho" e subida |
| **54,14** | a estrela explode em cor, com a silhueta da baleia na frente | explosão da música |
| 57,9 a 61,6 | a baleia salta de uma nuvem de cor e cai, levantando outra | duas pancadas |
| 61,6 a 69 | fogos de cor que viram águas-vivas, um por pancada | sequência |
| 69 a 76,5 | furacão de peixes, a câmera sobe por dentro | sequência |
| 76,5 a 82,6 | visto de cima, o furacão é uma galáxia; última explosão em 80,29 e volta ao primeiro quadro | final |

- **Fica de fora:** frase, narração, efeito sonoro, corte, filtro por cima, filmagem, tartaruga e outros bichos soltos.
- **Marca:** só o símbolo e o @ pequenos, como na versão 2, aplicados por último.

### Ajustes da versão 3 depois das duas inspeções (30/12/2026)
- Explosões em 5 formatos (bola, anel, jato duplo, espiral, coluna) para não repetir a mesma nuvem.
- Primeira cor já em 1,9 s; câmera passa por baixo da baleia em 38 s; golfinhos entram mais cedo.
- Golfinho nunca chega colado na câmera: o caminho dele é empurrado para fora.
- 78,38 s: explosão menor, que some antes de encher a tela. Os peixes fecham num anel escuro e só então vem a última explosão (80,29 s).
- Corrigido o contorno dos bichos na frente da nuvem (peixes de trás vazavam em volta da cauda da arraia).
