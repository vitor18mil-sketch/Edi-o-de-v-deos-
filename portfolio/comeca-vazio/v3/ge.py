import sys;sys.path.insert(0,'/home/user/Edi-o-de-v-deos-/ferramentas-som')
import gerar_efeitos as G,concurrent.futures as cf
G.S.clear();G.S.update(arrasta=(1.0,'A glossy photo print sliding quickly and smoothly across a felt desk, soft whispery swipe'),puxa=(.5,'Very short soft card swipe, quick smooth paper flick, light and airy'),encaixa=(.5,'Small magnetic snap, a tiny magnet clicking into place on a metal plate, crisp and satisfying'),mergulho=(1.4,'Soft deep airy whoosh moving forward through space, smooth and cinematic, rising then stopping'))
with cf.ThreadPoolExecutor(2) as x:list(x.map(G.g,[(n,i) for n in G.S for i in range(4)]))
