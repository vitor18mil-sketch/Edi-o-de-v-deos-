# cenas novas (quadro 180 em diante), letras, cor e luz do video inteiro
QT=M.Quaternion;RX=lambda g:M.Matrix.Rotation(math.radians(g),3,'X');RY=lambda g:M.Matrix.Rotation(math.radians(g),3,'Y');RZ=lambda g:M.Matrix.Rotation(math.radians(g),3,'Z')
BASE={id(o):(o.location.copy(),o.rotation_euler.copy(),o.scale.copy()) for _,pe in LD for o in pe.values()};BASE.update({id(o):(o.location.copy(),o.rotation_euler.copy(),o.scale.copy()) for o in AR.values()})
def seg(f,K,cur=lambda t:t*t*(3-2*t)):
    """K: (inicio, fim, valor) em ordem; anda ate o valor entre inicio e fim"""
    v=K[0][2];v=V(v) if isinstance(v,tuple) else v
    for a,b,w,*c in K[1:]:
        w=V(w) if isinstance(w,tuple) else w
        if f>=a:v=v+(w-v)*(c[0] if c else cur)(L(f,a,b))
    return v
MO=('placa','anel','cone','borda','domo')
SAI={'botao':(0,1.22),'disco':(1,.93),'aro':(2,.68),'garfo':(3,.36),'pino-1':(3,.36),'pino1':(3,.36),'pinop-1':(3,.36),'pinop1':(3,.36),'almofada':(4,-.80),'costura':(4,-.80),'costas':(4,-.14),**{k:(5,-.46) for k in MO},'ima':(5,-.24)}
VOLTA={**{k:444 for k in MO+('ima','almofada','costura','costas')},'garfo':456,'pino-1':456,'pino1':456,'pinop-1':456,'pinop1':456,'aro':456,'disco':468,'botao':468}
def abre(f,i,volta):
    a=324+12*i;return back(L(f,a,a+10),1.3)*(1-ei(L(f,volta-9,volta))) if f>=a else 0.
def bate(f,ls,q=3.4):
    b=[f-x for x in ls if f>=x];return math.exp(-min(b)/q) if b else 0.
ESQ=[180,186,192,198,204,210,216,222]+[276,300,312,318];DIR=[228,234,237,243,246,252,258,261,267,270]+[288,306,312,318];JUN=list(range(468,646,12));PE=[324+12*i for i in range(8)]+[432,444,456]
ant=[None]
def cenaB(f):
    # camera: posicao e alvo
    tr=V((0,0,0))
    for q,a_ in[(180,.03),(228,.03),(276,.03)]+[(q,.02) for q in PE]+[(468,.07)]+[(q,.022) for q in range(480,564,12)]+[(564,.03)]:
        if f>=q:d=a_*math.exp(-(f-q)/3.);tr+=V((d*math.sin(f*2.6+q),0,d*math.cos(f*3.1+q)))
    p=seg(f,[(0,0,(0,-7.05,0)),(180,191,(-.80,-3.95,-1.22),eo),(191,228,(-.70,-3.70,-1.20)),(228,239,(.80,-3.95,-1.22)),(239,276,(.70,-3.70,-1.20)),(276,286,(0,-6.7,-.02),eo),(286,324,(0,-6.3,-.02)),(324,336,(0,-7.9,0)),(336,430,(0,-7.45,0)),(456,468,(0,-6.4,-.05)),(468,480,(0,-7.45,0),eo),(480,560,(0,-7.1,0)),(564,584,(0,-7.6,0)),(584,660,(0,-7.45,0))])
    al=seg(f,[(0,0,(0,2,0)),(180,191,(-.80,2,-1.22),eo),(228,239,(.80,2,-1.22)),(276,286,(0,2,-.02),eo),(324,336,(0,2,0)),(456,468,(0,2,-.05)),(468,480,(0,2,0),eo)])
    C.location=p+tr*.5;C.rotation_euler=(al+tr-C.location).to_track_quat('-Z','Y').to_euler()
    # fone
    loc=seg(f,[(0,0,(0,-.55,-.30)),(276,286,(0,-.55,-.10)),(324,338,(-.12,-.55,-.52)),(444,466,(0,-.55,-.42)),(564,582,(0,-.55,-.28))])
    bt=bate(f,JUN);loc=loc-V((0,0,.03*bt))
    passo=sum(ease(L(f,q,q+9)) for q in range(480,564,12))
    yaw=seg(f,[(0,0,-18.),(180,190,0.,eo),(324,338,28.),(338,430,54.,lambda t:t),(440,466,-38.)])+passo*45+seg(f,[(0,0,0.),(564,580,5.,eo),(580,660,22.,lambda t:t)])
    roll=seg(f,[(0,0,0.),(324,338,90.),(442,466,0.)]);tilt=seg(f,[(0,0,0.),(324,338,20.),(442,466,0.)]);ti=seg(f,[(0,0,4.),(324,336,0.),(456,466,4.)])
    F.location=loc;Q=(RX(tilt)@RZ(yaw)@RX(ti)@RY(roll));eu=Q.to_euler('XYZ',ant[0]) if ant[0] else Q.to_euler('XYZ');ant[0]=eu;F.rotation_euler=eu
    F.scale=(seg(f,[(0,0,1.04),(324,338,.86),(444,467,1.04,ei),(564,582,.80)])*(1+.045*bt),)*3
    for (g,pe),sg in zip(LD,(1,-1)):
        gi=seg(f,[(0,0,0.),(178,189,1.,lambda t:back(t,1.4)),(322,334,0.)]) if sg<0 else seg(f,[(0,0,0.),(226,237,1.,lambda t:back(t,1.4)),(322,334,0.)])
        pu=bate(f,ESQ if sg<0 else DIR)+bate(f,JUN if sg>0 else [x+6 for x in JUN])*.8
        g.rotation_euler=(0,math.radians(sg*7*(1-gi)),math.radians(sg*(82*gi-6*(1-gi))));g.location=(sg*(.735+.10*gi+seg(f,[(0,0,0.),(324,336,.60),(458,468,0.,ei)])),0,-.52);e=1+.035*pu;g.scale=(sg*e,e,e)
        for k,o in pe.items():
            l0,r0,s0=BASE[id(o)];x=0.
            if k in SAI:i,d=SAI[k];x=d*abre(f,i,VOLTA[k])
            if k in('cone','borda','domo'):x-=(.030 if k!='borda' else .012)*pu*math.cos((f%12)*1.3)
            o.location=l0+V((x,0,0))
            if k in('disco','botao') and f>=324:o.rotation_euler=(r0.x+4.2*abre(f,SAI[k][0],VOLTA[k]),r0.y,r0.z)
    for k,o in AR.items():
        l0,r0,s0=BASE[id(o)];d=V((0,0,0))
        if k in('pad','fio'):d=V((0,0,-.46 if k=='pad' else .24))*abre(f,6,432)
        elif k!='arco':d=V(((1 if k.endswith('1') and not k.endswith('-1') else -1)*(.26 if k[0]=='l' else .13),0,-.16 if k[:4]=='hast' else (-.30 if k[:4]=='liga' else .0)))*abre(f,7,432)
        o.location=l0+d
    # objetos: somem na aproximacao e voltam em orbita no remix
    for i,(n,o) in enumerate(O.items()):
        k=back(L(f,466,478),1.3);an=math.radians(90+72*i+ (f-468)*.55);sai=ei(L(f,562,574))
        r=1.38+(1-k)*3+sai*4;pl=V((r*math.cos(an),.75,-.72+(1.30+(1-k)*3+sai*4)*math.sin(an)));d=bate(f,[468+12*((i*2)%5)+60*j for j in range(2)]+[474+12*((i*2+2)%5)+60*j for j in range(2)])
        o.location=pl+V((0,-.3*d,0));r1=FI[n][1];o.rotation_euler=[math.radians(x) for x in(r1[0]+6,r1[1]+16*d+8*math.sin(f*.07+i),r1[2]+14*math.sin(f*.05+i))];o.scale=(.74*(1+.2*d) *0+.0001,)*3
    for i in range(1):pass
    for W in(W1,W2,W5):
        for e,_,q in W:q.hide_render=True;q.keyframe_insert('hide_render',frame=f)
    for o in[C,F]+[x for x,_ in LD]+[o for _,pe in LD for o in pe.values()]+list(AR.values())+list(O.values()):
        for q in('location','rotation_euler','scale'):o.keyframe_insert(q,frame=f)
VJ=[  # quadro, cor lisa ou tipo, centro da onda
(-99,'cinza',(0,5,-.2)),(84,VERM,(0,5,-.2)),(180,VINHO,(-1.5,5,-1.3)),(228,CORAL,(1.5,5,-1.3)),(276,'div',(0,5,-.35)),(324,VIOL,(0,5,0)),(432,VERM,(0,5,-.4)),(444,VINHO,(0,5,-.4)),(456,CORAL,(0,5,-.4)),(468,'anel',(0,5,-.35)),(564,NOITE,(0,5,-.35))]
def luzcor(f):
    i=max(j for j,v in enumerate(VJ) if f>=v[0]);i=max(1,i)
    for (sk,n1,n2),v in zip(LADO,(VJ[i-1][1],VJ[i][1])):
        n1.inputs[0].default_value=1. if v=='div' else 0.;n2.inputs[0].default_value=1. if v=='anel' else 0.
        n1.inputs[6].default_value=(*((.072,.077,.087) if v=='cinza' else v if isinstance(v,tuple) else VERM),1)
        for so in(n1.inputs[0],n2.inputs[0],n1.inputs[6]):so.keyframe_insert('default_value',frame=f)
    q=VJ[i][0];R=mx(-1.,15.,eo(L(f-q,0,10))) if f>=q else -3.;vs.inputs[1].default_value=VJ[i][2];vs.inputs[1].keyframe_insert('default_value',frame=f)
    lg=2.2 if q in(84,564) else .5
    ma.inputs['From Min'].default_value=R;ma.inputs['From Max'].default_value=R+lg
    for k in('From Min','From Max'):ma.inputs[k].keyframe_insert('default_value',frame=f)
    FASE.inputs[1].default_value=.95*(sum(ease(L(f,b,b+8)) for b in range(480,576,12)));FASE.inputs[1].keyframe_insert('default_value',frame=f)
    for (nf,na),ls,x in zip(OND,(ESQ,DIR),(-1,1)):
        nf.inputs[1].default_value=f*.95;viv=1. if (180<=f<228 and x<0) or (228<=f<276 and x>0) or 276<=f<324 else 0.;na.inputs[1].default_value=viv*(.25+.9*bate(f,ls,5.))
        nf.inputs[1].keyframe_insert('default_value',frame=f);na.inputs[1].keyframe_insert('default_value',frame=f)
    c=0. if f<T1 else eo(L(f-T1,0,7))
    for so,a_,b_ in COR:so.default_value=mx(a_,b_,c);so.keyframe_insert('default_value',frame=f)
    g=f-T1
    if f<T1:lz=mx(1.,.50,ease(L(f,T0-3,T0+5)))
    else:lz=1.10+.22*math.exp(-g/4.)+.06*bate(f,range(96,564,12),3)+.2*bate(f,(468,),4)
    fu=seg(f,[(0,0,1.),(564,580,.62)]);fp=seg(f,[(0,0,1.),(564,580,.30)])
    for k_,e_ in((K1,520*fu),(K2,330),(K3,300),(K4,190*fu),(K5,170*fp),(K6,75*fu),(K7,seg(f,[(0,0,0.),(84,90,120.),(180,190,420.)])*fu)):k_.data.energy=e_*lz;k_.data.keyframe_insert('energy',frame=f)
    lo_=ease(L(f,606,616))*(1 if f>=612 else .6);gf.inputs[1].default_value=lo_;ge_.inputs[1].default_value=1.0+1.2*math.exp(-(f-612)/4.)*(f>=612);LG.hide_render=f<605
    gf.inputs[1].keyframe_insert('default_value',frame=f);ge_.inputs[1].keyframe_insert('default_value',frame=f);LG.keyframe_insert('hide_render',frame=f)
    for wi,(W,a_,b_) in enumerate(PAL):
        n=len(W);hits=range(96,660,12)
        for i,(e,b,q) in enumerate(W):
            ps=.8 if n<9 else .45;k=L(f,a_+i*ps,a_+i*ps+8);kk=back(k,1.5);s_=ei(L(f,b_+i*.35,b_+i*.35+7));bt=.05*bate(f-i*.35,hits,3.)*(1 if k>=1 else 0)*(0. if wi>5 else 1)
            am=.45 if wi in(2,3) else 1.
            e.location=b+V((s_*b.x*.5,-(1-kk)*3.*am-s_*5*am,((1-kk)*1.4+bt)*am+s_*(1.2 if i%2 else -1.2)*am));e.rotation_euler=(math.radians(90-(1-kk)*110+s_*80),0,math.radians((1-kk)*30*(-1)**i));e.scale=(max(.001,min(1,k*2.5)),)*3;q.hide_render=not(k>0 and s_<1)
            q.keyframe_insert('hide_render',frame=f)
            for z in('location','rotation_euler','scale'):e.keyframe_insert(z,frame=f)
def monta(f):
    if f<180:
        cenaA(f)
        if f>=164:                                  # os objetos saem para abrir espaco
            for i,(n,o) in enumerate(O.items()):
                k=ei(L(f,164+i*1.2,174+i*1.2));o.location=V(o.location)+V((o.location.x*3.2*k,-1.5*k,(o.location.z+.2)*2.2*k));o.keyframe_insert('location',frame=f)
        pu=bate(f,JUN)
    else:cenaB(f)
    luzcor(f)
