"""Prepare a self-contained scene that can move with the repository."""
from pathlib import Path
import bpy

def portable(filename):
    scene=bpy.context.scene
    if not all(im.packed_file for im in bpy.data.images if im.source=='FILE'):
        bpy.ops.file.pack_all()
    # Blender serializes whole fixed-length buffers, including bytes after
    # the first NUL. Clear previous directory tails before setting short paths.
    filler='//'+'_'*256
    for image in bpy.data.images:
        if image.source!='FILE':continue
        assert image.packed_file, image.name
        relative='//textures/'+image.name
        image.filepath_raw=filler
        image.filepath_raw=relative
        for asset in image.packed_files:
            asset.filepath=filler
            asset.filepath=relative
    scene.render.filepath=filler
    scene.render.filepath='//rogi-hero.jpg'
    scene.render.use_stamp_filename=False
    scene.camera.data.name='Macro 69 mm'
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type=='FILE_BROWSER' and space.params:
                    space.params.directory=filler.encode()
                    space.params.directory=b'//'
                if space.type=='VIEW_3D':
                    space.overlay.show_overlays=False
                    space.region_3d.view_perspective='CAMERA'
                    space.region_3d.view_camera_zoom=15
                    space.shading.color_type='MATERIAL'
    for ma in bpy.data.materials:
        if ma.node_tree and ma.node_tree.nodes.get('Principled BSDF'):
            ma.diffuse_color=ma.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(filename).resolve()),relative_remap=False,compress=True)
