import bpy, math, os
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parent.parent
assets=root/'assets';frames=root/'qa'/'frames';frames.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE';scene.eevee.taa_render_samples=8
scene.render.resolution_x=720;scene.render.resolution_y=405;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.fps=15;scene.frame_start=1;scene.frame_end=70
scene.view_settings.view_transform='Standard';scene.world.color=(.04,.04,.04)
w=4.2;h=2.988
m=bpy.data.materials.new('Original Gutschein mit Beispiel-QR');m.use_nodes=True
nodes=m.node_tree.nodes;links=m.node_tree.links;nodes.clear()
out=nodes.new('ShaderNodeOutputMaterial');em=nodes.new('ShaderNodeEmission');tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(assets/'bitcoin-demo-qr.png'));tex.image.pack();tex.interpolation='Linear';links.new(tex.outputs['Color'],em.inputs['Color']);links.new(em.outputs[0],out.inputs['Surface'])
def poly(name, points, z=0):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata([(x,y,z) for x,y in points],[],[list(range(len(points)))]);mesh.update()
 uv=mesh.uv_layers.new(name='UVMap')
 for face in mesh.polygons:
  for li in face.loop_indices:
   x,y,_=mesh.vertices[mesh.loops[li].vertex_index].co;uv.data[li].uv=((x+w/2)/w,(y+h/2)/h)
 obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj);obj.data.materials.append(m);return obj
# The horizontal fold makes a double-sided strip. Three diagonal hinges follow the printed guide lines.
left=poly('Left QR panel',[(-2.1,0),(-2.1,1.494),(-.59,1.494)],.02)
center=poly('Center triangle',[(-2.1,0),(-.59,1.494),(.9,0)],.015)
top=poly('Middle triangle',[(-.59,1.494),(-.25,1.494),(.9,0)],.01)
right=poly('Right panel',[(-.25,1.494),(2.1,1.494),(2.1,0),(.9,0)],.005)
# Match the backing pieces to each front piece so the folded strip moves together.
back_left=poly('Back left',[(-2.1,0),(-2.1,-1.494),(-.59,-1.494)],.01)
back_center=poly('Back center',[(-2.1,0),(-.59,-1.494),(.9,0)],.01)
back_top=poly('Back middle',[(-.59,-1.494),(-.25,-1.494),(.9,0)],.01)
back_right=poly('Back right',[(-.25,-1.494),(2.1,-1.494),(2.1,0),(.9,0)],.01)
def smooth(t,a,b):
 v=max(0,min(1,(t-a)/(b-a)));return v*v*(3-2*v)
def turn(p,origin,axis,angle):
 v=p-origin;return origin+v*math.cos(angle)+axis.cross(v)*math.sin(angle)+axis*(axis.dot(v))*(1-math.cos(angle))
def animate(obj, backing, side):
 initial=[v.co.copy() for v in obj.data.vertices];obj.shape_key_add(name='Basis')
 for frame in range(2,151,2):
  shape=obj.shape_key_add(name=f'Fold_{frame:03d}')
  for i,p in enumerate(initial):
   p=p.copy()
   if backing:p=turn(p,Vector((0,0,0)),Vector((1,0,0)),math.pi*smooth(frame,20,54))
   if side=='left':p=turn(p,Vector((-2.1,0,0)),Vector((1.51,1.494,0)).normalized(),math.pi*smooth(frame,68,100))
   if side=='right':p=turn(p,Vector((-.25,1.494,0)),Vector((1.15,-1.494,0)).normalized(),-math.pi*smooth(frame,110,140))
   shape.data[i].co=p
  shape.value=0;shape.keyframe_insert(data_path='value',frame=frame-2);shape.value=1;shape.keyframe_insert(data_path='value',frame=frame)
  if frame<150:shape.value=0;shape.keyframe_insert(data_path='value',frame=frame+2)
for obj,back,side in [(left,False,'left'),(center,False,''),(top,False,''),(right,False,'right'),(back_left,True,'left'),(back_center,True,''),(back_top,True,''),(back_right,True,'right')]:animate(obj,back,side)
# Very dark blue backdrop, with soft shadows from the paper.
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.25));table=bpy.context.object
tm=bpy.data.materials.new('ClavaStack blue');tm.use_nodes=True;bs=tm.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.009,.028,.05,1);bs.inputs['Roughness'].default_value=1;table.data.materials.append(tm)
bpy.ops.object.light_add(type='AREA',location=(0,-1,7));bpy.context.object.data.energy=600;bpy.context.object.data.size=7
bpy.ops.object.camera_add(location=(0,-3.5,8.5));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=5.6;scene.camera=cam
scene.render.filepath=str(frames/'fold-');bpy.ops.wm.save_as_mainfile(filepath=str(root/'animation'/'gift-fold.blend'))
if os.environ.get('GIFT_SAMPLE'):
 for f in [1,54,100,145]:
  scene.frame_set(f);scene.render.filepath=str(root/'qa'/f'fold-v2-{f}.png');bpy.ops.render.render(write_still=True)
else:bpy.ops.render.render(animation=True)
