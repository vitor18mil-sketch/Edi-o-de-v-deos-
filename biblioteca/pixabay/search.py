import json, os, sys, urllib.request, urllib.parse, time
KEY=os.environ["PIXABAY_KEY"]
Q={
 "01_Carros_Esportivos":["lamborghini","ferrari","porsche","sports car","supercar","luxury car","car night","mercedes","bmw","sports car vertical","car interior","steering wheel","rolls royce","bentley","mclaren","audi r8","car driving night","car headlights"],
 "02_Dubai":["dubai","burj khalifa","dubai night","dubai marina","abu dhabi"],
 "03_Toquio_Noite":["tokyo","tokyo night","shibuya","shinjuku","japan night city","neon city"],
 "04_Las_Vegas":["las vegas","vegas strip","casino"],
 "05_Miami":["miami","miami beach","palm trees sunset","ocean drive"],
 "06_Monaco":["monaco","monte carlo","french riviera","nice france"],
 "07_Mansoes_e_Piscinas":["mansion","luxury villa","luxury house","swimming pool","infinity pool","villa pool","luxury hotel pool","resort pool"],
 "08_Iates":["yacht","luxury yacht","boat sea","speedboat","marina boats","sailing yacht"],
 "09_Jatos_Particulares":["private jet","jet","airplane","airplane window","airport plane","first class"],
 "10_Relogios":["watch","luxury watch","rolex","wristwatch","clock hands"],
 "11_Dinheiro":["money","cash","dollar","counting money","banknotes","money counting","euro money","wealth","rich"],
 "12_Ouro":["gold","gold bars","gold coins","golden","jewelry","diamond"],
 "13_Champanhe":["champagne","champagne toast","wine glass","cheers","party drinks","cocktail","bar drinks"],
 "14_Hoteis_e_Restaurantes":["luxury hotel","hotel lobby","luxury restaurant","fine dining","restaurant","chef plating","hotel room"],
 "15_Cidade_Noite_e_Skyline":["skyline night","city night","night city lights","skyscraper","new york night","penthouse","rooftop"],
 "16_Lifestyle":["luxury","businessman","success","suit man","luxury lifestyle","shopping bags","fashion model"],
}
seen={}
for cat,qs in Q.items():
    for q in qs:
        for page in (1,2,3):
            url="https://pixabay.com/api/videos/?"+urllib.parse.urlencode({"key":KEY,"q":q,"per_page":200,"page":page,"safesearch":"true"})
            try: d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"curl/8.5.0"}),timeout=60))
            except Exception as e: print("ERR",q,page,str(e)[:80]); break
            hits=d["hits"]
            for h in hits:
                v=h["videos"]; L=v.get("large") or v.get("medium")
                # orientation from any available rendition
                r=max((x for x in v.values() if x.get("width")), key=lambda x:x["width"]*x["height"])
                if r["height"]>r["width"] and h["id"] not in seen:
                    seen[h["id"]]={"id":h["id"],"cat":cat,"q":q,"tags":h["tags"],"page":h["pageURL"],"dur":h["duration"],"type":h["type"],"ai":h.get("isAiGenerated"),
                        "w":r["width"],"h":r["height"],"vids":{k:x for k,x in v.items() if x.get("url")}}
            if len(hits)<200 or page*200>=d["totalHits"]: break
            time.sleep(0.4)
        print(cat,q,"total vert",len(seen),flush=True)
json.dump(seen,open(sys.argv[1],"w"),indent=1)
