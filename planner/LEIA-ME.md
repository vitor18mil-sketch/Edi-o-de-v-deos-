# Planner META • PLANO • EXECUÇÃO

- `build.py dark|light saida.html` gera o HTML (precisa de `fonts/` com Cinzel e Montserrat do Google Fonts e de `img/` com frames da biblioteca).
- `pdf.js entrada.html saida.pdf` converte com Playwright/Chromium (A4, links internos clicáveis).
- `extras.py` gera os 5 wallpapers bônus e os mockups de divulgação.
- `fields.js entrada.html base.pdf campos.json` gera o PDF e as posições dos campos; `forms.py base.pdf campos.json saida.pdf dark|light` adiciona os campos preenchíveis (PyMuPDF).
