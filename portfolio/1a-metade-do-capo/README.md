# 1A: estética automotiva, real editado ("Metade do capô")

21 s, 1080x1920, 30 fps, 128,57 BPM (14 quadros por batida). Entregue em 23/12/2026, aguardando o ok do Vitor.

- Linguagem gráfica: fita crepe roxa (etiquetas, transições, chamada final).
- Filmagens: Pexels (links na `ficha.txt`). Não estão no repositório.
- O lado fosco do capô é simulado na edição. O vídeo avisa isso na tela.
- Emblema da montadora apagado no carro final (`monta.py`, função `cheio`).

Ordem: `tempo.py` (linha do tempo) → `prep.py` (ampliação) → `extrai.py` e `mpoli.py` (recortes) → `monta.py f p J N` (quadros; no máximo 3 processos por causa da memória) → `som/trilha.py` → `final_video.sh` → `capa.py`.
`som/trilha.py` reaproveita funções da trilha do 1B. O pico do AAC passa do WAV: limitar o WAV em -4,3 dB.
