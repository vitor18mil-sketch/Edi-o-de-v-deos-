import colorsys
T=[('Noite e brasa','#06252F','#F2D9BC','#FF7A2E'),('Limão-choque','#FFF21A','#171717','#8A3FFF'),('Garagem','#07150F','#8FC3A8','#E3222B'),('Café e luz','#3A281B','#C8792C','#F4D9A0'),('Papel e tinta','#F1E6D0','#17130F','#E8442A'),('Entardecer','#E9CDB0','#2B2A66','#D92B45'),('Fresco','#CFE8DC','#0E4D45','#E8482A'),('Marca VA','#0B0A10','#7A36FF','#FFD60A')]
def lin(h):return [(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(1,3,5))]
def Y(h):r,g,b=lin(h);return .2126*r+.7152*g+.0722*b
def C(a,b):x,y=sorted((Y(a),Y(b)));return (y+.05)/(x+.05)
if __name__=='__main__':
    for n,a,b,c in T:print(f'{n:15} dom/apoio {C(a,b):5.1f} dom/acento {C(a,c):5.1f} apoio/acento {C(b,c):5.1f}')
