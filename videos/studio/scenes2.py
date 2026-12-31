src=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'scenes.py')).read()
import textwrap
head=src[:src.index("if which=='desk':")]; exec(head)
res=(930,1650)
if which=='bill':
    a=src.index("    world((.012"); b=src.index("    # headphones"); exec(textwrap.dedent(src[a:b]))
    world((.03,.018,.03),1)
    a=src.index("    # window"); b=src.index("    area((-3.2"); exec(textwrap.dedent(src[a:b]).replace("(.35,.6,1)","(1,.4,.5)"))
    body=mat('body',(.05,.06,.09),.3,coat=.6); box((0,1.15,.36),(1.35,.95,.72),body,.12); box((0,1.0,.735),(.98,.12,.03),dark,.008)
    red=mat('red',(0,0,0),1,em=(1,.08,.05),es=3); sph((.5,.665,.5),.04,red); box((-.2,.67,.5),(.6,.03,.2),mat('scr',(0,0,0),.3,em=(1,.22,.1),es=.9),.02)
    paper=mat('pap',(.93,.91,.86),.7); ink=mat('ink',(.05,.05,.08),.7); rk=mat('rk',(.75,.03,.02),.6)
    K=[(1.02,.5),(1.0,.8),(.9,1.12),(.62,1.24),(.36,1.02),(.2,.6),(.02,.2),(-.3,.03),(-.75,.03),(-1.1,.16),(-1.45,.1),(-1.8,.02),(-2.3,.03),(-2.8,.1)]
    def cr4(p0,p1,p2,p3,t): return tuple(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3) for a,b,c,d in zip(p0,p1,p2,p3))
    P=[]; 
    for i in range(1,len(K)-2):
        for j in range(24): P.append(cr4(K[i-1],K[i],K[i+1],K[i+2],j/24))
    def strip(x0,x1,pts,off,m):
        vs=[];fs=[]
        for i,(y,z) in enumerate(pts):
            q=pts[min(i+1,len(pts)-1)];o=pts[max(i-1,0)];dy,dz=q[0]-o[0],q[1]-o[1];l=math.hypot(dy,dz) or 1;ny,nz=dz/l,-dy/l
            if nz<0 and i>70: ny,nz=-ny,-nz
            sx=.10*max(0,(i-100)/130)*math.sin(i*.03)
            vs+=[(x0+sx,y+ny*off,z+nz*off),(x1+sx,y+ny*off,z+nz*off)]
            if i: fs.append((2*i-2,2*i-1,2*i+1,2*i))
        me=bpy.data.meshes.new('s');me.from_pydata(vs,[],fs);o=bpy.data.objects.new('s',me);S.collection.objects.link(o);me.materials.append(m)
        for f in me.polygons:f.use_smooth=True
    strip(-.43,.43,P,0,paper)
    for i in range(44,len(P)-6,7):
        big=(i-44)%63==56; seg=P[i:i+(4 if big else 3)]
        idx=i
        def st(x0,x1,m):
            vs=[];fs=[]
            for k in range(4 if big else 3):
                y,z=P[i+k];q=P[i+k+1];o=P[i+k-1];dy,dz=q[0]-o[0],q[1]-o[1];l=math.hypot(dy,dz);ny,nz=dz/l,-dy/l
                if ny>0 and i<100: ny,nz=-ny,-nz
                if nz<0: ny,nz=-ny,-nz
                sx=.10*max(0,(i+k-100)/130)*math.sin((i+k)*.03)
                vs+=[(x0+sx,y+ny*.006,z+nz*.006),(x1+sx,y+ny*.006,z+nz*.006)]
                if k: fs.append((2*k-2,2*k-1,2*k+1,2*k))
            me=bpy.data.meshes.new('l');me.from_pydata(vs,[],fs);o=bpy.data.objects.new('l',me);S.collection.objects.link(o);me.materials.append(m)
        m=rk if big else ink; st(-.34,-.34+(.3 if big else random.uniform(.2,.38)),m); st(.34-(.24 if big else .15),.34,m)
    mug=mat('mug',(.75,.16,.05),.25,coat=.6); cyl((-1.25,.35,.2),.2,.4,mug,.03); cyl((-1.25,.35,.4),.165,.01,dark,0); tor((-1.47,.35,.2),.11,.03,mug,(math.pi/2,0,0))
    area((-3.2,-1.6,2.6),(0,0,.4),1.4,120,(.6,.7,1)); area((2.2,-1.2,2.2),(0,0,.3),1.0,95,(1,.62,.35)); area((0,2.6,2.2),(0,0,.4),1.5,60,(1,.5,.4))
    cam((0,-4.4,2.35),(0,.1,.62),42,(0,.0,.4),.6)
elif which=='clock':
    a=src.index("    world((.012"); b=src.index("    # headphones"); exec(textwrap.dedent(src[a:b]))
    a=src.index("    # window"); b=src.index("    cols=[(1"); exec(textwrap.dedent(src[a:b]))
    world((.014,.014,.04),1)
    pal=[(1,.62,.2),(1,.25,.3),(.35,.75,1),(1,.85,.55),(.9,.35,.9)]; ms=[mat(f'fw{i}',(0,0,0),1,em=c,es=8) for i,c in enumerate(pal)]
    def dot(x,y,z,r,m): bpy.ops.mesh.primitive_ico_sphere_add(radius=r,location=(x,y,z),subdivisions=2); bpy.context.object.data.materials.append(m)
    for n,(fx,fz,R) in enumerate([(-3.0,6.6,1.7),(2.6,7.6,2.1),(.2,8.9,1.3),(3.6,4.7,1.1),(-3.9,4.3,.9)]):
        for i in range(16):
            for k in (.45,.75,1): A=i*math.pi/8+n; dot(fx+math.cos(A)*R*k,15,fz+math.sin(A)*R*k,.035+.045*k,ms[n])
    for i in range(60): dot(random.uniform(-6,6),random.uniform(13,18),random.uniform(-1,1.6),random.uniform(.04,.08),ms[random.choice([0,3])])
    rim=mat('rim',(.8,.2,.05),.22,.25,coat=1); brass=mat('br',(.85,.58,.25),.22,1); facem=mat('fc',(.92,.89,.82),.5); cz=1.12; R=(math.pi/2,0,0)
    cyl((0,.35,cz),.86,.42,rim,.06,R,96); cyl((0,.13,cz),.77,.04,facem,.004,R,96); tor((0,.135,cz),.79,.05,brass,R)
    for i in range(60):
        A=i*math.pi/30; big=i%5==0; rr=.69 if big else .715; o=box((math.sin(A)*rr,.105,cz+math.cos(A)*rr),((.035 if big else .012),.012,(.1 if big else .045)),dark,0,(0,A,0))
    for s in(-1,1):
        sph((s*.5,.35,cz+.92),.27,brass,(1,1,.8)); cyl((s*.5,.35,cz+.72),.025,.2,steel,.004); cyl((s*.52,.3,.13),.06,.36,brass,.02,(0,-s*.35,0))
    cyl((0,.35,cz+1.03),.045,.2,steel,.01)
    def gift(x,y,w,h,c1,c2,rot):
        m1=mat('g',c1,.35,coat=.4); m2=mat('r',c2,.3,coat=.6); r=(0,0,rot); ca,sa=math.cos(rot),math.sin(rot)
        box((x,y,h/2),(w,w,h),m1,.02,r); box((x,y,h/2),(w*.16,w*1.015,h*1.01),m2,.004,r); box((x,y,h/2),(w*1.015,w*.16,h*1.01),m2,.004,r)
        for s in(-1,1): tor((x+s*w*.16*ca,y+s*w*.16*sa,h+w*.12),w*.15,w*.04,m2,(math.pi/2,s*.5,rot),(1.25,.8,1))
        sph((x,y,h+w*.05),w*.07,m2)
    gift(-1.18,.15,.62,.5,(.05,.2,.32),(.85,.6,.25),.3); gift(1.2,.05,.52,.62,(.55,.05,.08),(.9,.85,.75),-.25); gift(1.0,-.75,.36,.26,(.85,.8,.7),(.7,.08,.1),.5)
    wire=mat('wi',(.02,.05,.03),.6); bulb=mat('bu',(0,0,0),1,em=(1,.62,.22),es=5); pts=[(-2.4+i*.4,2.6,3.35-.5*math.sin(i*math.pi/12*2 if i<7 else (i-6)*math.pi/6)) for i in range(13)]
    pts=[(-2.4+i*.2,2.6,3.4-.55*abs(math.sin(i*math.pi/12))) for i in range(25)]; curve(pts,.012,wire)
    for p in pts[::2]: sph((p[0],p[1]-.02,p[2]-.06),.05,bulb)
    for i in range(26): box((random.uniform(-1.5,1.5),random.uniform(-1.6,-.35),.006),(.05,.022,.004),random.choice([rim,brass,ms[2],facem]),0,(0,0,random.random()*3))
    area((-2.8,-2.6,3.2),(0,.2,1),1.5,150,(.75,.85,1)); area((2.4,-1.8,2.4),(0,.2,.8),1,90,(1,.65,.35)); area((0,2.4,2.8),(0,.2,1),1.6,60,(1,.55,.4))
    cam((0,-5.8,1.5),(0,.2,1.06),44,(0,.1,1.1),.42)
    from bpy_extras.object_utils import world_to_camera_view as wv; S.render.resolution_x,S.render.resolution_y=930,1650; bpy.context.view_layer.update()
    for p in [(0,.1,cz),(.7,.1,cz),(0,.1,cz+.7)]: v=wv(S,S.camera,Vector(p)); print('PT',round(v.x,4),round(1-v.y,4))
elif which=='oldserver':
    a=src.index("    world((.012"); b=src.index("    # headphones"); exec(textwrap.dedent(src[a:b]))
    world((.02,.026,.05),1); R=(math.pi/2,0,0)
    box((0,2.3,2.5),(9,.1,7),mat('wall',(.085,.1,.16),.9),0)
    def text(x,y,z,s,t,m,rot=R):
        c=bpy.data.curves.new('t','FONT'); c.body=t; c.size=s; c.align_x='CENTER'; c.extrude=.002; f='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
        if os.path.exists(f): c.font=bpy.data.fonts.load(f)
        o=bpy.data.objects.new('t',c); S.collection.objects.link(o); o.location=(x,y,z); o.rotation_euler=rot; c.materials.append(m)
    body=mat('body',(.07,.08,.105),.42,.2,coat=.2); bay=mat('bay',(.02,.023,.032),.5); trim=mat('tr',(.2,.22,.27),.4,.5); on=mat('on',(0,0,0),1,em=(.1,1,.5),es=9); act=mat('act',(0,0,0),1,em=(1,.5,.1),es=5)
    ink=mat('ink',(.03,.03,.05),.8); red=mat('red',(.7,.05,.03),.7); pap=mat('pap',(.8,.77,.68),.8)
    # server
    box((0,.45,1.0),(1.22,1.5,1.9),body,.05); box((0,-.31,1.0),(1.08,.03,1.76),bay,.012)
    for i in range(4):
        z=1.66-i*.2; box((0,-.335,z),(.98,.04,.165),trim,.012); box((-.1,-.36,z),(.62,.012,.03),bay,.004); sph((.36,-.36,z),.016,on if i%2==0 else act); sph((.42,-.36,z),.016,on)
    for i in range(9): box((0,-.33,.72-i*.062),(.98,.03,.026),trim,.004)
    tor((.4,-.335,.86),.05,.012,on,R); sph((.4,-.335,.86),.022,on)
    # sticky note
    note=mat('note',(.95,.72,.12),.7); nr=(math.pi/2,.07,0); box((-.17,-.375,1.02),(.5,.012,.46),note,.002,(0,.07,0)); text(-.165,-.384,1.07,.155,'TEST',ink,nr); text(-.18,-.384,.9,.078,'2 days only',ink,nr)
    # calendar still on March
    box((-1.0,2.22,2.3),(.86,.03,.98),pap,.006); box((-1.0,2.2,2.69),(.86,.03,.24),red,.004); text(-1.0,2.18,2.64,.15,'MARCH',pap)
    for i in range(31): box((-1.33+(i%7)*.11,2.2,2.47-(i//7)*.13),(.06,.01,.06),ink if i!=29 else red,0)
    # dust
    dm=mat('dust',(.42,.4,.37),1); nt=dm.node_tree; p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=9; no.inputs['Detail'].default_value=8; cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.36; cr.color_ramp.elements[0].color=(.1,.1,.1,1); cr.color_ramp.elements[1].position=.62; cr.color_ramp.elements[1].color=(.95,.95,.95,1); nt.links.new(no.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],p.inputs['Alpha'])
    box((0,.45,1.953),(1.16,1.44,.008),dm,0)
    for i in range(420):
        x,y=random.uniform(-1.9,1.9),random.uniform(-1.7,1.6)
        if abs(x)<.62 and y>-.3: continue
        sph_r=random.uniform(.004,.011); bpy.ops.mesh.primitive_ico_sphere_add(radius=sph_r,location=(x,y,.004),subdivisions=1); bpy.context.object.data.materials.append(dm)
    # cobwebs: spokes from a corner, joined by sagging threads
    web=mat('web',(.85,.88,.95),.6,em=(.7,.8,1),es=.22)
    def cob(c,ends,n,sag=.12,r=.0028,ext=1.35):
        c=Vector(c); E=[Vector(e) for e in ends]
        for e in E: x=c+(e-c)*ext; curve([tuple(c),tuple((c+x)/2-Vector((0,0,.015))),tuple(x)],r,web)
        for k in range(1,n+1):
            f=(k/(n+.4))**1.1
            for u,v in zip(E,E[1:]):
                A=c+(u-c)*f; B=c+(v-c)*f; M=(A+B)/2; M+=(c-M)*sag; curve([tuple(A),tuple(M),tuple(B)],r*.75,web)
    cob((.6,-.28,1.93),[(.62,-.32,.95),(.98,-.3,.75),(1.3,-.25,1.0),(1.62,-.1,1.35),(1.75,.1,1.8),(1.7,.3,2.3),(1.35,.5,2.65),(.9,.4,2.75)],8)
    cob((-.6,-.28,1.93),[(-.62,-.32,1.2),(-.95,-.25,1.15),(-1.2,-.1,1.45),(-1.25,.1,1.85)],6)
    cob((-.58,-.345,1.9),[(-.55,-.372,1.35),(-.3,-.372,1.42),(-.12,-.372,1.62),(-.02,-.36,1.9)],5,r=.0022,ext=1)
    # boxes and a cable
    card=mat('card',(.42,.25,.13),.85); tape=mat('tape',(.7,.55,.36),.5); box((1.35,1.35,.42),(1.0,.8,.84),card,.015,(0,0,-.2)); box((1.35,1.35,.43),(.2,.815,.845),tape,.004,(0,0,-.2)); box((1.28,1.4,1.1),(.72,.6,.5),card,.015,(0,0,.12)); box((-1.45,1.1,.3),(.8,.8,.6),card,.015,(0,0,.2)); box((-1.45,1.1,.31),(.16,.815,.605),tape,.004,(0,0,.2))
    curve([(-.4,1.2,.3),(-.9,.8,.02),(-1.15,.1,.02),(-.8,-.45,.02),(-1.3,-.8,.02),(-2.4,-.6,.02)],.028,dark)
    # window light on the wall, warm lamp from the right
    area((-3.0,-2.2,3.6),(0,.2,1),1.1,150,(.62,.75,1)); area((2.6,-1.4,2.6),(.2,.3,1.1),.7,95,(1,.6,.3)); area((1.9,1.0,3.6),(.4,.6,1.6),.6,75,(.8,.9,1)); area((-.6,-.2,3.9),(-.8,2.3,2.7),.6,28,(1,.75,.5))
    cam((.25,-5.6,1.95),(.05,.2,1.42),44,(0,-.3,1.2),1.4)
elif which=='icecart':
    a=src.index("    world((.012"); b=src.index("    # headphones"); exec(textwrap.dedent(src[a:b]))
    a=src.index("    # window"); b=src.index("    area((-3.2"); exec(textwrap.dedent(src[a:b]).replace("(1,.55,.2)","(.5,.75,1)").replace("(1,.3,.35)","(.45,.6,1)"))
    world((.02,.035,.07),1); S.cycles.max_bounces=8; S.cycles.transmission_bounces=6; S.cycles.transparent_max_bounces=6; S.cycles.caustics_reflective=S.cycles.caustics_refractive=False
    from mathutils import noise
    wire=mat('wire',(.85,.87,.9),.2,.9); red=mat('red',(.8,.05,.03),.3,coat=.6); cream=mat('cream',(.9,.86,.76),.6)
    def text(x,y,z,s,t,m,rot):
        c=bpy.data.curves.new('t','FONT'); c.body=t; c.size=s; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.004; f='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
        if os.path.exists(f): c.font=bpy.data.fonts.load(f)
        o=bpy.data.objects.new('t',c); S.collection.objects.link(o); o.location=(x,y,z); o.rotation_euler=rot; c.materials.append(m)
    # ice: a rounded block with an uneven, frosted surface
    def ice(name,frost,scale):
        m=mat(name,(.8,.93,1),.03); nt=m.node_tree; p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); p.inputs['Transmission Weight'].default_value=1; p.inputs['IOR'].default_value=1.12
        n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=6; r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.5; r.color_ramp.elements[0].color=(.02,.02,.02,1); r.color_ramp.elements[1].position=.75; r.color_ramp.elements[1].color=(frost,)*3+(1,)
        nt.links.new(n.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],p.inputs['Roughness']); bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.25; bu.inputs['Distance'].default_value=.03; nt.links.new(n.outputs[0],bu.inputs['Height']); nt.links.new(bu.outputs[0],p.inputs['Normal'])
        # let light reach what is inside the ice
        lp=nt.nodes.new('ShaderNodeLightPath'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.86,.94,1,1); mx=nt.nodes.new('ShaderNodeMixShader'); ou=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); nt.links.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]); nt.links.new(p.outputs[0],mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],ou.inputs[0]); return m
    im=ice('ice',.45,3.2); bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; H=Vector((.93,.65,1.02)); rr=.13
    import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=70,use_grid_fill=True)
    for v in bm.verts:
        q3=Vector([2*v.co[i]*H[i] for i in range(3)]); inn=Vector([max(-(H[i]-rr),min(H[i]-rr,q3[i])) for i in range(3)]); d3=q3-inn; v.co=inn+d3.normalized()*rr+Vector((0,.35,1.02))
    bm.normal_update(); bm.to_mesh(o.data); bm.free()
    for v in o.data.vertices: d=noise.noise(v.co*1.7)*.07+noise.noise(v.co*4.5)*.022; v.co+=v.normal*d
    fin(o,im)
    # cart, seen from the side: basket narrows towards the front (left)
    def rod(a,b,r=.012,m=wire): curve([a,tuple((Vector(a)+Vector(b))/2),b],r,m)
    Y0,Y1=.02,.68; T=[(-.62,1.22),(.5,1.36)]; Bm=[(-.5,.74),(.38,.7)]
    L=lambda p,q,t:(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)
    for y in(Y0,Y1):
        for k in range(6): u=L(T[0],Bm[0],k/5); v=L(T[1],Bm[1],k/5); rod((u[0],y,u[1]),(v[0],y,v[1]),.02 if k in(0,5) else .009)
        for k in range(12): u=L(T[0],T[1],k/11); v=L(Bm[0],Bm[1],k/11); rod((u[0],y,u[1]),(v[0],y,v[1]),.02 if k in(0,11) else .009)
        curve([(.5,y,1.36),(.62,y,1.5),(.7,y,1.55)],.022,wire); curve([(.38,y,.7),(.5,y,.5),(.42,y,.36),(.1,y,.34),(-.5,y,.34)],.022,wire); rod((-.42,y,.74),(-.45,y,.34),.018)
        for x in(-.45,.4): tor((x,y,.2),.075,.035,dark,R:=(math.pi/2,0,0)); cyl((x,y,.2),.05,.05,steel,.005,R); rod((x,y,.2),(x,y,.35),.016)
    for k in range(6):
        for A,B2 in((T[0],Bm[0]),(T[1],Bm[1])): u=L(A,B2,k/5); rod((u[0],Y0,u[1]),(u[0],Y1,u[1]),.009)
    cyl((.7,.35,1.55),.035,.76,red,.01,(math.pi/2,0,0))
    # shopping: gift boxes and a sale tag
    def gift(x,y,z,w,h,c1,c2,rot):
        m1=mat('g',c1,.4,coat=.3); m2=mat('r',c2,.35,coat=.4); r=(0,0,rot); box((x,y,z+h/2),(w,w,h),m1,.015,r); box((x,y,z+h/2),(w*.17,w*1.02,h*1.01),m2,.003,r); box((x,y,z+h/2),(w*1.02,w*.17,h*1.01),m2,.003,r)
        for s in(-1,1): tor((x+s*w*.16,y,z+h+w*.12),w*.15,w*.045,m2,(math.pi/2,s*.5,rot))
    gift(-.24,.35,.76,.42,.62,(.75,.16,.05),(.95,.85,.6),.2); gift(.2,.38,.76,.4,.78,(.05,.3,.42),(.95,.75,.3),-.15)
    box((-.08,-.05,1.0),(.68,.03,.34),red,.03,(0,-.08,0)); text(-.08,-.072,1.0,.24,'SALE',cream,(math.pi/2,.08,0))
    # icicles on the front edge, broken pieces and frost on the table
    for i in range(11):
        x=-.8+i*.16+random.uniform(-.03,.03); l=random.uniform(.12,.4); bpy.ops.mesh.primitive_cone_add(radius1=random.uniform(.028,.045),radius2=.002,depth=l,location=(x,-.33,1.86-l/2),rotation=(math.pi,0,0),vertices=24); fin(bpy.context.object,im)
    for i in range(16):
        x,y=random.uniform(-1.5,1.5),random.uniform(-1.5,-.5); s=random.uniform(.04,.15); box((x,y,s*.4),(s,s*random.uniform(.6,1),s*.8),im,s*.18,(random.random()*.5,random.random()*.5,random.random()*3))
    fm=mat('frost',(.85,.93,1),.8); nt=fm.node_tree; p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); tc=nt.nodes.new('ShaderNodeTexCoord'); gr=nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type='SPHERICAL'; mp=nt.nodes.new('ShaderNodeMapping'); no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=14; no.inputs['Detail'].default_value=9
    mp.inputs['Scale'].default_value=(.58,.62,1); ma=nt.nodes.new('ShaderNodeMath'); ma.operation='MULTIPLY'; cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.12; cr.color_ramp.elements[1].position=.42; cr.color_ramp.elements[1].color=(.5,.5,.5,1)
    nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],gr.inputs[0]); nt.links.new(tc.outputs['Object'],no.inputs['Vector']); nt.links.new(gr.outputs[0],ma.inputs[0]); nt.links.new(no.outputs[0],ma.inputs[1]); nt.links.new(ma.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],p.inputs['Alpha'])
    box((0,.0,.003),(4.4,3.8,.004),fm,0,)
    area((-3.0,-2.4,3.4),(0,.2,1),1.3,170,(.6,.8,1)); area((2.6,-1.6,2.4),(0,.2,.9),.8,80,(1,.72,.45)); area((.4,2.6,2.8),(0,.3,1),1.5,150,(.35,.65,1))
    cam((.3,-5.7,1.9),(0,.2,1.13),43,(0,-.1,1.05),1.0)
else:
    ok=which=='rack1'; world((.008,.011,.024),1); g=(.1,.9,.72) if ok else (1,.13,.07)
    body=mat('b',(.025,.03,.045),.35,.5); face=mat('f',(.045,.055,.08),.45,.6); fl=mat('fl',(.03,.035,.05),.1,coat=1); st=mat('st',(0,0,0),1,em=g,es=2.6); wh=mat('wl',(0,0,0),1,em=(.75,.88,1),es=2.2)
    L=[mat('l0',(0,0,0),1,em=g,es=5),mat('l1',(0,0,0),1,em=(.3,.6,1),es=4),mat('l2',(0,0,0),1,em=g if not ok else (.6,1,.4),es=4)]
    box((0,8,-.05),(14,30,.1),fl,0); box((0,8,4.35),(14,30,.1),body,0)
    for s in(-1,1):
        for n in range(8):
            y=.4+n*1.5; x=s*2.05; box((x+s*.5,y,1.75),(1.0,1.4,3.5),body,.03); box((x-s*.02,y-.72,1.75),(.05,.03,3.4),st,0)
            for u in range(15):
                z=.25+u*.215; box((x-s*.015,y,z),(.05,1.2,.17),face,.01)
                for k in range(6 if n<4 else 3):
                    if random.random()<.72: box((x-s*.046,y-.5+k*.1,z),(.012,.035,.035),random.choice(L),0)
                box((x-s*.044,y+.3,z),(.01,.42,.03),body,0)
    for n in range(7): box((0,1+n*2,4.28),(1.1,.9,.03),wh,.01)
    box((0,13.5,2),(5,.1,5),body,0)
    area((0,-1,3.9),(0,3,0),1.6,120,(.7,.85,1)); area((0,5,1.5),(0,0,1),1.5,110,g)
    cam((0,-3.6,1.75),(0,4,1.95),27,(0,2.2,1.7),1.6)
S.render.resolution_x=int(res[0]*q); S.render.resolution_y=int(res[1]*q); S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGB'
S.render.filepath=f'{OUT}/{which}.png'; bpy.ops.render.render(write_still=True)
