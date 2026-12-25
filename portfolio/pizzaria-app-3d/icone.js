// Phosphor Icons (MIT), uma família e um peso só
const D={};
export async function carrega(L){for(const[n,p]of L){const s=await(await fetch(`ic/package/assets/${p}/${n}${p=='regular'?'':'-'+p}.svg`)).text();D[n+p]=[...s.matchAll(/ d="([^"]+)"/g)].map(m=>new Path2D(m[1]))}}
export function ico(c,n,x,y,z,cor,p='light'){c.save();c.translate(x-z/2,y-z/2);c.scale(z/256,z/256);c.fillStyle=cor;for(const d of D[n+p])c.fill(d,'evenodd');c.restore()}
