"""Blender rendering of the exact FreeCAD exports, with exploded offsets."""
import bpy, json, math, os
from pathlib import Path
from mathutils import Vector
base=Path(__file__).resolve().parent
source=Path(os.environ['ROGI_MESH_DIR'])
info=json.loads((base/'fit.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=36
sc.cycles.use_denoising=True
sc.cycles.max_bounces=5
sc.render.resolution_x=1160
sc.render.resolution_y=1490
sc.render.resolution_percentage=100
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Studio')
sc.world.use_nodes=True
bg=sc.world.node_tree.nodes.get("Background")
bg.inputs[0].default_value=(.89,.94,1,1)
bg.inputs[1].default_value=.48
def rgb(hex):
    return tuple((int(hex[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def material(name,color,rough=.35,metal=.05):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    b=mat.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=rgb(color)
    b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal
    return mat
def aim(obj,at):
    obj.rotation_euler=(Vector(at)-obj.location).to_track_quat('-Z','Y').to_euler()
def softbox(pos,power,size):
    bpy.ops.object.light_add(type='AREA',location=pos)
    light=bpy.context.object
    light.data.shape='DISK'
    light.data.energy=power
    light.data.size=size
    aim(light,(0,0,20))
softbox((-34,-24,58),29500,44)
softbox((45,-20,34),13800,38)
softbox((-20,35,47),32500,26)
softbox((0,-34,12),5200,22)
objlist={}
for k,c in info['colors'].items():
    if k in ('Relief',):continue
    bpy.ops.wm.stl_import(filepath=str(source/(k+'.stl')))
    obj=bpy.context.object
    obj.name=k
    objlist[k]=obj
    obj.location.z={'Cup':0,'Lid':42.0,'Cell':26.5,'Exit1':26.5,'Exit2':26.5}.get(k,13.0)
    c={'Cell':'E6A64A','SubGHz':'DB795F','PCB':'1B796F','Lid':'C8D6D9','Cup':'B0C2C9','Radio':'192E39','Contact1':'E6B45C','Contact2':'E6B45C'}.get(k,c)
    metal=.60 if k in ('Cell','GNSS','Contact1','Contact2','Clock','Mic','Prog') else .04
    obj.data.materials.append(material(k,c,.31 if metal>.5 else .46,metal))
    if k not in ('GPSwindow','SubGHz','Prog','Cup','Lid','PCB'):
        bevel=obj.modifiers.new('Small edge highlights','BEVEL')
        bevel.width=0.11 if k in ('Cell','Lid','Cup') else 0.055
        bevel.segments=4
        bevel.limit_method='ANGLE'
        bevel.angle_limit=.40
        bevel.harden_normals=True
        obj.modifiers.new('Flat surfaces','WEIGHTED_NORMAL')
bpy.ops.object.camera_add(location=(37,-84,67))
cam=bpy.context.object
cam.data.type='ORTHO'
cam.data.ortho_scale=62
aim(cam,(0,0,24.55))
sc.camera=cam
sc.render.filepath=str(base/'exploded.png')
bpy.ops.render.render(write_still=True)
