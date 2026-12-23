# 2B oficina: animação 3D. 30 qps, 16 quadros por batida (112,5 BPM), 512 quadros
import sys,json,os,time
from freio import *
from bpy_extras.object_utils import world_to_camera_view as w2c
N=512;B=16;CORTES=(0,80,144,240,336,416,512)
cl=lambda x:max(0.,min(1.,x))
def io(x):x=cl(x);return x*x*x*(x*(6*x-15)+10)
def ent(x):return cl(x)**3
def sai(x):return 1-(1-cl(x))**4
def mola(t,f=2.1,d=5.):# 0->1 com passagem leve
    return 0. if t<=0 else 1-math.exp(-d*t)*cos(2*pi*f*t*.55)
def bate(t):# encaixe: acelera, bate e treme pouco
    return ent(t/.6) if t<.6 else 1+.035*math.exp(-9*(t-.6))*sin(22*(t-.6))
D=radians;AM=radians(36);EX=V((cos(AM),0,sin(AM)));P=EX*1.62
rnd=random.Random(5);RU=[(rnd.uniform(-1,1),rnd.uniform(-1,1),rnd.uniform(-1,1)) for _ in range(N+4)]
PARTES=('disco','pinca','cubo','past_f','past_t','velha_f','velha_t');PORCAS=['porca%d'%i for i in range(5)]
Y0=dict(past_f=-.37,past_t=.55,velha_f=-.19,velha_t=.37)
ALVO=dict(pinca=-3.55,velha_f=-1.95,past_f=-1.95,disco=-.62,velha_t=.72,past_t=.72,cubo=1.75)
def preso(k,e,cen=1.,rad=0.):# posição da peça: e = quanto saiu do eixo
    y=Y0.get(k,0)+(ALVO[k]-Y0.get(k,0))*e;o=V((0,y,0))
    if k not in('disco','cubo'):o-=P*cen;o+=EX*rad
    return o
def giroA(f):
    w=.40
    if f<34:a=w*f
    else:
        u=cl((f-34)/32);a=w*34+w*32*(u-u*u/2)          # desacelera linear até parar em f=66
        if f>66:a-=.030*math.exp(-(f-66)/3.)*sin((f-66)*1.1)
    return a
AF=giroA(66)
def pose(f):
    """raiz(rx,rz,loc) | peças {nome:(loc,rot)} | giro da roda | camera(p,alvo,lente) | visíveis | tint"""
    p={};vis=set();g=0.;tint=(1,1,1)
    if f<80:
        vis={'roda','disco','pinca','cubo','velha_f','velha_t',*PORCAS};g=giroA(f)-AF
        for k in PARTES:p[k]=(V((0,Y0.get(k,0),0)),(0,g if k=='disco' else 0,0))
        tr=.035*io((f-30)/14)*(1-io((f-63)/4))+.010*(1-io((f-60)/6));a=RU[f];lo=V((a[0]*tr,0,a[1]*tr*1.3))
        if f>=66:lo.x+=.10*math.exp(-(f-66)/3.5)*cos((f-66)*1.2)
        q=sai(f/26);d=lerp(9.2,17.2,q)-.9*io((f-26)/54);r=(D(-4+a[2]*tr*14),D(lerp(-46,-27,sai(f/40))+3*f/80),lo);c=((0,-d,1.0),(0,0,lerp(.2,.55,q)),62);tint=(1,.97,.95)
    elif f<144:
        k0=f-80;vis={'roda','disco','pinca','cubo','velha_f','velha_t',*PORCAS}
        for k in PARTES:p[k]=(V((0,Y0.get(k,0),0)),(0,0,0))
        for i in range(5):
            u=k0-3-i*4.5;a=i*2*pi/5+pi/2;b=V((.49*cos(a),-.585,.49*sin(a)));o=V((0,0,0));rr=(0,0,0)
            if u>0:
                t=cl(u/9);o=V((0,-1.15*t**1.6,0));rr=(0,-9*t,0)
                if u>9:s=(u-9)/12;o=V((cos(a)*4.2*s*(1+.4*i%2),-1.15-5*s,sin(a)*3.6*s+3.4*s-6.5*s*s));rr=(5*s*(1 if i%2 else -1),-9-7*s,3*s)
                if u>27:vis.discard('porca%d'%i)
            p['porca%d'%i]=(b+o,rr)
        u=k0-30
        if u>0:
            t=u/20;y=-2.4*sai(u/7)-7.5*ent(t)*1.0;p['roda']=(V((-13.5*io((u-4)/16)**1.25,y,.55*sin(pi*cl(t)))),(D(9)*sai(u/6),-3.4*io((u-3)/17),D(-62)*io((u-3)/15)))
            if u>20:vis.discard('roda')
        z=io((k0-28)/22);d=lerp(16.3,9.6,z)-.5*k0/64;r=(D(-4*(1-z)-9*z),D(-30+8*io(k0/30)+6*z),V((0,0,0)));c=((0,-d,1.0),(.25*z,0,lerp(.55,.47,z)),62)
    elif f<240:
        k0=f-144;vis={'disco','pinca','cubo','velha_f','velha_t'};h=io((k0-1)/15);e=mola((k0-5)/26.)
        for k in PARTES:
            at=dict(pinca=0,velha_f=1.5,disco=3,velha_t=4.5,cubo=6).get(k,0);q=mola((k0-6-at)/24.);cn=0;rd=1.5*sin(pi*cl((k0)/13.));p[k]=(preso(k,q,cn,rd if k=='pinca' else 0),(0,.5*q+.012*k0 if k=='disco' else 0,0))
            fl=.055*sin(k0*.13+at);p[k][0].y+=fl*q
        rz=-16+100*io(k0/62)*.62+.55*k0;s=k0-50                      # b13: isola a pastilha
        lo=V((0,0,0));d=lerp(9.1,12.3,sai((k0-2)/16))-.010*k0
        if s>0:
            for k,sg in(('pinca',-1),('disco',1),('velha_t',1),('cubo',1)):p[k]=(p[k][0]+V((0,sg*15*ent(s/15.),0)),p[k][1])
            if s>12:vis={'velha_f'}
            z=io(s/20.);p['velha_f']=(p['velha_f'][0]+V((0,1.95*z,0))-P*z,(0,0,0));d=lerp(d,3.5,z);h*=1-io((s-1)/18.);rz=rz-.55*max(0,s)+100*io(s/21.)+.25*s
        rx_,rz_=D(-13-52*h)-D(6)*sin(k0*.05),D(rz);lo=-((Matrix.Rotation(rz_,3,'Z')@Matrix.Rotation(rx_,3,'X'))@P)*.45*e*(1-io(s/20.));r=(rx_,rz_,lo);c=((0,-d,1.2),(0,0,lerp(.42,.30 if k0<50 else lerp(.30,.0,io((k0-50)/20.)),h)),62)
    elif f<336:
        k0=f-240;vis={'velha_f'}|({'past_f'} if k0>=20 else set());r=(0,0,V((0,0,0)));q=bate(k0/11.)
        for k,z0,ini,dz in(('velha_f',.0,0,1),('past_f',-.72,20,-1)):
            t=k0-ini;q=(1 if k0<7 else 1-.018*math.exp(-(k0-7)/2.5)*cos((k0-7)*1.6)) if k=='velha_f' else mola(t/20.);sobe=.62*io((k0-17)/13) if k=='velha_f' else 0
            z=z0+sobe+(1-q)*3.6*dz;ti=lerp(80,18 if k=='velha_f' else 1,io((t-2)/26));yw=lerp(26*dz,-7,sai(t/34))+5*sin((k0-30)*.045)*cl((k0-30)/20)
            p[k]=(V((0,0,z)),(ti,yw))
        c=((0,-lerp(3.35,3.95,io((k0-17)/14))+.0030*k0,.42),(0,0,-.02),62);tint=(1,.90,.86)
    elif f<416:
        k0=f-336;vis={'disco','pinca','cubo','past_f','past_t','roda'}
        h=1-io((k0-14)/24);T=dict(cubo=0,disco=0,past_t=16,past_f=16,pinca=24)
        for k in PARTES:
            if k.startswith('velha'):continue
            q=1-bate((k0-T[k]+6)/10.) if T[k] else 1-bate((k0+5)/10.);cn=0;p[k]=(preso(k,q,cn,0),(0,.8*q if k=='disco' else 0,0))
            if k=='pinca':p[k]=(preso(k,q,cn,1.3*sin(pi*cl(q))),(0,0,0))
        u=(k0-30)/10.;q=1-bate(u) if u>0 else 1.;p['roda']=(V((0,-12.5*q,0)),(D(-14)*q,2.6*q,D(20)*q));
        if u<=0:vis.discard('roda')
        for i in range(5):
            t=(k0-46-(0,3,1,4,2)[i]*3.2)/6.;a=i*2*pi/5+pi/2;b=V((.49*cos(a),-.585,.49*sin(a)))
            if t>0:vis.add('porca%d'%i);w=1-sai(t);p['porca%d'%i]=(b+V((0,-2.6*w,0)),(0,9*w,0))
        z=io((k0-24)/18);d=lerp(12.4,16.2,z)-.6*cl((k0-40)/40);j=0
        for b0,am in((4,.05),(20,.05),(28,.06),(40-4,.11)):
            if k0>=b0:j+=am*math.exp(-(k0-b0)/2.6)*cos((k0-b0)*2.1)
        r=(D(-65*h-4*(1-h)),D(lerp(150,-24,io(k0/38))+6*cl((k0-38)/42)),V((0,0,j)));c=((0,-d,1.1),(0,0,lerp(-.1,.5,z)),62)
    else:
        k0=f-416;vis={'roda','disco','pinca','cubo','past_f','past_t',*PORCAS};q=mola(k0/22.);g=-5.*(1-sai(k0/34.))+.0035*(k0-62)
        for k in PARTES:p[k]=(V((0,Y0.get(k,0),0)),(0,g if k=='disco' else 0,0))
        r=(D(-5),D(-30+.10*k0),V((9*(1-q),0,0)));c=((0,-19.4+.012*k0,1.2),(0,0,2.05),62);tint=(1,.93,.90)
    return r,p,g,c,vis,tint
def pad_mat(z,ti,yw):# chapa embaixo, massa para cima, borda curva para a câmera
    e=EX;y=V((0,1,0));t=e.cross(y);A=Matrix((e,y,t)).transposed();Bm=Matrix((V((0,-1,0)),V((0,0,1)),V((0,-1,0)).cross(V((0,0,1))))).transposed();R3=Bm@A.inverted()
    Q=Matrix.Rotation(D(yw),3,'Z')@Matrix.Rotation(D(ti),3,'X')@R3;return Q,z
if __name__=='__main__':
    W_,H_,am=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);out=sys.argv[1];os.makedirs(out,exist_ok=True)
    fs=[int(x) for x in sys.argv[5:]] if '-' not in sys.argv[5] else list(range(*[int(x) for x in sys.argv[5].split('-')]))
    fs=[f for f in fs if not os.path.exists(f'{out}/{f:04d}.png')]
    M,G=tudo();cam=estudio();s=bpy.context.scene;s.render.resolution_x,s.render.resolution_y=W_,H_;s.cycles.samples=am;s.render.use_motion_blur=True;s.render.motion_blur_shutter=.5;s.render.motion_blur_position='START';s.render.image_settings.color_mode='RGBA';s.render.image_settings.compression=30
    bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
    raiz=vazio('raiz');gi=vazio('giro');gi.parent=raiz
    for k,g in G.items():g.parent=gi if (k=='roda' or k in PORCAS) else raiz
    for g in list(G.values())+[raiz,gi,cam]:g.rotation_mode='QUATERNION'
    ant={}
    def chave(o,f,loc,quat):
        a=ant.get(o.name);
        if a and a.dot(quat)<0:quat=-quat
        ant[o.name]=quat.copy();o.location=loc;o.rotation_quaternion=quat;o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
    from mathutils import Euler
    def cam4(c):cp,al,_=c;return Matrix.Translation(V(cp))@(V(al)-V(cp)).to_track_quat('-Z','Y').to_matrix().to_4x4()
    def ponte(f,qa):
        r,pp,g,c,_,_=pose(239);W=Matrix.Translation(r[2])@(Matrix.Rotation(r[1],3,'Z')@Matrix.Rotation(r[0],3,'X')).to_4x4()@Matrix.Translation(pp['velha_f'][0]);W=cam4(pose(240)[3])@cam4(c).inverted()@W
        q0=W.to_quaternion();c0=W@(P+V((0,.07,0)));_,p7,_,_,_,_=pose(247);l7,r7=p7['velha_f'];q7=pad_mat(l7.z,*r7)[0].to_quaternion();u=(f-239)/8.;w=u*u*(3-2*u)*.35+.65*u**3
        if q0.dot(q7)<0:q7=-q7
        return c0.lerp(V((0,0,l7.z)),w)+V((0,-.55*sin(pi*w),.35*sin(pi*w))),q0.slerp(q7,w)
    alv=sorted({x for f in fs for x in(f-1,f,f+1) if 0<=x<N});EST={};pt={}
    for f in alv:
        r,p,g,c,vis,ti=pose(f);EST[f]=(vis,ti);chave(raiz,f,r[2],(Matrix.Rotation(r[1],3,'Z')@Matrix.Rotation(r[0],3,'X')).to_quaternion());chave(gi,f,V((0,0,0)),Euler((0,g,0)).to_quaternion())
        for k,gr in G.items():
            if k in p:
                lo,ro=p[k]
                if len(ro)==2:
                    Q,z=pad_mat(lo.z,*ro);ce=lo.copy();qa=Q.to_quaternion()
                    if k=='velha_f' and f<247:# a mesma pastilha do fim da cena anterior gira e bate no lugar
                        ce,qa=ponte(f,qa)
                    chave(gr,f,ce-qa.to_matrix()@(P+V((0,.07,0))),qa)
                else:chave(gr,f,lo,Euler(ro).to_quaternion())
            else:
                i=int(k[-1]) if k in PORCAS else 0;a=i*2*pi/5+pi/2;chave(gr,f,V((.49*cos(a),-.585,.49*sin(a))) if k in PORCAS else V((0,Y0.get(k,0),0)),Euler((0,0,0)).to_quaternion())
        cp,al,le=c;chave(cam,f,V(cp),(V(al)-V(cp)).to_track_quat('-Z','Y'));cam.data.lens=62
    print('chaves ok',flush=True);t0=time.time()
    for n,f in enumerate(fs):
        s.frame_set(f);vis,ti=EST[f];s.render.motion_blur_shutter=.5 if (f+1) not in CORTES else .002
        for k,g in G.items():
            for o in g.children:o.hide_render=k not in vis
        s.world.node_tree.nodes['TINT'].inputs[7].default_value=(*ti,1);bpy.context.view_layer.update();J={}
        for k,g in G.items():
            if k not in vis:continue
            for nm,q in (('c',V((0,0,0)) if k in('roda','disco','cubo') or k in PORCAS else P),)+((('cima',P+V((0,.235 if k=='past_f' else .055,0))+EX*.25),('baixo',P+EX*.25)) if k in('past_f','velha_f') else ()):
                v=w2c(s,cam,g.matrix_world@q);J[k+'_'+nm]=(round(v.x*1080,1),round((1-v.y)*1920,1))
        json.dump(J,open(f'{out}/{f:04d}.json','w'));s.render.filepath=f'{out}/x{f:04d}.png';bpy.ops.render.render(write_still=True);os.rename(f'{out}/x{f:04d}.png',f'{out}/{f:04d}.png');print('Q',f,round((time.time()-t0)/(n+1),1),flush=True)
