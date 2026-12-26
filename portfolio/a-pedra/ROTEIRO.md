# A pedra (vídeo da marca, sem nicho)

Ideia original: uma pedra comum recebe tratamento de cinema. Se uma pedra fica bonita, qualquer coisa fica.

## Teste (8 s, 24 fps, 90 batidas por minuto; 1 batida = 16 quadros)
| Quadros | Cena | Na música |
|---|---|---|
| 0 a 63 | Parece um planeta: a luz nasce atrás da pedra | cada tambor (0, 16, 32, 48) acende mais |
| 64 a 95 | Silhueta contra a luz, chão molhado | o grave entra em 64 |
| 96 a 127 | Luz cheia: é só uma pedra. "Isso é uma" acende em 112 | respiro |
| 128 a 191 | "pedra." acende | golpe principal em 128 |

Continuação prevista (só depois do ok do teste): "Imagina com o que é seu." e cartão final.

## Materiais
- Pedra `moon_rock_02` e asfalto `asphalt_02`: Poly Haven, licença CC0 (escaneados de verdade).
- Música e 2 efeitos: ElevenLabs. Música escolhida entre 3 ("cordas") e cena montada em cima dos golpes medidos.
- Fontes: Montserrat e Playfair Display (OFL).
- Ordem: `tex.py`, `mus.py`, `sfx.py`, `cena.py`, `cena_letra.py` (letras em resolução cheia), `som.py 2 2 0.02`, `monta.py`.

## Lições
- glTF separa os vértices em cada ilha de textura: soldar antes de aplicar relevo, senão abrem fendas.
- Palavra apagada em 3D ainda aparece contra a névoa: esconder até o quadro em que acende.
- Medir a música antes de renderizar: o golpe grande caiu no 3º compasso, não onde o roteiro previa.

## Plano do vídeo inteiro (proposta, só depois do ok do teste)
O estudo das referências aponta o ponto fraco: pedra parada só ocupa espaço. Então, depois de "Isso é uma pedra.", ela **muda**: gira e, de perfil, vira outra coisa comum, uma por golpe (sem nicho: um par de tênis, um violão, um livro, um brinquedo, uma xícara), sempre no mesmo lugar, com a mesma luz e o mesmo chão, até voltar a ser pedra em "Imagina com o que é seu." Cartão final.

## Revisão do teste (inspetor, 26/12/2026): 7,5 antes dos últimos ajustes de cor
Corrigido na cor: abertura clareada; piscada da frase no golpe. **Para o vídeo inteiro:**
- luz da abertura nasce mais cedo na cena (na cor só dá para ajudar até certo ponto);
- "pedra." desce até a pedra cobrir um pedaço dela, para a letra parecer atrás de verdade;
- a pedra mantém o tamanho no corte de 96, e a mudança de laranja para azul fica mais suave;
- depois da frase nada fica parado: entra a transformação.
