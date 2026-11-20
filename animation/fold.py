"""Render the physically hinged voucher fold, using Blender's Python API.

The reference photographs show the lower half folded behind the upper half,
then the upper-left triangle folded across its diagonal, followed by the whole
left panel folding to the right.  The printed lower half becomes the reverse
of the glued strip; the paper's actual unprinted back is white.
"""
from pathlib import Path
import math, os, shutil, subprocess, tempfile
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SITE = (ROOT / 'public' / 'giftbitcoin-generator').exists()
ASSETS = ROOT / 'public' / 'giftbitcoin-generator' if SITE else ROOT / 'assets'
ANIMATION = ROOT / 'scripts' if SITE else ROOT / 'animation'
QA = ROOT / 'qa' if SITE else ANIMATION / 'previews'
DESIGN = os.environ.get('GIFT_DESIGN', 'christmas')
if DESIGN not in ('christmas', 'bitcoin'):
    raise ValueError('GIFT_DESIGN must be christmas or bitcoin')
OUT = ASSETS / ('folding-guide.mp4' if DESIGN == 'christmas' else 'folding-guide-bitcoin.mp4')
BLEND = ANIMATION / (('gift-voucher-fold.blend' if SITE else 'gift-fold.blend') if DESIGN == 'christmas' else 'gift-bitcoin-fold.blend')
W, H = 3.2, 2.272
L, R, B, T = -W/2, W/2, -H/2, H/2
X = L + H/2
FPS, END = 20, 320

def mat(name, color, roughness=.75):
    m = bpy.data.materials.new(name); m.diffuse_color = (*color, 1); m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value = (*color, 1); p.inputs['Roughness'].default_value = roughness
    return m

def texture_with_qr():
    art = Image.open(ASSETS / ('weihnachten.png' if DESIGN == 'christmas' else 'bitcoin.png')).convert('RGB')
    qr = Image.open(ASSETS / 'sample-qr.png').convert('L')
    bbox = qr.point(lambda n: 255 if n < 210 else 0).getbbox()
    qr = qr.crop(bbox).resize((235, 235), Image.Resampling.NEAREST).convert('RGBA')
    qr = qr.rotate(45, resample=Image.Resampling.NEAREST, expand=True)
    art.paste(qr, (221-qr.width//2, 216-qr.height//2), qr)
    target = ANIMATION / f'voucher-demo-{DESIGN}.png'; art.save(target)
    return target

def paper_material(image):
    m=bpy.data.materials.new('Printed face and white reverse'); m.use_nodes=True
    n=m.node_tree.nodes; n.clear(); links=m.node_tree.links
    out=n.new('ShaderNodeOutputMaterial'); front=n.new('ShaderNodeBsdfPrincipled'); back=n.new('ShaderNodeBsdfPrincipled')
    front.inputs['Roughness'].default_value=.8; back.inputs['Roughness'].default_value=.8
    tex=n.new('ShaderNodeTexImage'); tex.image=image; uv=n.new('ShaderNodeUVMap'); uv.uv_map='front'
    links.new(uv.outputs['UV'],tex.inputs['Vector']); links.new(tex.outputs['Color'],front.inputs['Base Color'])
    backtex=n.new('ShaderNodeTexImage'); backtex.image=image; uvb=n.new('ShaderNodeUVMap'); uvb.uv_map='back'
    links.new(uvb.outputs['UV'],backtex.inputs['Vector'])
    mixed=n.new('ShaderNodeMixRGB'); mixed.blend_type='MIX'; mixed.inputs[1].default_value=(.97,.965,.945,1)
    links.new(backtex.outputs['Color'],mixed.inputs[2]); links.new(mixed.outputs[0],back.inputs['Base Color'])
    # Before the first fold, the sheet has a blank reverse. Once glued, the
    # two printed halves form the two sides of the strip.
    mixed.inputs[0].default_value=0; mixed.inputs[0].keyframe_insert('default_value',frame=1)
    mixed.inputs[0].keyframe_insert('default_value',frame=155)
    mixed.inputs[0].default_value=1; mixed.inputs[0].keyframe_insert('default_value',frame=156)
    geo=n.new('ShaderNodeNewGeometry'); mix=n.new('ShaderNodeMixShader')
    links.new(geo.outputs['Backfacing'],mix.inputs[0]); links.new(front.outputs[0],mix.inputs[1]); links.new(back.outputs[0],mix.inputs[2]); links.new(mix.outputs[0],out.inputs[0])
    return m

def empty(name, parent=None, pos=(0,0,0)):
    o=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(o); o.parent=parent; o.location=pos
    return o

def polygon(name, points, material, parent, pivot=(0,0), front_upper=True):
    # points are sheet coordinates; parent origin is at pivot.
    mesh=bpy.data.meshes.new(name); mesh.from_pydata([(x-pivot[0],y-pivot[1],0) for x,y in points],[],[list(range(len(points)))]); mesh.update()
    for uvname in ('front','back'): mesh.uv_layers.new(name=uvname)
    for loop in mesh.loops:
        x,y=points[loop.vertex_index]
        mesh.uv_layers['front'].data[loop.index].uv=((x-L)/W,(y-B)/H)
        mesh.uv_layers['back'].data[loop.index].uv=((x-L)/W,(-y-B)/H)
    o=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(o); o.parent=parent; o.data.materials.append(material)
    return o

def rot(obj, frame, axis, value):
    obj.rotation_euler[axis]=value; obj.keyframe_insert('rotation_euler',frame=frame)

def visible(obj, until):
    obj.hide_render=False; obj.keyframe_insert('hide_render',frame=1); obj.keyframe_insert('hide_render',frame=until)
    obj.hide_render=True; obj.keyframe_insert('hide_render',frame=until+1)

def main():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene; scene.render.engine='CYCLES'; scene.cycles.samples=32
    try:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='CUDA'; prefs.get_devices()
        for device in prefs.devices: device.use = device.type == 'CUDA'
        if any(device.use for device in prefs.devices): scene.cycles.device='GPU'
    except (RuntimeError, AttributeError):
        pass
    scene.cycles.use_denoising=False; scene.render.resolution_x=960; scene.render.resolution_y=540; scene.render.resolution_percentage=100
    scene.render.fps=FPS; scene.frame_start=1; scene.frame_end=END; scene.render.image_settings.file_format='PNG'
    scene.view_settings.view_transform='AgX'
    img=bpy.data.images.load(str(texture_with_qr())); img.pack()
    paper=paper_material(img); white=mat('White paper',(.97,.965,.945)); orange=mat('Glue stick orange',(0.95,.37,.055),.35); cap=mat('Glue stick white',(.95,.95,.92),.35)
    surface=mat('Warm matte surface',(.79,.81,.79)); dark=mat('Glue label',(.07,.18,.25))
    root=empty('Sheet turn over',pos=(0,0,.035))
    # Triangle hinge follows the actual diagonal from lower-left to the top of
    # the left panel, matching the fold in the supplied photographs.
    left=empty('Left panel fold to right',root,(X,0,.009))
    diagonal=empty('QR triangle fold across diagonal',left,(L-X,0,.006))
    triangle=polygon('QR triangle',[(L,0),(X,T),(L,T)],paper,diagonal,(L,0))
    base=polygon('Left lower triangle',[(L,0),(X,0),(X,T)],paper,left,(X,0))
    right=polygon('Voucher front',[(X,0),(R,0),(R,T),(X,T)],paper,root)
    lower=empty('Lower half folds behind',root,(0,0,-.006))
    lower_sheet=polygon('Lower half',[(L,B),(R,B),(R,0),(L,0)],paper,lower)
    visible(lower_sheet,155)
    for frame,angle in [(1,0),(18,0),(38,math.pi),(104,math.pi),(124,2*math.pi),(END,2*math.pi)]: rot(root,frame,0,angle)
    # Lift the paper while a fold is in motion so it cannot pass through the table.
    for frame, z in [(1,.035),(18,.035),(28,1.22),(38,.035),(104,.035),(114,1.22),(124,.035),(129,.035),(142,1.22),(155,.05),(175,.05),(190,.9),(205,.06),(227,.06),(242,1.25),(257,.06),(END,.06)]:
        root.location.z=z; root.keyframe_insert('location',frame=frame)
    for frame,angle in [(1,0),(129,0),(155,math.pi),(END,math.pi)]: rot(lower,frame,0,angle)
    diagonal.rotation_mode='AXIS_ANGLE'; axis=Vector((1,1,0)).normalized()
    for frame,angle in [(1,0),(175,0),(205,math.pi),(END,math.pi)]:
        diagonal.rotation_axis_angle=(angle,*axis); diagonal.keyframe_insert('rotation_axis_angle',frame=frame)
    for frame,angle in [(1,0),(227,0),(257,math.pi),(END,math.pi)]: rot(left,frame,1,angle)

    # Glue stick, upright, touches the white reverse and makes visible strokes.
    stick=empty('Glue stick'); stick.rotation_euler[1]=math.radians(48)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.12, depth=.42); body=bpy.context.object; body.name='Orange glue stick'; body.parent=stick; body.location=(0,0,.21); body.data.materials.append(orange)
    bevel=body.modifiers.new('Rounded edges','BEVEL'); bevel.width=.025; bevel.segments=3
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.105, depth=.04); tip=bpy.context.object; tip.parent=stick; tip.location=(0,0,.02); tip.data.materials.append(cap)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.121, depth=.08); band=bpy.context.object; band.parent=stick; band.location=(0,0,.23); band.data.materials.append(dark)
    for f, loc in [(1,(2.6,0,.08)),(45,(2.6,0,.08)),(53,(-1.0,.35,.08)),(62,(.9,.35,.08)),(70,(-1.0,.65,.08)),(78,(.9,.65,.08)),(86,(-1.0,.92,.08)),(94,(.9,.92,.08)),(104,(2.6,0,.08)),(END,(2.6,0,.08))]:
        stick.location=loc; stick.keyframe_insert('location',frame=f)

    bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-.13)); bpy.context.object.data.materials.append(surface)
    bpy.ops.object.camera_add(location=(0,0,8)); camera=bpy.context.object; camera.data.type='ORTHO'; camera.data.ortho_scale=4.15; scene.camera=camera
    # Frame the sheet first; then move in on the strip and final folded card.
    for f,loc,scale in [(1,(0,0,8),4.15),(155,(0,0,8),4.15),(175,(0,.55,8),4.15),(227,(0,.55,8),4.15),(257,(.52,.55,8),2.95),(320,(.52,.55,8),2.95)]:
        camera.location=loc; camera.keyframe_insert('location',frame=f); camera.data.ortho_scale=scale; camera.data.keyframe_insert('ortho_scale',frame=f)
    for loc,energy,size in [((-3,-2,5),650,5),((3,2,4),300,4)]:
        bpy.ops.object.light_add(type='AREA',location=loc); light=bpy.context.object; light.data.energy=energy; light.data.size=size; light.rotation_euler=(Vector((0,0,0))-light.location).to_track_quat('-Z','Y').to_euler()
    scene.world.color=(.35,.35,.35)
    for obj in bpy.data.objects:
        if obj.animation_data and obj.animation_data.action:
            for fc in obj.animation_data.action.fcurves:
                for k in fc.keyframe_points: k.interpolation='BEZIER' if fc.data_path != 'hide_render' else 'CONSTANT'
    scene.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))
    QA.mkdir(parents=True,exist_ok=True)
    if os.getenv('FOLD_PREVIEW_ONLY')=='1':
        for f in [1,38,75,124,155,175,190,205,227,242,257,300]:
            scene.frame_set(f); scene.render.filepath=str(QA / f'new-fold-{f:03}.png'); bpy.ops.render.render(write_still=True)
        return
    ffmpeg=shutil.which('ffmpeg')
    if not ffmpeg: raise RuntimeError('FFmpeg is required')
    with tempfile.TemporaryDirectory(prefix='gift-blender-') as temp:
        scene.render.filepath=str(Path(temp)/'frame-'); bpy.ops.render.render(animation=True)
        subprocess.run([ffmpeg,'-y','-loglevel','error','-framerate',str(FPS),'-i',str(Path(temp)/'frame-%04d.png'),'-c:v','libx264','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',str(OUT)],check=True)

if __name__=='__main__': main()
