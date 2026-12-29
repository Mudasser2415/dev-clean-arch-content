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
