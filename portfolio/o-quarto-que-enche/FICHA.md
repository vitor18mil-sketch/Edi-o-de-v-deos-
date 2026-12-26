# Ficha do Diretor: O quarto que enche

**Para quem:** qualquer pessoa que precise de um vídeo. Reels do @vitorantonio.edita.
**Sentir:** encanto e surpresa. **Entender:** uma ideia pode sair da tela e tomar o lugar inteiro.
**Frase única (aprovada):** "Sua ideia não cabe no aquário."
**Situação:** ficha e frase **aprovadas** pelo Vitor em 26/12/2026. 3 quadros parados **aprovados** em 26/12/2026; ele mandou corrigir os defeitos e animar a travessia. Teste de 3 s da travessia **aprovado** em 26/12/2026. Ele pediu rompimento mais lento, mais água, pingos variados (teste de 4 s em produção) e 3 músicas: ele **escolheu a 3 (Sonho)** e mandou montar o vídeo inteiro. **Vídeo inteiro em produção.**

## Estilo: cinema
Luz, objeto e silêncio. A surpresa só funciona se o começo for calmo e parecer real.

## Skills
| Usa | Por quê |
|---|---|
| `padrao-de-animacao` | curva, atraso do que está solto, uma cena vira a outra, conferência |
| `ferramentas-som` | escolher e medir os poucos efeitos |

Não usa: `espiao` (a ideia não vem de vídeo de ninguém), personagem (sem pessoas em cena).

## Técnicas
- **Principal:** a água atravessa o vidro e toma o quarto. É a frase do vídeo virando imagem.
- **Apoio 1:** luz que revela. O quarto começa quase invisível e só aparece quando a água-viva acende.
- **Apoio 2:** um plano só, sem corte. A câmera recua do aquário até mostrar o quarto inteiro.

**Fica de fora:** pessoas, vidro quebrando (vira acidente e susto), corte, letra durante a cena, glitch, pintura com traço, narração, nicho. Também nada de cama com casal, cobertor, barco ou baleia: são da referência.

## Visual travado
- **Cores:** noite azul, água-viva ciano e roxa (ponto mais claro sempre), laranja só nos peixes. Amarelo só no cartão final.
- **Luz:** a água-viva e a luminária do aquário. Nada mais aceso no quarto.
- **Câmera:** recuo lento e contínuo, com curva.
- **Quarto:** estante com livros, poltrona, planta, quadro na parede, janela com noite lá fora. Sem marca e sem texto legível.
- **Letra:** só no fim. Montserrat ExtraBold branca.
- **Música:** original, calma, que abre quando a água sai. Criar antes de animar e montar o tempo em cima dela.
- **Efeitos:** só 3: bolhas do aquário, a água saindo, o fundo do mar abafado. Gravação real ou ElevenLabs.

## Cenas (15 s)
| Tempo | Vê | Entende | Som | Vira a próxima |
|---|---|---|---|---|
| 0 a 2,5 s | a água-viva de perto, acesa | "que lindo" (já prende no 1º segundo) | bolhas, música baixa | a câmera recua |
| 2,5 a 5 s | é um aquário num quarto escuro | é pequeno, está preso | bolhas ficam longe | ela pulsa mais forte |
| 5 a 7,5 s | o vidro ondula como superfície de água e ela passa | "ela saiu!" | a água saindo, música abre | a água vem junto |
| 7,5 a 12 s | a água toma o quarto; peixes nadam entre os livros, a luz dança nas paredes, a planta balança, um livro flutua | a ideia tomou tudo | fundo do mar, música cheia | ela passa bem perto da câmera |
| 12 a 15 s | o brilho dela vira o fundo do cartão: frase, logo e "Orçamento na DM" | quem fez | música fecha | fim |

## Teste da mistura
- [x] Uma palavra: encanto
- [x] Começo, meio e fim parecem do mesmo vídeo (mesma luz, mesmo bicho)
- [x] Cada técnica tem motivo; 1 principal e 2 de apoio
- [x] Ideia, objeto, frase e ordem são nossos
- [x] Material feito em código; Montserrat é livre (OFL); objetos do quarto do Poly Haven, CC0
- [ ] Música: criar e conferir o termo antes de publicar
- [x] Sem cidade, preço, rosto ou nicho; texto entre y 220 e 1500

## Riscos
- **A passagem pelo vidro** é o momento mais difícil. Se ficar falso, o vídeo não funciona: por isso é o teste.
- O quarto precisa parecer real; se ficar vazio ou liso, volta a cara de amador.
- Mais área com luz e água: cada quadro deve demorar mais que no teste do aquário.

## Etapas
1. Três quadros parados: aquário no quarto, travessia do vidro, quarto cheio. Esperar ok.
2. Teste animado só da travessia (5 a 7,5 s, com folga). Esperar ok.
3. Música, vídeo inteiro, inspetor contra esta ficha e entrega.

## Origem dos objetos
Poly Haven, CC0: wooden_bookshelf_worn, book_encyclopedia_set_01, modern_arm_chair_01, potted_plant_01, potted_plant_04, standing_picture_frame_01 (baixar com `baixa_moveis.py`). O resto é código: `quarto.py`, que usa o aquário de `../teste-aquario/cena.py`.

## Defeitos dos quadros parados: o que foi feito (26/12/2026)
- Livros iguais: cores, larguras e alturas variadas, com livro inclinado e pilha deitada.
- Pedras sumindo: o teto do quarto tapava a luz de cima do aquário.
- Reflexo roxo solto: laterais do tanque e pele de água sem espelho.
- Quadro 1 escuro embaixo: mais luz no chão e no móvel. Quadro 3: topo mais escuro e aquário com moldura acesa.
- Gotas que pareciam bolhas (pedido dele): sem contorno aceso, esticadas no sentido do voo, brilho pontual e queda.
- Do aquário: teia de luz macia e corais que balançam (em `../teste-aquario/cena.py`; a v2 entregue é anterior a isso).

## Como a travessia funciona (`travessia.py`)
Ela nada por um caminho medido e os tentáculos passam pelo mesmo ponto do vidro. O vidro é uma pele de água: estica, rompe, recolhe e solta anéis e gotas. Render: `tudo.sh`; conferência: `confere.py`; provas: `prova.sh`.

**Medido no MP4 final:** 72 quadros, 3 s, 1080x1920, sem salto e sem piscada. Sem som e ainda sem inspetor.
**Defeitos restantes:** o rompimento é rápido (cerca de 0,4 s); as gotas são pequenas e escuras, sai pouca água; alguns pingos caem retos demais.

## Músicas (26/12/2026, ElevenLabs Music, pasta `musica/`)
15,5 s, abertura em 6,0 s (instante em que ela sai), -15 LUFS. Antes disso o som fica abafado, como dentro da água, e abre sem corte nem silêncio. Áudio não vai ao repositório.
1. **Cristal** (`cristal_3`): piano e celesta. 2. **Cordas** (`cordas_6`): violoncelo e orquestra. 3. **Sonho** (`sonho_2`): sintetizador suave e sinos; abre de novo aos 12 s, na hora do cartão.
Escolhidas por medição de volume e encaixe, sem escuta humana. Termo do ElevenLabs: conferir de novo antes de publicar.

## Vídeo inteiro (15,5 s, 24 fps)
`quarto.py 4` (cena), `roteiro.py` (caminho e tempo dela), `filme.py` (câmera, água subindo, peixes, luz), `nevoa.py`, `cartao/monta.py` (brilho que vira cartão), `som/` (3 efeitos e mixagem).
| Tempo | O que acontece | Música |
|---|---|---|
| 0 a 2,4 s | close nela, dentro da água | abafada |
| 2,4 a 4,2 s | câmera recua: é um aquário num quarto escuro | abafada |
| 4,2 a 5,9 s | câmera chega perto; ela encosta e o vidro estica | abafada |
| 6,0 s | o vidro rompe, ela sai | abre |
| 7,0 a 10,5 s | a água sobe, a câmera submerge, os peixes saem | cheia |
| 10,5 a 12,0 s | ela vem até a lente e o brilho toma a tela | cheia |
| 12,0 a 15,5 s | cartão: frase, logo, @ e "Orçamento na DM" | abre de novo e fecha |

### Correções depois do inspetor (26/12/2026)
- Câmera submergia num quadro só (9,1 s): agora a linha d'água sobe pela tela em 9 quadros (`cruza.py`).
- Água que sai: lâmina contínua no lugar das gotas soltas. Subida da água iluminada.
- Peixes só saem quando a água chega à altura do furo. Alga presa dentro do vidro. Miolo dela macio de perto.
- Cartão: fundo mais escuro (contraste da logo) e brilho cobrindo a tela antes da frase.

### Versão 3, entregue em 26/12/2026 (aguardando ok)
- Água que sai: lâmina fechada em malha própria (`lencol` em `filme.py`), sem bolinhas. Miolo desfia em 48 fios (`fios` em `travessia.py`); os arcos somem no mergulho. Luz azul-água cobre a tela antes do cartão.
- Inspetor: pode entregar, nenhum defeito grave. Ficaram: água com jeito de fita entre 7,6 e 8,4 s; fios embolados de frente entre 11,3 e 11,8 s; troca do miolo em 8,6 a 9,1 s; ponto branco perto do chão em 8,6 s; cartão completo por 2,3 s (a regra é 3 s).
- Em aberto: linha extra no cartão dizendo o que ele faz (sugestão da avaliação de cliente).
