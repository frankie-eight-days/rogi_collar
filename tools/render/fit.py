"""Use Blender in background with mechanical/rogi-revc.blend as the input file.
Draw the real FreeCAD mesh pair with the original Rev C assembly, in millimetres.
"""
import bpy,math,sys
from mathutils import Vector
from pathlib import Path
D=Path(__file__).resolve().parents[2]/'mechanical'/'revc'
scene=bpy.context.scene
roots=[ob for ob in scene.objects if ob.type=='EMPTY']
assert len(roots)==2
pcb=next(ob for ob in roots if ob.name.startswith('Front'))
for ob in roots:
    if ob!=pcb:
        for child in ob.children:child.hide_render=True
def skin(label,rgb):
    m=bpy.data.materials.new(label)
    m.use_nodes=True
    n=m.node_tree.nodes;links=m.node_tree.links
    bs=n.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*rgb,1.)
    bs.inputs['Roughness'].default_value=.42
    coord=n.new('ShaderNodeTexCoord')
    split=n.new('ShaderNodeSeparateXYZ');links.new(coord.outputs['Object'],split.inputs[0])
    waves=n.new('ShaderNodeMath');waves.operation='MULTIPLY'
    waves.inputs[1].default_value=2*math.pi/.1
    links.new(split.outputs['Z'],waves.inputs[0])
    amp=n.new('ShaderNodeMath');amp.operation='SINE';links.new(waves.outputs[0],amp.inputs[0])
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.18;bump.inputs['Distance'].default_value=.014
    links.new(amp.outputs[0],bump.inputs['Height']);links.new(bump.outputs[0],bs.inputs['Normal'])
    return m
teal=skin('Sea glass prototype',(.026,.228,.206))
ivory=skin('Warm porcelain prototype',(.74,.675,.54))
def printed(k,mat,x,y,z,angle,flip=False):
    bpy.ops.wm.stl_import(filepath=str(D/(k+'.stl')))
    o=bpy.context.object
    assert abs(o.dimensions.x-31.7)<.03
    o.data.materials.append(mat)
    o.rotation_euler=(math.pi if flip else 0,0,math.radians(angle))
    o.location=(x,y,z)
    mod=o.modifiers.new('Print edge','BEVEL')
    mod.width=.043;mod.segments=3
    mod.limit_method='ANGLE';mod.angle_limit=.42
    return o
# A loose pair and a seated board. The cap on the right is shown print-side up.
pcb.location=(0,-1,4.7354);pcb.rotation_euler=(0,0,math.radians(12))
printed('cup',teal,0,-1,0,12)
printed('cup',teal,-34.1,3.4,0,-23)
printed('cap',ivory,34.1,3.4,0,161)
scene.camera.location=(0,-142,171)
scene.camera.rotation_euler=(Vector((0,1.15,2.85))-scene.camera.location).to_track_quat('-Z','Y').to_euler()
scene.camera.data.lens=69
scene.camera.data.dof.use_dof=False
for o in scene.objects:
    if o.type=='LIGHT':
        o.location.x*=1.45
        if 'fill' in o.name.lower():o.data.energy*=.68
        if 'Overhead' in o.name:o.data.energy*=.72
scene.render.resolution_percentage=100
scene.render.resolution_x=2240;scene.render.resolution_y=888
scene.cycles.samples=88
scene.render.filepath=str(D/'enclosure.jpg')
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=95
scene.render.use_stamp=False
if '--preview' in sys.argv:
    scene.render.resolution_percentage=50;scene.cycles.samples=10
    scene.render.filepath=sys.argv[-1]
bpy.ops.render.render(write_still=True)
