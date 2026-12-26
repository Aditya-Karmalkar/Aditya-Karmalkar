"""Original 3D mascot Patch. Render using Blender: blender -b -t 6 -P tools/render_mascot.py -- /tmp/ak_robot_frames."""
import bpy, math, sys, os
from mathutils import Vector
from pathlib import Path

out = Path(sys.argv[sys.argv.index("--")+1]) if "--" in sys.argv else Path("/tmp/ak_robot_frames")
out.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene

def material(name,color,metal=0,rough=.3,emit=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    n=m.node_tree.nodes.get("Principled BSDF");n.inputs["Base Color"].default_value=(*color,1)
    n.inputs["Metallic"].default_value=metal;n.inputs["Roughness"].default_value=rough
    if emit:
        n.inputs["Emission Color"].default_value=(*color,1);n.inputs["Emission Strength"].default_value=emit
    return m
shell=material("Ceramic pearl",(0.79,.88,.94),.48,.23)
mid=material("Titanium pattern",(.18,.27,.34),.6,.29)
visor=material("Obsidian glass",(.009,.023,.039),.45,.15)
mint=material("Ion mint",(.045,1,.66),.16,.25,2.5)
purple=material("Iris",(.35,.22,.95),.45,.31,0.25)
carbon=material("Carbon joints",(.027,.045,.071),.5,.37)

def empty(name, xyz, parent=None):
    o=bpy.data.objects.new(name,None); scene.collection.objects.link(o);o.location=xyz
    if parent: o.parent=parent
    return o

root=empty("PATCH root",(0,0,0))
def mat(o,m):
    o.data.materials.append(m)
    return o
def box(name,xyz,dim,m,parent=root,bevel=.12):
    bpy.ops.mesh.primitive_cube_add(size=1,location=xyz)
    o=bpy.context.object;o.name=name;o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if parent: o.parent=parent
    mod=o.modifiers.new("Precision rounded edges","BEVEL");mod.width=min(bevel,min(dim)*.49);mod.segments=5
    norm=o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    for f in o.data.polygons:f.use_smooth=True
    return mat(o,m)
def ball(name,xyz,scale,m,parent=root):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=xyz)
    o=bpy.context.object;o.name=name;o.scale=scale
    if parent:o.parent=parent
    for f in o.data.polygons:f.use_smooth=True
    return mat(o,m)
def cyl(name,xyz,r,depth,m,parent=root,axis="Z"):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=depth,location=xyz)
    o=bpy.context.object;o.name=name
    if parent:o.parent=parent
    if axis=="Y":o.rotation_euler.x=math.pi/2
    if axis=="X":o.rotation_euler.y=math.pi/2
    b=o.modifiers.new("Soft edges","BEVEL");b.width=.035;b.segments=3
    o.modifiers.new("Normals","WEIGHTED_NORMAL")
    for f in o.data.polygons:f.use_smooth=True
    return mat(o,m)

# Compact original design: bubble helmet, ceramic ribs, lit face, chunky boots.
torso=empty("Torso",(0,0,1.04),root)
box("Chest shell",(0,0,0),(.94,.72,.84),shell,torso,.21)
box("Chest graphite fascia",(0,-.365,.04),(.59,.12,.48),visor,torso,.11)
cyl("Power cell bezel",(0,-.45,.05),.17,.07,mid,torso,"Y")
cyl("Power cell",(0,-.497,.05),.116,.028,mint,torso,"Y")
box("Core lower stripe",(0,-.42,-.22),(.32,.045,.045),purple,torso,.02)
box("Backpack",(0,.43,.04),(.57,.29,.61),mid,torso,.1)
box("Backpack power strip",(0,.59,.07),(.32,.035,.13),mint,torso,.015)
cyl("Neck joint",(0,0,1.56),.24,.22,carbon)

head=empty("Helmet pivot",(0,0,2.03),root)
box("Pearl helmet",(0,0,0),(1.38,1.08,1.04),shell,head,.25)
box("Glass wraparound visor",(0,-.493,-.015),(1.12,.30,.76),visor,head,.17)
box("Left eye",(-.245,-.66,.085),(.18,.055,.20),mint,head,.075)
box("Right eye",(.245,-.66,.085),(.18,.055,.20),mint,head,.075)
box("Mouth light",(0,-.665,-.148),(.23,.043,.045),mint,head,.02)
for side in (-1,1):
    cyl("Ear inset",(side*.70,0,-.025),.25,.09,mid,head,"X")
    cyl("Ear power ring",(side*.758,0,-.025),.163,.035,purple,head,"X")
cyl("Antenna",(.39,.14,.61),.027,.23,mid,head)
ball("Antenna beacon",(.39,.14,.755),(.10,.10,.10),mint,head)

arms=[]
for side in (-1,1):
    pivot=empty("Arm.L" if side<0 else "Arm.R",(side*.60,0,1.35),root)
    ball("Shoulder joint",(0,0,0),(.19,.18,.18),carbon,pivot)
    box("Arm shell",(side*.085,0,-.25),(.29,.33,.49),shell,pivot,.12)
    ball("Elbow bushing",(side*.106,-.015,-.50),(.13,.13,.13),mid,pivot)
    box("Forearm",(side*.105,-.035,-.65),(.32,.35,.31),shell,pivot,.1)
    box("Hand glove",(side*.105,-.04,-.835),(.24,.27,.16),carbon,pivot,.06)
    box("Wrist accent",(side*.105,-.217,-.64),(.17,.035,.055),purple,pivot,.02)
    pivot.rotation_euler.y=side*-.13
    arms.append(pivot)

legs=[]
for side in (-1,1):
    pivot=empty("Leg.L" if side<0 else "Leg.R",(side*.245,0,.65),root)
    ball("Hip joint",(0,0,-.05),(.14,.14,.15),carbon,pivot)
    box("Leg shell",(0,0,-.25),(.31,.34,.39),shell,pivot,.10)
    ball("Ankle joint",(0,0,-.46),(.12,.13,.12),mid,pivot)
    box("Foot shell",(0,-.10,-.57),(.44,.63,.25),shell,pivot,.09)
    box("Foot sole",(0,-.10,-.68),(.42,.60,.07),carbon,pivot,.03)
    box("Boot LED",(0,-.421,-.55),(.23,.028,.05),mint,pivot,.016)
    legs.append(pivot)

# Scene setup with cinematic lights and transparent background.
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat("-Z","Y").to_euler()
def light(name,xyz,power,color,size):
    bpy.ops.object.light_add(type="AREA",location=xyz);o=bpy.context.object;o.name=name
    o.data.energy=power;o.data.color=color;o.data.shape="DISK";o.data.size=size;aim(o,(0,0,1.25))
light("Soft white key",(-4,-5,6),620,(.73,.90,1),4.5)
light("Mint face fill",(3,-4,2.7),360,(.30,1,.80),3.5)
light("Violet edge",(-4,3,4.7),680,(.55,.41,1),3.2)
light("Overhead",(1,1,6),440,(1,.9,.79),3)
bpy.ops.object.camera_add(location=(4.2,-7.8,3.7))
cam=bpy.context.object;aim(cam,(0,0,1.30));cam.data.type="ORTHO";cam.data.ortho_scale=3.55
scene.camera=cam;scene.world.color=(.24,.24,.24)
scene.render.engine="BLENDER_EEVEE_NEXT"
scene.render.resolution_x=340;scene.render.resolution_y=340;scene.render.resolution_percentage=100
scene.render.film_transparent=True
scene.render.image_settings.file_format="PNG";scene.render.image_settings.color_mode="RGBA"
scene.view_settings.view_transform="AgX"
scene.render.fps=12
# Procedural stepping cycle. Each frame has authentic 3D joints and lighting.
n=16
for i in range(n):
    a=2*math.pi*i/n
    root.location.z=.045*math.cos(2*a)
    root.rotation_euler.z=.085*math.sin(a)
    torso.rotation_euler.y=.055*math.sin(a)
    head.rotation_euler.y=-.065*math.sin(a)
    head.rotation_euler.z=.065*math.sin(a)
    for j,p in enumerate(arms):
        p.rotation_euler.x=(1 if j==0 else -1)*.33*math.sin(a)
        p.rotation_euler.y=(-1 if j==0 else 1)*-.18
    for j,p in enumerate(legs):
        p.rotation_euler.x=(1 if j==0 else -1)*.33*math.sin(a)
        p.location.z=.65+.09*max(0,math.cos(a+(j*math.pi)))
    scene.render.filepath=str(out/f"patch-{i:02d}.png")
    bpy.ops.render.render(write_still=True)
    print("Rendered",i,flush=True)
