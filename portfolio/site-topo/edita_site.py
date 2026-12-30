p='/tmp/claude-0/s/699197924864/scratchpad/sitenovo/site/index.html'
s=open(p).read()
def t(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]);s=s.replace(a,b)
t('aria-label="Vídeo animado de uma oficina, projeto demonstrativo com marca fictícia"','aria-label="Um feed rola e freia em cada trabalho: fone, pizza, pôr do sol, carro, pato, cabelo, freio e uma explosão de cores"')
t('<section id="prova" data-m="prova">','''<section id="autorais" data-m="prova">
 <div class="in">
  <h2>Quando a ideia é <em>minha.</em></h2>
  <p class="lead">Vídeos que eu criei do zero para mostrar até onde dá para ir. Toque em um para assistir com som.</p>
  <div class="grade" id="g-autorais"></div>
  <p class="nota">São criações minhas, não trabalhos de clientes. O fone é um produto fictício. Parte das imagens e dos objetos vem de bancos livres (Pexels e Poly Haven).</p>
 </div>
</section>

<section id="prova" data-m="prova">''')
t('<div id="grade"></div>','<div class="grade" id="g-negocios"></div>')
s=s.replace('#grade','.grade')
t('.grade{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:36px 24px;max-width:1000px}','.grade{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:36px 24px}')
i=s.index("const EXEMPLOS=[");j=s.index("const ESTILOS=")
s=s[:i]+"""/* id, nome, duracao, frase, ramo (vazio = trabalho autoral) */
const EXEMPLOS=[
 ['fone','O fone que não existe','30 s','Um comercial inteiro para um produto que eu inventei.',''],
 ['mar','Mar ou espaço?','30 s','Um mergulho sem nenhum corte, em que o fim emenda no começo.',''],
 ['pedacos','São só pedaços','26 s','Cada imagem se monta em partes, no ritmo da música.',''],
 ['pedra','A pedra','19 s','Uma pedra comum vira seis coisas que ninguém espera.',''],
 ['pizza','Pizzaria e delivery','27 s','Abre o apetite com pizza filmada de verdade. Fiz para falar com donos de pizzaria.','pizzaria'],
 ['morena','Salão de beleza','22 s','Mostra a mudança no cabelo e convida a cliente a contar o histórico do fio.','salão de beleza'],
 ['espelho','Estética automotiva','37 s','Mostra o processo por trás do brilho, que é o que justifica um preço premium.','estética automotiva'],
 ['freio','Oficina mecânica','17 s','Mostra a peça gasta ao lado da nova e convida a mandar o barulho na DM.','oficina mecânica']];
"""+s[j:]
i=s.index("$('.grade').innerHTML=");j=s.index("const toc=")
s=s[:i]+"""const selo=e=>e[4]?'projeto demonstrativo':'trabalho autoral';
const cartao=(e,i)=>`<figure><button type="button" id="ex-${e[0]}" data-i="${i}" aria-label="Assistir: ${e[1]}, ${e[2]}"><img src="midia/ex-${e[0]}.webp" width="540" height="960" loading="lazy" decoding="async" alt="Capa do vídeo ${e[1]}"><i>${TOCA}</i></button><figcaption><b>${e[1]}</b><span>${e[3]}</span><span class="selo">${e[2]}, ${selo(e)}</span></figcaption></figure>`;
const monta=(onde,ok)=>$(onde).innerHTML=EXEMPLOS.map((e,i)=>ok(e)?cartao(e,i):'').join('');
monta('#g-autorais',e=>!e[4]);monta('#g-negocios',e=>e[4]);
"""+s[j:]
t("$('.grade').onclick=e=>{","$$('.grade').forEach(g=>g.onclick=e=>{")
t("toc.showModal();tv.play().catch(()=>{})};","$('#t-selo').textContent=ex[4]?'Projeto demonstrativo, marca fictícia':ex[0]==='fone'?'Trabalho autoral, produto fictício':'Trabalho autoral';toc.showModal();tv.play().catch(()=>{})});")
t('<p class="selo">Projeto demonstrativo, marca fictícia</p>','<p class="selo" id="t-selo"></p>')
t("if(!$('#ramo').value.trim())","if(ex[4]&&!$('#ramo').value.trim())")
t('#fim{background:var(--roxo);border:0;padding-block:96px}','''#fim{position:relative;overflow:hidden;background:#04060c;border:0;padding-block:clamp(96px,13vw,170px)}
#fim video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:70% 50%}
#fim::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,#04060ce6,#04060c99 42%,#04060c00 72%)}
#fim .in{position:relative;z-index:2}#fim h2{max-width:11ch;text-shadow:0 2px 26px #04060cb3}''')
t('#fim{padding-block:72px}','#fim{padding-block:64px 330px}#fim video{object-position:67% 50%;top:auto;bottom:0;height:78%}#fim::after{background:linear-gradient(180deg,#04060c 22%,#04060c73 46%,#04060c00 66%)}')
t('<section id="fim">\n','<section id="fim">\n <video id="v-fim" src="midia/galaxia.mp4" poster="midia/galaxia.webp" muted loop playsinline preload="none" aria-label="Uma galáxia girando devagar"></video>\n')
t("$$('.cel').forEach(c=>","$$('.cel,#fim').forEach(c=>")
open(p,'w').write(s)
