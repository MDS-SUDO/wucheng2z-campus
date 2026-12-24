"""Wucheng II. Metres, local east / north / up. Run with Blender 5.3.
With runpy.run_path in an interactive session, build in a separate scene.
The background build also saves the master and exports the Web meshes.
"""
from pathlib import Path
from math import *
from mathutils import Vector
import bpy, json, random
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'assets/models'
TEX = ROOT / 'assets/textures'
LIVE = not bpy.app.background
random.seed(419)
if LIVE:
    scene = bpy.data.scenes.get('Wucheng Campus')
    if scene:
        for ob in list(scene.objects):
            if ob.get('campus_part'):
                bpy.data.objects.remove(ob, do_unlink=True)
    else:
        scene = bpy.data.scenes.new('Wucheng Campus')
    bpy.context.window.scene = scene
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = 'Wucheng Campus'
scene.unit_settings.system = 'METRIC'
materials, collisions, objects = {}, [], []
palette = 'Architectural finishes'
batch = None
def material(key):
    if key in materials:
        return materials[key]
    m = bpy.data.materials.new(key)
    materials[key] = m
    m.use_nodes = True
    nodes = m.node_tree.nodes
    bs = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value = .28 if key in ('blue','glass','atrium','gym','water') else .82
    m.use_backface_culling = key not in ('leaf','flag','mottoL','mottoR')
    if key.startswith("Pane"):
        tint={'PaneClear':(.46,.68,.75,.23),'PaneDoor':(.16,.32,.39,.41),
              'PaneBlue':(.08,.32,.41,.17)}[key]
        m.use_backface_culling=False
        m.diffuse_color=tint
        bs.inputs['Base Color'].default_value=tint
        bs.inputs['Alpha'].default_value=tint[3]
        bs.inputs['Roughness'].default_value=.12
        m.surface_render_method='BLENDED'
        return m
    if key == palette:
        nt = nodes.new('ShaderNodeVertexColor')
        nt.layer_name = 'Finish'
    else:
        path = TEX/'photo'/(key+'.jpg')
        if not path.exists():
            path = TEX/(key+'.png')
        assert path.exists(), path
        nt = nodes.new('ShaderNodeTexImage')
        nt.image = bpy.data.images.load(str(path),check_existing=True)
        if LIVE: nt.image.reload()
        if not m.use_backface_culling:
            m.node_tree.links.new(nt.outputs['Alpha'],bs.inputs['Alpha'])
    nt.location = (-570,300)
    m.node_tree.links.new(nt.outputs['Color'],bs.inputs['Base Color'])
    return m

# Batch disconnected architectural details by building, with shared vertex
# colours for small parts. Each building keeps its own pivot for editing.
def flush():
    if not batch or not faces: return
    mesh = bpy.data.meshes.new(batch)
    coords = np.array(verts,dtype=np.float32)
    center = (coords.min(0)+coords.max(0))*.5
    center[2] = 0
    mesh.from_pydata((coords-center).tolist(),[],faces)
    for key in slots: mesh.materials.append(material(key))
    mesh.polygons.foreach_set('material_index',np.array(indices,dtype=np.int32))
    mesh.uv_layers.new(name='Facade').data.foreach_set('uv',np.array(tex,dtype=np.float32).ravel())
    if palette in slots:
        layer = mesh.color_attributes.new('Finish','BYTE_COLOR','CORNER')
        layer.data.foreach_set('color_srgb',np.asarray(colors,dtype=np.float32).ravel())
        mesh.color_attributes.active_color = layer
    mesh.update()
    ob = bpy.data.objects.new(batch,mesh)
    ob.location = center
    ob['campus_part'] = True
    scene.collection.objects.link(ob)
    objects.append(ob)

def start(name):
    global batch,verts,faces,indices,slots,tex,colors
    flush()
    batch = name
    verts,faces,indices,slots,tex,colors = [],[],[],{},[],[]

def face(mat,points,uv=None):
    n = len(points)
    i = len(verts)
    verts.extend(points)
    faces.append(tuple(range(i,i+n)))
    color = (1,1,1,1)
    if mat.startswith('#'):
        color = tuple(int(mat[k:k+2],16)/255 for k in (1,3,5))+(1.,)
        mat = palette
    indices.append(slots.setdefault(mat,len(slots)))
    colors.extend([color]*n)
    tex.extend(uv if uv is not None else (rectuv() if n==4 else [(0,0)]*n))

def rectuv(u=1,v=1,s=0,t=0):
    return [(s,t),(s+u,t),(s+u,t+v),(s,t+v)]

def hit(x,y,z,w,d,h):
    assert min(w,d,h)>0
    collisions.append([batch,*[round(i,4) for i in (x,z,-y,w,h,d)]])

def box(mat,x,y,z,w,d,h,solid=False):
    if solid: hit(x,y,z,w,d,h)
    a,b,c,e,f,g=x-w/2,x+w/2,y-d/2,y+d/2,z-h/2,z+h/2
    p=[(a,c,f),(b,c,f),(b,e,f),(a,e,f),(a,c,g),(b,c,g),(b,e,g),(a,e,g)]
    scale={'panel':2.4,'brick':4,'tile':3.6,'hedgerow':1.7,'roof_gray':5,'concrete':3}.get(mat)
    for quad,r,s in [((0,1,5,4),w,h),((1,2,6,5),d,h),((2,3,7,6),w,h),
                     ((3,0,4,7),d,h),((4,5,6,7),w,d),((3,2,1,0),w,d)]:
        face(mat,[p[i] for i in quad],rectuv(r/scale,s/scale) if scale else None)

def rod(mat,a,b,r,n=8,r2=None):
    a,b=Vector(a),Vector(b)
    up=(b-a).normalized()
    u=up.orthogonal().normalized()
    v=up.cross(u)
    circle=[u*cos(t*tau/n)+v*sin(t*tau/n) for t in range(n)]
    lo=[a+i*r for i in circle]
    hi=[b+i*(r if r2 is None else r2) for i in circle]
    face(mat,lo[::-1])
    face(mat,hi)
    for i in range(n):
        face(mat,[lo[i-1],lo[i],hi[i],hi[i-1]])

def post(mat,x,y,z,r,h,n=12,r2=None):
    rod(mat,(x,y,z),(x,y,z+h),r,n,r2)

def wall(mat,a,b,z,h,u=1,v=1,s=0,t=0):
    x,y=a
    X,Y=b
    face(mat,[(x,y,z),(X,Y,z),(X,Y,z+h),(x,y,z+h)],rectuv(u,v,s,t))

def front(mat,x,y,z,w,h,u=1,v=1):
    wall(mat,(x-w/2,y),(x+w/2,y),z,h,u,v)

def plane(mat,x,y,z,w,d,scale=4):
    face(mat,[(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),(x+w/2,y+d/2,z),(x-w/2,y+d/2,z)],rectuv(w/scale,d/scale))

def ellipse(mat,center,radii,n=12,m=8):
    x,y,z=center
    a,b,c=radii
    rings=[]
    for j in range(m+1):
        p=pi*(j/m-.5)
        row=[(x+a*cos(t*tau/n)*cos(p),y+b*sin(t*tau/n)*cos(p),z+c*sin(p)) for t in range(n)]
        if j:
            for i in range(n):
                q=[rings[i-1],rings[i],row[i],row[i-1]]
                face(mat,q[1:] if j==1 else q[:3] if j==m else q)
        rings=row

def component(module):
    file=Path(__file__).with_name(module+'.py')
    exec(compile(file.read_text(),str(file),'exec'),globals())

component('axis')
gate()
monument()
main_building()
if not globals().get('PREVIEW'):
    component('landscape')
    component('districts')
    districts()
    component('classroom')
    classroom()
    component('sports')
    sports()
    landscape()
    component("exterior")
    exterior()
flush()
bpy.context.view_layer.update()
if not globals().get("PREVIEW"): bake_furniture_shading()
print('WUCHENG',len(objects),'meshes',len(collisions),'collision boxes',sum(len(o.data.loop_triangles) for o in objects),'triangles')
if LIVE:
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active
            view.clip_end=3000
            view.region_3d.view_location=(0,50,5)
            view.region_3d.view_distance=97
            view.region_3d.view_rotation=Vector((0,1,-.35)).to_track_quat('-Z','Y')
            view.region_3d.view_perspective='PERSP'
else:
    OUT.mkdir(exist_ok=True,parents=True)
    bpy.context.preferences.filepaths.save_version=0
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.clip_end=3000
                space.region_3d.view_location=(0,75,6)
                space.region_3d.view_distance=139
                space.region_3d.view_rotation=Vector((0,1,-.27)).to_track_quat('-Z','Y')
    master=ROOT/'assets/blender/campus_core.blend'
    for image in bpy.data.images:
        if image.filepath:
            image.filepath=bpy.path.relpath(image.filepath,start=str(master.parent))
    bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False)
    bpy.ops.export_scene.gltf(filepath=str(OUT/'campus.glb'),export_format='GLB',
        export_animations=False,export_cameras=False,export_lights=False,export_yup=True,
        export_apply=True,export_image_format='AUTO',export_vertex_color='ACTIVE')
    (ROOT/'data/collisions.json').write_text(json.dumps(collisions,ensure_ascii=False))
