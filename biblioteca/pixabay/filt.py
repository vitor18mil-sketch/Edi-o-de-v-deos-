import json,collections,re
d=json.load(open('found.json'))
REQ={
 "01_Carros_Esportivos":["lamborghini","ferrari","porsche","supercar","sports car","sportscar","luxury car","mercedes","bmw","rolls","bentley","mclaren","audi","car interior","steering wheel","headlight","sport car","race car","racing car","convertible","luxury vehicle","bugatti","maserati","aston martin","corvette","mustang","nissan gt","tesla","g-class","amg"],
 "02_Dubai":["dubai","burj","abu dhabi","emirates","uae"],
 "03_Toquio_Noite":["tokyo","shibuya","shinjuku","japan","neon"],
 "04_Las_Vegas":["vegas","casino"],
 "05_Miami":["miami","ocean drive","florida"],
 "06_Monaco":["monaco","monte carlo","riviera","nice","cannes"],
 "07_Mansoes_e_Piscinas":["mansion","villa","pool","resort","luxury house","luxury home"],
 "08_Iates":["yacht","speedboat","motorboat","boat","marina","sailboat"],
 "09_Jatos_Particulares":["private jet","airplane","aircraft","airport","plane","first class","jet"],
 "10_Relogios":["watch","rolex","wristwatch","clock"],
 "11_Dinheiro":["money","cash","dollar","banknote","bills","euro","currency"],
 "12_Ouro":["gold","jewel","diamond","ring","necklace"],
 "13_Champanhe":["champagne","wine","cheers","toast","cocktail","drink","glass"],
 "14_Hoteis_e_Restaurantes":["hotel","restaurant","dining","chef","lobby","dinner","food plating","gourmet"],
 "15_Cidade_Noite_e_Skyline":["skyline","skyscraper","night","city lights","penthouse","rooftop","new york","manhattan"],
 "16_Lifestyle":["luxury","businessman","suit","success","shopping","fashion","rich","wealth"],
}
BAD=["ai generated","green screen","chroma","animation","3d","render","cartoon","illustration","vfx","motion graphics","abstract","fractal","loop","wallpaper","screensaver","visualizer","fighter","military","jellyfish","ski","cable car","bicycle","padel","toy","cat","dog","baby","child","rupee","bitcoin","halloween","christmas","rain","fire"]
keep={}
for k,v in d.items():
    t=v["tags"].lower()
    if v["ai"] or v["type"]!="film": continue
    if any(re.search(r"\b"+re.escape(b)+r"\b",t) for b in BAD): continue
    if v["cat"]=="01_Carros_Esportivos":
        if any(re.search(r"\b"+b+r"\b",t) for b in ["drone","aerial","traffic","highway","bus","truck","tram","train","motorway","roundabout","field","agriculture","farm","village","cable car"]): continue
        if not (re.search(r"\bcars?\b",t) or any(r in t for r in REQ[v["cat"]])): continue
    elif not any(r in t for r in REQ[v["cat"]]): continue
    if v["dur"]<3: continue
    keep[k]=v
print(len(keep),collections.Counter(v["cat"] for v in keep.values()))
json.dump(keep,open("cand.json","w"),indent=1)
