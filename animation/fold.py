"""Render the printable Bitcoin gift voucher folding animation in Blender."""

from pathlib import Path
from math import pi
import os
import shutil
import subprocess
import tempfile

import bpy
from mathutils import Matrix, Vector


ROOT = Path(__file__).resolve().parents[1]
SITE_ASSETS = ROOT / "public" / "giftbitcoin-generator"
ASSET_DIR = SITE_ASSETS if SITE_ASSETS.exists() else ROOT / "assets"
ANIMATION_DIR = ROOT / "scripts" if SITE_ASSETS.exists() else ROOT / "animation"
ART = ASSET_DIR / "bitcoin-demo-qr.png"
SAMPLE_QR = ASSET_DIR / "sample-qr.png"
OUTPUT = ASSET_DIR / "folding-guide.mp4"
BLEND = ANIMATION_DIR / ("gift-voucher-fold.blend" if SITE_ASSETS.exists() else "gift-fold.blend")

SHEET_W = 4.0
SHEET_H = 2.84
HALF_W = SHEET_W / 2
HALF_H = SHEET_H / 2


def material_for_print(name, image):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes = material.node_tree.nodes
    nodes.clear()
    links = material.node_tree.links

    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (600, 80)
    mix = nodes.new("ShaderNodeMixShader")
    mix.location = (380, 80)
    geometry = nodes.new("ShaderNodeNewGeometry")
    geometry.location = (-180, 240)
    printed = nodes.new("ShaderNodeBsdfPrincipled")
    printed.location = (100, 160)
    printed.inputs["Roughness"].default_value = 0.62
    texture = nodes.new("ShaderNodeTexImage")
    texture.location = (-180, 0)
    texture.image = image
    texture.interpolation = "Linear"
    links.new(texture.outputs["Color"], printed.inputs["Base Color"])

    reverse = nodes.new("ShaderNodeBsdfPrincipled")
    reverse.location = (100, -120)
    reverse.inputs["Base Color"].default_value = (0.98, 0.965, 0.91, 1)
    reverse.inputs["Roughness"].default_value = 0.7
    links.new(geometry.outputs["Backfacing"], mix.inputs[0])
    links.new(printed.outputs["BSDF"], mix.inputs[1])
    links.new(reverse.outputs["BSDF"], mix.inputs[2])
    links.new(mix.outputs[0], output.inputs["Surface"])
    return material


def flat_material(name, color, roughness=0.7):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1)
    material.use_nodes = True
    bsdf = material.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    return material


def empty(name, parent=None, location=(0, 0, 0)):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.empty_display_type = "PLAIN_AXES"
    obj.empty_display_size = 0.2
    obj.location = location
    if parent:
        obj.parent = parent
        obj.matrix_parent_inverse = Matrix.Identity(4)
    return obj


def make_panel(name, bounds, material, parent=None):
    x0, x1, y0, y1 = bounds
    vertices = [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)]
    faces = [(0, 1, 2, 3)]
    mesh = bpy.data.meshes.new(f"{name} paper mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()

    uv_layer = mesh.uv_layers.new(name="Whole printed sheet")
    for loop in mesh.loops:
        x, y, _ = vertices[loop.vertex_index]
        uv_layer.data[loop.index].uv = ((x + HALF_W) / SHEET_W, (y + HALF_H) / SHEET_H)

    panel = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(panel)
    panel.data.materials.append(material)
    if parent:
        panel.parent = parent
        panel.matrix_parent_inverse = Matrix.Identity(4)

    paper = panel.modifiers.new("Light paper stock", "SOLIDIFY")
    paper.thickness = 0.009
    paper.offset = 0
    bevel = panel.modifiers.new("Soft cut paper edges", "BEVEL")
    bevel.width = 0.009
    bevel.segments = 2
    return panel


def make_plane(name, width, height, material, parent, location=(0, 0, 0), uv_rect=None):
    cx, cy, cz = location
    x0, x1 = cx - width / 2, cx + width / 2
    y0, y1 = cy - height / 2, cy + height / 2
    verts = [(x0, y0, cz), (x1, y0, cz), (x1, y1, cz), (x0, y1, cz)]
    mesh = bpy.data.meshes.new(f"{name} mesh")
    mesh.from_pydata(verts, [], [(0, 1, 2, 3)])
    mesh.update()
    uv = mesh.uv_layers.new(name="Printed QR")
    if uv_rect:
        u0, v0, u1, v1 = uv_rect
        coords = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        for loop in mesh.loops:
            uv.data[loop.index].uv = coords[loop.vertex_index]
    else:
        for loop in mesh.loops:
            x, y, _ = verts[loop.vertex_index]
            uv.data[loop.index].uv = ((x - x0) / width, (y - y0) / height)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    obj.parent = parent
    obj.matrix_parent_inverse = Matrix.Identity(4)
    return obj


def key_rotation(obj, frame, axis, angle):
    obj.rotation_euler[axis] = angle
    obj.keyframe_insert(data_path="rotation_euler", frame=frame)


def soften_animation(obj):
    # Blender's default keyframe interpolation is eased Bezier.
    return


def aim_at(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()


def main():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.frame_start = 1
    scene.frame_end = 192
    scene.render.image_settings.color_mode = "RGB"
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = "//fold-"
    scene.view_settings.view_transform = "AgX"

    image = bpy.data.images.load(str(ART), check_existing=True)
    image.pack()
    qr_image = bpy.data.images.load(str(SAMPLE_QR), check_existing=True)
    qr_image.pack()
    paper_print = material_for_print("ClavaStack orange-and-white printed voucher", image)
    cream = flat_material("Warm white QR card", (0.99, 0.98, 0.94))
    desk_mat = flat_material("Midnight blue studio tabletop", (0.012, 0.025, 0.043))
    qr_material = material_for_print("Printed sample QR", qr_image)

    # The four print quadrants share one continuous image. Their separate
    # hinges make the paper fold in a clear, realistic two-step sequence.
    root = empty("Voucher hinge root", location=(0, 0, 0.025))
    vertical_hinge = empty("Fold 1 - right panel inward", root)
    horizontal_left = empty("Fold 2 - lower left panel up", root)
    horizontal_right = empty("Fold 3 - lower right panel up", vertical_hinge)

    make_panel("Fixed upper left", (-HALF_W, 0, 0, HALF_H), paper_print, root)
    make_panel("Upper right", (0, HALF_W, 0, HALF_H), paper_print, vertical_hinge)
    make_panel("Lower left", (-HALF_W, 0, -HALF_H, 0), paper_print, horizontal_left)
    make_panel("Lower right", (0, HALF_W, -HALF_H, 0), paper_print, horizontal_right)

    for axis in (0, 1, 2):
        key_rotation(vertical_hinge, 1, axis, 0)
        key_rotation(horizontal_left, 1, axis, 0)
        key_rotation(horizontal_right, 1, axis, 0)
    key_rotation(vertical_hinge, 34, 1, 0)
    key_rotation(vertical_hinge, 64, 1, pi)
    key_rotation(horizontal_left, 76, 0, 0)
    key_rotation(horizontal_left, 106, 0, pi)
    key_rotation(horizontal_right, 118, 0, 0)
    key_rotation(horizontal_right, 148, 0, pi)
    for hinge in (vertical_hinge, horizontal_left, horizontal_right):
        soften_animation(hinge)

    # A QR sample appears on the outside after the folds, marked as a demo so
    # no one mistakes the visual preview for a funded gift.
    reveal = empty("Sample QR revealed on the finished gift", horizontal_right, (HALF_W / 2, -HALF_H / 2, 0.025))
    reveal.scale = (0.001, 0.001, 0.001)
    reveal.keyframe_insert(data_path="scale", frame=1)
    reveal.keyframe_insert(data_path="scale", frame=145)
    reveal.scale = (1, 1, 1)
    reveal.keyframe_insert(data_path="scale", frame=166)
    reveal.keyframe_insert(data_path="scale", frame=192)
    soften_animation(reveal)

    make_plane("Folded gift outer face", 1.96, 1.38, cream, reveal, (0, 0, 0))
    make_plane("Sample QR code", 0.84, 0.84, qr_material, reveal, (0, 0, 0.008))
    ink = flat_material("Ink on sample card", (0.04, 0.08, 0.13), 0.55)
    for name, wording, local_y, text_size in (
        ("Gift card title", "BITCOIN GIFT", -0.49, 0.12),
        ("Sample QR disclaimer", "SAMPLE QR", 0.49, 0.12),
    ):
        text_curve = bpy.data.curves.new(name, "FONT")
        text_curve.body = wording
        text_curve.align_x = "CENTER"
        text_curve.align_y = "CENTER"
        text_curve.size = text_size
        text_curve.extrude = 0.001
        text = bpy.data.objects.new(name, text_curve)
        bpy.context.collection.objects.link(text)
        text.parent = reveal
        text.matrix_parent_inverse = Matrix.Identity(4)
        text.location = (0, local_y, 0.014)
        text.rotation_euler.z = pi
        text.data.materials.append(ink)

    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.085))
    table = bpy.context.object
    table.name = "Dark tabletop"
    table.data.materials.append(desk_mat)

    bpy.ops.object.camera_add(location=(0.2, -1.7, 8.3))
    camera = bpy.context.object
    camera.name = "Voucher product camera"
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 6.25
    camera.data.keyframe_insert(data_path="ortho_scale", frame=1)
    camera.data.ortho_scale = 4.2
    camera.data.keyframe_insert(data_path="ortho_scale", frame=166)
    camera.data.keyframe_insert(data_path="ortho_scale", frame=192)
    target = empty("Camera follows folded gift")
    target.location = (0, 0, 0)
    target.keyframe_insert(data_path="location", frame=1)
    target.location = (-HALF_W / 2, HALF_H / 2, 0.025)
    target.keyframe_insert(data_path="location", frame=166)
    target.keyframe_insert(data_path="location", frame=192)
    tracking = camera.constraints.new(type="TRACK_TO")
    tracking.target = target
    tracking.track_axis = "TRACK_NEGATIVE_Z"
    tracking.up_axis = "UP_Y"
    scene.camera = camera

    bpy.ops.object.light_add(type="AREA", location=(-2.8, -2.3, 5.2))
    key = bpy.context.object
    key.name = "Large soft key light"
    key.data.energy = 760
    key.data.shape = "DISK"
    key.data.size = 5.0
    aim_at(key, (0, 0, 0))

    bpy.ops.object.light_add(type="AREA", location=(3.0, 2.0, 4.0))
    fill = bpy.context.object
    fill.name = "Warm orange edge light"
    fill.data.energy = 420
    fill.data.color = (1.0, 0.55, 0.23)
    fill.data.size = 3.0
    aim_at(fill, (0, 0, 0))

    world = bpy.data.worlds.new("Midnight studio world")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.01, 0.018, 0.03, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35

    scene.render.filepath = "//fold-"
    scene.frame_set(40)
    Path(ROOT / "qa").mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))
    scene.render.filepath = str(ROOT / "qa" / "blender-fold-preview.png")
    bpy.ops.render.render(write_still=True)

    if os.environ.get("FOLD_PREVIEW_ONLY") != "1":
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            raise RuntimeError("ffmpeg is required to encode the Blender render as MP4")
        frame_dir = Path(tempfile.mkdtemp(prefix="clavastack-gift-fold-"))
        try:
            scene.render.resolution_percentage = 75
            scene.render.image_settings.file_format = "PNG"
            scene.render.filepath = str(frame_dir / "fold-")
            bpy.ops.render.render(animation=True)
            subprocess.run(
                [
                    ffmpeg,
                    "-y",
                    "-framerate",
                    str(scene.render.fps),
                    "-i",
                    str(frame_dir / "fold-%04d.png"),
                    "-c:v",
                    "libx264",
                    "-preset",
                    "medium",
                    "-crf",
                    "23",
                    "-pix_fmt",
                    "yuv420p",
                    "-movflags",
                    "+faststart",
                    str(OUTPUT),
                ],
                check=True,
            )
        finally:
            shutil.rmtree(frame_dir, ignore_errors=True)
        print(f"Rendered {OUTPUT}")


if __name__ == "__main__":
    main()
