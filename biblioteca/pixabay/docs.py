import json,os,sys
OUT=sys.argv[1]
jobs=json.load(open('jobs.json'))
cnt={};L=["FONTES E LICENÇAS — Luxo Parte 7 (Verticais Pixabay)","",
"Todos os vídeos vêm do Pixabay (pixabay.com), sob a Licença de Conteúdo do Pixabay:",
"uso gratuito, inclusive comercial, sem crédito obrigatório. Não é permitido revender",
"o arquivo sem modificação nem sugerir endosso de pessoas, marcas ou lugares que aparecem.",
"Licença: https://pixabay.com/service/license-summary/","",
"Formato: arquivo -> página original do vídeo",""]
last=None
for c,i,u,page,tags,dur in jobs:
    cnt[c]=cnt.get(c,0)+1
    if c!=last: L+=["",f"[{c}]"]; last=c
    L.append(f"{c}/{c.split('_',1)[1]}_{cnt[c]:02d}_pxb{i}.mp4 -> {page}")
open(os.path.join(OUT,"FONTES_E_LICENCAS.txt"),"w").write("\n".join(L)+"\n")
