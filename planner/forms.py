"""Adiciona campos de formulário (texto e caixas de marcar) ao PDF, nas posições extraídas."""
import json, sys
import pymupdf
src, js, out, theme = sys.argv[1:5]
dark = theme == "dark"
TXT = (0.95, 0.95, 0.95) if dark else (0.08, 0.08, 0.08)
GOLD = (0.81, 0.68, 0.42) if dark else (0.56, 0.43, 0.17)
doc = pymupdf.open(src); F = json.load(open(js)); n = 0
for f in F:
    pg = doc[f["p"]]; x0, y0, x1, y1 = f["r"]; r = pymupdf.Rect(x0 + .8, y0 + .8, x1 - .8, y1 - .8)
    w = pymupdf.Widget(); n += 1
    w.field_name = f"c{n:05d}"; w.border_width = 0; w.fill_color = None; w.border_color = None
    if f["t"] == "chk":
        w.field_type = pymupdf.PDF_WIDGET_TYPE_CHECKBOX; w.text_color = GOLD; w.field_value = False
        s = min(r.width, r.height); cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2; r = pymupdf.Rect(cx - s/2, cy - s/2, cx + s/2, cy + s/2)
    else:
        w.field_type = pymupdf.PDF_WIDGET_TYPE_TEXT; w.text_color = TXT; w.text_font = "Helv"; w.text_fontsize = f["fs"] or 10
        if f["t"] == "ml": w.field_flags = pymupdf.PDF_TX_FIELD_IS_MULTILINE
    w.rect = r; pg.add_widget(w)
    if f["t"] == "chk":  # marca dourada visível no fundo escuro (o padrão é preto)
        col = " ".join(f"{c:.2f}" for c in GOLD)
        t, v = doc.xref_get_key(w.xref, "AP/N/Yes")
        if t == "xref":
            sx = int(v.split()[0]); st = doc.xref_stream(sx).decode()
            doc.update_stream(sx, st.replace("0 g", f"{col} rg").encode())
        doc.xref_set_key(w.xref, "MK", "<< /CA (3) >>")
        t, v = doc.xref_get_key(w.xref, "Parent")
        px = int(v.split()[0]) if t == "xref" else w.xref
        doc.xref_set_key(px, "DA", f"({col} rg /ZaDb 0 Tf)")
doc.save(out, garbage=3, deflate=True)
print(out, n, "campos")
