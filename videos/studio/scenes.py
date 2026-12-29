import bpy, math, random, sys, os, textwrap
OUT=os.environ.get('OUT','/tmp')
from mathutils import Vector
which=sys.argv[1]; q=float(sys.argv[2]) if len(sys.argv)>2 else 1; spp=int(sys.argv[3]) if len(sys.argv)>3 else 64
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=spp; S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.cycles.sample_clamp_indirect=4
S.render.threads_mode='FIXED'; S.render.threads=2
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; bg=W.node_tree.nodes.get('Background') or W.node_tree.nodes.new('ShaderNodeBackground')
def world(c,s): bg.inputs[0].default_value=(*c,1); bg.inputs[1].default_value=s
def mat(name,c,r=.4,m=0,em=None,es=0,coat=0):
    x=bpy.data.materials.new(name); x.use_nodes=True; p=next(n for n in x.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=r; p.inputs['Metallic'].default_value=m
    if em: p.inputs['Emission Color'].default_value=(*em,1); p.inputs['Emission Strength'].default_value=es
    p.inputs['Coat Weight'].default_value=coat; return x
def fin(o,m,bev=0,smooth=True):
    o.data.materials.append(m)
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=5; b.limit_method='ANGLE'
    if smooth:
        for f in o.data.polygons: f.use_smooth=True
        if bev:
            w=o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def box(loc,size,m,bev=.02,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=size; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); return fin(o,m,bev)
def cyl(loc,r,d,m,bev=.02,rot=(0,0,0),v=64):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,location=loc,rotation=rot,vertices=v); return fin(bpy.context.object,m,bev)
def sph(loc,r,m,sc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=48,ring_count=24); o=bpy.context.object; o.scale=sc; return fin(o,m)
def tor(loc,R,r,m,rot=(0,0,0),sc=(1,1,1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,location=loc,rotation=rot,major_segments=72,minor_segments=24); o=bpy.context.object; o.scale=sc; return fin(o,m)
def area(loc,to,size,e,c):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.color=c; l.size=size; o=bpy.data.objects.new('l',l); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def cam(loc,to,lens,focus=None,f=2.0):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=36; o=bpy.data.objects.new('c',c); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.camera=o
    if focus: c.dof.use_dof=True; c.dof.focus_distance=(Vector(focus)-Vector(loc)).length; c.dof.aperture_fstop=f
def curve(pts,r,m):
    cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=8; cu.resolution_u=24; s=cu.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u=True; s.order_u=4
    for p,a in zip(s.points,pts): p.co=(*a,1)
    o=bpy.data.objects.new('c',cu); S.collection.objects.link(o); cu.materials.append(m); return o
random.seed(4)
if which=='desk':
    world((.012,.018,.05),1)
    wood=mat('wood',(.16,.07,.03),.32,coat=.3); nt=wood.node_tree; p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.5,5,5); no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; no.inputs['Detail'].default_value=9; no.inputs['Distortion'].default_value=1.2
    cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.3; cr.color_ramp.elements[0].color=(.05,.02,.009,1); cr.color_ramp.elements[1].position=.72; cr.color_ramp.elements[1].color=(.3,.135,.055,1)
    nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],no.inputs['Vector']); nt.links.new(no.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],p.inputs['Base Color'])
    box((0,.6,-.1),(8,5,.2),wood,.03)
    dark=mat('d',(.02,.02,.03),.35); cush=mat('cu',(.015,.013,.015),.75); acc=mat('a',(.75,.16,.05),.25,coat=.6); steel=mat('s',(.7,.7,.72),.22,1)
    # headphones: band standing, right cup on, left cup snapped off
    Rb=.62; pts=[(-Rb*math.cos(t)*1.0,.15,.55+Rb*1.12*math.sin(t)) for t in [math.pi*i/14 for i in range(15)]]
    curve(pts,.05,dark); curve([(x*.93,y,z-.045) for x,y,z in pts[2:13]],.045,cush)
    curve([(Rb,.15,.55),(Rb+.02,.15,.42),(Rb+.0,.15,.3)],.022,steel); curve([(-Rb,.15,.55),(-Rb-.03,.14,.47),(-Rb-.01,.1,.4)],.022,steel)
    r=(0,math.pi/2,0); cyl((Rb+.03,.15,.29),.28,.14,acc,.04,r); cyl((Rb+.105,.15,.29),.17,.02,steel,.008,r); tor((Rb-.07,.15,.29),.2,.085,cush,r)
    rr=(.12,-.1,.4); cyl((-.52,-.42,.1),.28,.14,acc,.04,rr); cyl((-.53,-.43,.178),.17,.02,steel,.008,rr); tor((-.515,-.41,.03),.2,.07,cush,rr)
    curve([(-.4,-.6,.12),(-.2,-.75,.015),(.05,-.62,.012),(.1,-.5,.012)],.011,mat('wire',(.8,.35,.05),.4)); curve([(-.38,-.58,.12),(-.25,-.66,.03),(-.1,-.7,.012),(-.02,-.58,.012)],.011,mat('w2',(.1,.3,.8),.4))
    for i in range(5): box((random.uniform(-.3,.35),random.uniform(-.75,-.3),.012),(.05*random.uniform(.5,1.2),.03,.018),dark,.004,(0,0,random.random()*3))
    card=mat('card',(.42,.25,.13),.8); box((-1.0,1.35,.32),(1.0,.75,.64),card,.015,(0,0,.25)); box((-1.03,.965,.33),(.2,.02,.64),mat('tape',(.75,.6,.4),.4),.004,(0,0,.25))
    lampc=mat('lc',(.9,.75,.5),.5,em=(1,.5,.17),es=2.6); cyl((1.35,1.45,.03),.22,.06,steel,.02); cyl((1.35,1.45,.6),.02,1.2,steel,.004)
    bpy.ops.mesh.primitive_cone_add(radius1=.42,radius2=.24,depth=.5,location=(1.35,1.45,1.35),vertices=64); fin(bpy.context.object,lampc)
    # window with city lights
    fr=mat('fr',(.03,.03,.045),.5); wall=mat('wall',(.05,.055,.1),.8)
    for x,w in((-2.6,2.2),(2.6,2.2)): box((x,3.4,2),(w,.15,8),wall,.0)
    box((0,3.4,-.1),(8,.15,1.1),wall,0)
    for x in(-1.5,0,1.5): box((x,3.35,2.5),(.07,.1,5),fr,.01)
    box((0,3.35,2.1),(3.2,.1,.07),fr,.01)
    cols=[(1,.55,.2),(1,.8,.5),(.35,.6,1),(1,.3,.35),(.4,.9,1)]
    ms=[mat(f'e{i}',(0,0,0),1,em=c,es=9) for i,c in enumerate(cols)]
    for i in range(170):
        z=abs(random.gauss(0,1))*3.0-1.0; bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(.04,.1),location=(random.uniform(-6,6),random.uniform(13,19),z),subdivisions=2); bpy.context.object.data.materials.append(random.choice(ms))
    area((-3.2,-1.6,2.6),(0,0,.4),1.4,150,(.55,.7,1)); area((1.4,1.0,1.5),(.2,0,.2),.6,75,(1,.6,.28)); area((0,2.6,2.2),(0,0,.4),1.5,55,(.4,.55,1))
    cam((0,-4.3,1.75),(0,.2,.98),44,(.1,.0,.4),.42); res=(930,1650)
elif which in('shelf0','shelf1'):
    full=which=='shelf1'; world((.01,.015,.03),1)
    shelf=mat('sh',(.055,.07,.13),.45); back=mat('bk',(.02,.03,.065),.7); fl=mat('fl',(.02,.025,.045),.13,coat=.5)
    box((0,0,-.05),(12,12,.1),fl,0); box((0,3.25,3),(12,.1,8),back,0)
    glow=(.12,.85,.7) if full else (1,.24,.12); strip=mat('st',(0,0,0),1,em=glow,es=2.6 if full else 2.2)
    for r in range(8):
        box((0,2.9,.25+r*.82),(6.4,.62,.06),shelf,.01); box((0,2.62,.215+r*.82),(6.4,.015,.012),strip,0)
    for c in range(6): box((-3.1+c*1.24,2.9,3.1),(.06,.64,6.4),shelf,.01)
    pal=[(.04,.33,.42),(.75,.33,.08),(.08,.16,.42),(.62,.6,.52),(.07,.42,.3),(.55,.1,.13)]; bm=[mat(f'b{i}',c,.45) for i,c in enumerate(pal)]; lab=mat('lab',(.85,.85,.8),.6)
    for r in range(8):
        for c in range(5):
            x=-3.0+c*1.24; end=x+1.12
            if not full and random.random()<.86: continue
            while x<end-.12:
                w=random.uniform(.1,.17); h=random.uniform(.48,.66)
                if x+w>end: break
                box((x+w/2,2.85,.28+r*.82+h/2),(w*.94,.44,h),random.choice(bm),.01)
                box((x+w/2,2.626,.28+r*.82+h*.7),(w*.6,.006,h*.24),lab,0); x+=w
                if not full and random.random()<.5: break
    area((-3,-1,5),(0,2.8,2.5),2.2,260 if full else 130,(.75,.9,1)); area((3.2,.2,1.2),(0,2.8,2),1.4,170 if full else 170,glow); area((0,1.2,6.4),(0,2.9,3),2,130,(.6,.75,1))
    cam((0,-4.2,1.9),(0,2.8,2.45),36,(0,.3,2),1.0); res=(930,1650)
else: # robot
    good=which=='robot1'; S.render.film_transparent=True; world((.09,.11,.17),1)
    white=mat('wh',(.8,.83,.88),.22,coat=.8); dk=mat('dk',(.012,.014,.022),.08,coat=1); gr=mat('gr',(.12,.14,.2),.35,.6); g=(.1,.95,.72) if good else (1,.25,.1); gl=mat('gl',(0,0,0),1,em=g,es=1.6)
    h=box((0,0,1.55),(1.5,1.05,1.12),white,.36); h.modifiers['b'].segments=14
    v=box((0,-.44,1.54),(1.2,.3,.78),dk,.14); v.modifiers['b'].segments=10
    for s in(-1,1): cyl((s*.79,0,1.55),.22,.16,gr,.05,(0,math.pi/2,0)); tor((s*.875,0,1.55),.13,.025,gl,(0,math.pi/2,0))
    cyl((0,0,2.24),.03,.34,gr,.005); sph((0,0,2.46),.1,gl); cyl((0,0,.95),.2,.2,gr,.03)
    b=sph((0,0,.42),.62,white,(1,.82,.86)); sph((0,-.47,.52),.13,gl,(1,.35,1))
    for s in(-1,1):
        sph((s*.68,0,.72),.16,gr)
        e=(s*.92,-.18,.3) if not good or s>0 else (s*.86,-.5,.52)
        curve([(s*.68,0,.72),(s*.9,-.02,.55),e],.075,white); sph(e,.135,gr)
    if good:
        pg=mat('pg',(.93,.93,.9),.6); ln=mat('ln',(.16,.2,.3),.6); a=(.12,0,.12)
        box((-1.0,-.66,.86),(.62,.02,.82),pg,.008,a)
        for i in range(5): box((-1.0+(-.06 if i in(2,4) else 0)+(.33-i*.13)*.12,-.678-(.33-i*.13)*.1,.88+(.27-i*.13)),(.46 if i not in(2,4) else .34,.006,.035),gl if i==1 else ln,0,a)
    area((-2.6,-3,4),(0,0,1.2),1.8,270,(1,.97,.92)); area((2.8,.8,2.6),(0,0,1.2),1.2,300,g); area((-2.6,1.6,2),(0,0,1.2),1,170,(.35,.55,1))
    cam((0,-7.2,1.75),(0,0,1.24),82); res=(1000,1060)
S.render.resolution_x=int(res[0]*q); S.render.resolution_y=int(res[1]*q); S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA' if S.render.film_transparent else 'RGB'
S.render.filepath=f'{OUT}/{which}.png'; bpy.ops.render.render(write_still=True)
