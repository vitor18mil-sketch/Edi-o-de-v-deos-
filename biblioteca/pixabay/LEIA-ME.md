# Parte 7 — verticais do Pixabay

Ordem: `search.py found.json` (API, lê `PIXABAY_KEY` do ambiente) → `filt.py` (tira IA/animação/green screen, filtra por tags → `cand.json`) → revisão visual → IDs aprovados em `sel.py` → `dl.py` (baixa) → `conv.py <saída>` (1080x1920, 30fps, ≤20s, sem áudio, H.264) → `docs.py <saída>` (FONTES_E_LICENCAS.txt).
