"""Build and render the corrected, tutorial-matched Bitcoin voucher fold."""

from pathlib import Path
import math
import os
import shutil
import subprocess
import tempfile

import bpy
from mathutils import Matrix, Vector


ROOT = Path(__file__).resolve().parents[1]
SITE_ASSETS = ROOT / "public" / "giftbitcoin-generator"
ASSETS = SITE_ASSETS if SITE_ASSETS.exists() else ROOT / "assets"
ANIMATION_DIR = ROOT / "scripts" if SITE_ASSETS.exists() else ROOT / "animation"
PREVIEW_DIR = ROOT / "qa" if SITE_ASSETS.exists() else ANIMATION_DIR / "previews"
ART = ASSETS / "weihnachten.png"
QR = ASSETS / "sample-qr.png"
FINAL_FACE = ASSETS / "folded-card-face.png"
OUTPUT = ASSETS / "folding-guide.mp4"
BLEND = ANIMATION_DIR / ("gift-voucher-fold.blend" if SITE_ASSETS.exists() else "gift-fold.blend")

SHEET_W = 3.2
SHEET_H = 2.272
HALF_W = SHEET_W / 2
HALF_H = SHEET_H / 2
PAPER_Z = 0.045
FPS = 24
END_FRAME = 240


def flat_material(name, color, roughness=0.72, metallic=0.0):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1)
    material.use_nodes = True
    principled = material.node_tree.nodes.get("Principled BSDF")
    principled.inputs["Base Color"].default_value = (*color, 1)
    principled.inputs["Roughness"].default_value = roughness
    principled.inputs["Metallic"].default_value = metallic
    return material


def image_material(name, image, back_image=None, roughness=0.68):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes = material.node_tree.nodes
    nodes.clear()
    links = material.node_tree.links
    output = nodes.new("ShaderNodeOutputMaterial")
    front = nodes.new("ShaderNodeBsdfPrincipled")
    back = nodes.new("ShaderNodeBsdfPrincipled")
    front.inputs["Roughness"].default_value = roughness
    back.inputs["Roughness"].default_value = roughness
    front_tex = nodes.new("ShaderNodeTexImage")
    front_tex.image = image
    front_tex.interpolation = "Linear"
    links.new(front_tex.outputs["Color"], front.inputs["Base Color"])
    if back_image:
        back_tex = nodes.new("ShaderNodeTexImage")
        back_tex.image = back_image
        back_tex.interpolation = "Linear"
        links.new(back_tex.outputs["Color"], back.inputs["Base Color"])
    else:
        back.inputs["Base Color"].default_value = (0.985, 0.974, 0.94, 1)
    geometry = nodes.new("ShaderNodeNewGeometry")
    mix = nodes.new("ShaderNodeMixShader")
    links.new(geometry.outputs["Backfacing"], mix.inputs[0])
    links.new(front.outputs["BSDF"], mix.inputs[1])
    links.new(back.outputs["BSDF"], mix.inputs[2])
    links.new(mix.outputs[0], output.inputs["Surface"])
    return material


def empty(name, location=(0, 0, 0), parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.empty_display_type = "PLAIN_AXES"
    obj.empty_display_size = 0.16
    obj.location = location
    if parent:
        obj.parent = parent
        obj.matrix_parent_inverse = Matrix.Identity(4)
    return obj


def make_quad(name, bounds, material, parent=None, uv_bounds=None, z=0):
    x0, x1, y0, y1 = bounds
    vertices = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    mesh = bpy.data.meshes.new(f"{name} mesh")
    mesh.from_pydata(vertices, [], [(0, 1, 2, 3)])
    mesh.update()
    uv_layer = mesh.uv_layers.new(name="Voucher artwork")
    if uv_bounds:
        u0, v0, u1, v1 = uv_bounds
        coords = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    else:
        coords = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for loop in mesh.loops:
        uv_layer.data[loop.index].uv = coords[loop.vertex_index]
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    if parent:
        obj.parent = parent
        obj.matrix_parent_inverse = Matrix.Identity(4)
    solid = obj.modifiers.new("Paper edge", "SOLIDIFY")
    solid.thickness = 0.008
    solid.offset = 0
    bevel = obj.modifiers.new("Soft paper edge", "BEVEL")
    bevel.width = 0.006
    bevel.segments = 2
    return obj


def make_triangle(name, points, material, hinge, z=0.018):
    pivot = Vector(points[0])
    verts = [(point[0] - pivot.x, point[1] - pivot.y, z) for point in points]
    mesh = bpy.data.meshes.new(f"{name} mesh")
    mesh.from_pydata(verts, [], [(0, 1, 2)])
    mesh.update()
    uv = mesh.uv_layers.new(name="Folded print")
    for loop in mesh.loops:
        vx, vy = points[loop.vertex_index]
        uv.data[loop.index].uv = ((vx + HALF_W) / SHEET_W, (vy + HALF_H) / SHEET_H)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    obj.parent = hinge
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.location = (0, 0, 0)
    solid = obj.modifiers.new("Folded corner thickness", "SOLIDIFY")
    solid.thickness = 0.01
    return obj


def make_qr_sticker(image, material, parent):
    cx, cy, size = -1.245, 0.798, 0.48
    corners = []
    for dx, dy in [(-size / 2, -size / 2), (size / 2, -size / 2), (size / 2, size / 2), (-size / 2, size / 2)]:
        angle = math.pi / 4
        corners.append((cx + dx * math.cos(angle) - dy * math.sin(angle), cy + dx * math.sin(angle) + dy * math.cos(angle), 0))
    mesh = bpy.data.meshes.new("Sample QR sticker mesh")
    mesh.from_pydata(corners, [], [(0, 1, 2, 3)])
    mesh.update()
    layer = mesh.uv_layers.new(name="QR code")
    for loop in mesh.loops:
        layer.data[loop.index].uv = [(0, 0), (1, 0), (1, 1), (0, 1)][loop.vertex_index]
    sticker = bpy.data.objects.new("Printed sample QR code", mesh)
    bpy.context.collection.objects.link(sticker)
    sticker.data.materials.append(material)
    sticker.parent = parent
    sticker.matrix_parent_inverse = Matrix.Identity(4)
    return sticker


def key_rotation(obj, frame, axis, angle):
    obj.rotation_euler[axis] = angle
    obj.keyframe_insert(data_path="rotation_euler", frame=frame)


def key_scale(obj, frame, scale):
    obj.scale = scale
    obj.keyframe_insert(data_path="scale", frame=frame)


def animate_mesh_fold(obj, frame_start, frame_end, axis):
    axis = Vector(axis).normalized()
    obj.rotation_mode = "AXIS_ANGLE"
    obj.rotation_axis_angle = (0, axis.x, axis.y, axis.z)
    obj.keyframe_insert(data_path="rotation_axis_angle", frame=frame_start)
    obj.rotation_axis_angle = (math.pi, axis.x, axis.y, axis.z)
    obj.keyframe_insert(data_path="rotation_axis_angle", frame=frame_end)


def aim_at(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()


def make_glue_stick(yellow, white, orange):
    root = empty("Yellow glue stick", (2.6, 0.6, 0.23))
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.085, depth=0.59, location=(0, 0, 0))
    body = bpy.context.object
    body.name = "Glue stick yellow barrel"
    body.data.materials.append(yellow)
    body.parent = root
    body.matrix_parent_inverse = Matrix.Identity(4)
    body.location = (0, 0, 0)
    body.rotation_euler = (0, math.pi / 2, 0)
    bevel = body.modifiers.new("Rounded glue stick ends", "BEVEL")
    bevel.width = 0.035
    bevel.segments = 4

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.088, depth=0.11, location=(0, 0, 0))
    cap = bpy.context.object
    cap.name = "Glue stick white cap"
    cap.data.materials.append(white)
    cap.parent = root
    cap.matrix_parent_inverse = Matrix.Identity(4)
    cap.location = (-0.32, 0, 0)
    cap.rotation_euler = (0, math.pi / 2, 0)
    bevel = cap.modifiers.new("Cap edge", "BEVEL")
    bevel.width = 0.025
    bevel.segments = 3

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.068, depth=0.08, location=(0, 0, 0))
    tip = bpy.context.object
    tip.name = "Glue stick applicator"
    tip.data.materials.append(white)
    tip.parent = root
    tip.matrix_parent_inverse = Matrix.Identity(4)
    tip.location = (0.31, 0, -0.005)
    tip.rotation_euler = (0, math.pi / 2, 0)
    band = flat_material("Glue stick orange label", (0.95, 0.42, 0.04), 0.45)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.087, depth=0.1, location=(0, 0, 0))
    label = bpy.context.object
    label.name = "Glue stick label band"
    label.data.materials.append(band)
    label.parent = root
    label.matrix_parent_inverse = Matrix.Identity(4)
    label.location = (-0.14, 0, 0)
    label.rotation_euler = (0, math.pi / 2, 0)

    root.rotation_euler.z = 0.12
    for frame, location in [
        (1, (2.6, 0.6, 0.23)),
        (63, (2.6, 0.6, 0.23)),
        (70, (0.52, 0.18, 0.205)),
        (82, (1.28, 0.18, 0.205)),
        (88, (1.24, -0.48, 0.205)),
        (100, (0.48, -0.48, 0.205)),
        (107, (2.5, 0.6, 0.23)),
        (END_FRAME, (2.5, 0.6, 0.23)),
    ]:
        root.location = location
        root.keyframe_insert(data_path="location", frame=frame)
    return root


def make_tape(roll_mat, strip_mat):
    root = empty("Optional transparent tape roll", (2.35, -0.48, 0.18))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.2, minor_radius=0.055, major_segments=48, minor_segments=16, location=(0, 0, 0))
    roll = bpy.context.object
    roll.name = "Clear tape roll"
    roll.data.materials.append(roll_mat)
    roll.parent = root
    roll.matrix_parent_inverse = Matrix.Identity(4)
    roll.location = (0, 0, 0)

    tape = make_quad("Optional clear tape strip", (-0.11, 0.58, -0.065, 0.065), strip_mat, root, z=0.025)
    tape.location = (0.18, 0, 0.045)
    for frame, location in [(1, (2.35, -0.48, 0.18)), (179, (2.35, -0.48, 0.18)), (189, (1.1, -0.05, 0.2)), (206, (1.1, -0.05, 0.2)), (END_FRAME, (2.35, -0.48, 0.18))]:
        root.location = location
        root.keyframe_insert(data_path="location", frame=frame)
    root.rotation_euler.z = 0
    root.keyframe_insert(data_path="rotation_euler", frame=1)
    root.rotation_euler.z = math.pi * 2
    root.keyframe_insert(data_path="rotation_euler", frame=189)
    root.rotation_euler.z = math.pi * 2
    root.keyframe_insert(data_path="rotation_euler", frame=206)
    return root, tape


def create_wood_material():
    material = bpy.data.materials.new("Warm oak tabletop")
    material.use_nodes = True
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.74
    texcoord = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeVectorMath")
    mapping.operation = "MULTIPLY"
    mapping.inputs[1].default_value = (1.5, 48.0, 1.0)
    links.new(texcoord.outputs["Generated"], mapping.inputs[0])
    wave = nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 3.2
    wave.inputs["Distortion"].default_value = 0.55
    wave.inputs["Detail"].default_value = 1.4
    links.new(mapping.outputs["Vector"], wave.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.18
    ramp.color_ramp.elements[0].color = (0.34, 0.19, 0.095, 1)
    ramp.color_ramp.elements[1].position = 0.82
    ramp.color_ramp.elements[1].color = (0.55, 0.36, 0.21, 1)
    links.new(wave.outputs["Color"], ramp.inputs[0])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 130
    noise.inputs["Detail"].default_value = 2
    links.new(texcoord.outputs["Generated"], noise.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.025
    bump.inputs["Distance"].default_value = 0.008
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return material


def main():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 32
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 75
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = END_FRAME
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.render.filepath = "//gift-fold-"
    scene.view_settings.view_transform = "AgX"

    artwork = bpy.data.images.load(str(ART), check_existing=True)
    sample_qr = bpy.data.images.load(str(QR), check_existing=True)
    final_face = bpy.data.images.load(str(FINAL_FACE), check_existing=True)
    for image in (artwork, sample_qr, final_face):
        image.pack()
    paper = image_material("Christmas voucher print with plain paper reverse", artwork)
    qr = image_material("Scannable sample QR on both sides of the QR flap", sample_qr, sample_qr, 0.54)
    final_mat = image_material("Finished voucher from the reference photo", final_face, None, 0.78)
    plain_paper = flat_material("Unprinted paper reverse", (0.985, 0.972, 0.93), 0.77)
    navy = flat_material("Deep ClavaStack blue fold", (0.08, 0.19, 0.34), 0.74)
    glue_yellow = flat_material("Glue stick yellow", (1.0, 0.64, 0.02), 0.38)
    glue_white = flat_material("Glue stick white plastic", (0.95, 0.92, 0.82), 0.34)
    tape_roll_mat = flat_material("Transparent tape roll edge", (0.76, 0.84, 0.86), 0.2, 0.05)
    tape_strip_mat = flat_material("Thin clear tape strip", (0.82, 0.91, 0.91), 0.22)
    try:
        tape_strip_mat.surface_render_method = "DITHERED"
        tape_strip_mat.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = 0.44
        tape_roll_mat.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = 0.76
        tape_roll_mat.surface_render_method = "DITHERED"
    except (AttributeError, KeyError):
        pass

    # First crease runs vertically through the exact middle: the left half
    # folds over the right half. Its blank reverse is the surface for glue.
    root = empty("Voucher sheet", (0, 0, PAPER_Z))
    center_fold = empty("Fold 1 - vertical lengthwise center", (0, 0, 0), root)
    qr_end = empty("Fold 3 - QR end folds downward", (0, 0, 0), center_fold)
    right_panel = make_quad("Unfolded right half", (0, HALF_W, -HALF_H, HALF_H), paper, root,
                            (0.5, 0, 1, 1), z=0)
    make_quad("Lower left half", (-HALF_W, 0, -HALF_H, 0), paper, center_fold,
              (0, 0, 0.5, 0.5), z=0)
    make_quad("QR end left half", (-HALF_W, 0, 0, HALF_H), paper, qr_end,
              (0, 0.5, 0.5, 1), z=0)
    back_bottom = make_quad("White reverse - lower panel", (-HALF_W, 0, -HALF_H, 0), plain_paper, center_fold, z=0.015)
    back_top = make_quad("White reverse - QR end", (-HALF_W, 0, 0, HALF_H), plain_paper, qr_end, z=0.015)
    qr_sticker = make_qr_sticker(sample_qr, qr, qr_end)
    back_bottom.location.z = -0.03
    back_top.location.z = -0.03
    for frame, local_z in [(1, 0.004), (23, 0.004), (57, -0.055), (112, -0.055), (143, 0.055), (END_FRAME, 0.055)]:
        qr_sticker.location.z = local_z
        qr_sticker.keyframe_insert(data_path="location", frame=frame)
    for frame, local_z in [(1, -0.03), (54, -0.03), (112, -0.03), (143, 0.03), (END_FRAME, 0.03)]:
        back_top.location.z = local_z
        back_top.keyframe_insert(data_path="location", frame=frame)
    for back_panel in (back_bottom, back_top):
        key_scale(back_panel, 1, (0.001, 0.001, 0.001))
        key_scale(back_panel, 54, (0.001, 0.001, 0.001))
        key_scale(back_panel, 61, (1, 1, 1))
        key_scale(back_panel, 209, (1, 1, 1))

    for frame, angle in [(1, 0), (23, 0), (57, math.pi), (115, math.pi), (END_FRAME, math.pi)]:
        key_rotation(center_fold, frame, 1, angle)
    for frame, local_z in [(1, 0), (54, 0), (60, 0.024), (END_FRAME, 0.024)]:
        center_fold.location.z = local_z
        center_fold.keyframe_insert(data_path="location", frame=frame)
    for frame, local_z in [(1, 0), (58, 0), (64, -0.022), (END_FRAME, -0.022)]:
        qr_end.location.z = local_z
        qr_end.keyframe_insert(data_path="location", frame=frame)
    for frame, angle in [(1, 0), (112, 0), (143, math.pi), (END_FRAME, math.pi)]:
        key_rotation(qr_end, frame, 0, angle)

    # QR corner: fold the printed corner down along the template's diagonal.
    corner_pivot = (-1.28, 0.38, 0)
    qr_corner = empty("Fold 4 - QR corner folds down", corner_pivot, qr_end)
    qr_corner_points = [(-1.28, 0.38), (-0.48, 1.10), (-1.28, 1.10)]
    qr_corner_flap = make_triangle("QR corner flap", qr_corner_points, paper, qr_corner, z=0.026)
    animate_mesh_fold(qr_corner, 144, 165, (0.80, 0.72, 0))
    qr_corner.keyframe_insert(data_path="rotation_axis_angle", frame=215)
    qr_corner_flap.hide_render = True
    qr_corner_flap.keyframe_insert(data_path="hide_render", frame=1)
    qr_corner_flap.keyframe_insert(data_path="hide_render", frame=143)
    qr_corner_flap.hide_render = False
    qr_corner_flap.keyframe_insert(data_path="hide_render", frame=144)
    qr_corner_flap.keyframe_insert(data_path="hide_render", frame=215)

    # The center triangle is folded toward the right and pressed into place.
    middle_pivot = (-0.52, 0.08, 0)
    middle_corner = empty("Fold 5 - middle corner folds to the right", middle_pivot, qr_end)
    middle_points = [(-0.52, 0.08), (-0.52, 0.62), (0.14, 0.35)]
    middle_flap = make_triangle("Middle corner flap", middle_points, navy, middle_corner, z=-0.05)
    animate_mesh_fold(middle_corner, 166, 186, (0, 1, 0))
    middle_corner.keyframe_insert(data_path="rotation_axis_angle", frame=215)
    middle_flap.hide_render = True
    middle_flap.keyframe_insert(data_path="hide_render", frame=1)
    middle_flap.keyframe_insert(data_path="hide_render", frame=165)
    middle_flap.hide_render = False
    middle_flap.keyframe_insert(data_path="hide_render", frame=166)
    middle_flap.keyframe_insert(data_path="hide_render", frame=215)

    # A glue stick visibly sweeps across the blank reverse before the QR end folds.
    glue_root = make_glue_stick(glue_yellow, glue_white, navy)

    # The optional transparent tape is applied across the closed center seam.
    tape_root, tape_strip = make_tape(tape_roll_mat, tape_strip_mat)
    key_scale(tape_strip, 1, (0.001, 1, 1))
    key_scale(tape_strip, 188, (0.001, 1, 1))
    key_scale(tape_strip, 197, (1, 1, 1))
    key_scale(tape_strip, 207, (1, 1, 1))
    key_scale(tape_strip, 208, (0.001, 1, 1))

    # Match the requested final appearance to the real folded voucher photo.
    card_width, card_height = 1.6, 0.91
    final_card = make_quad("Finished folded voucher photo", (-card_width / 2, card_width / 2, -card_height / 2, card_height / 2), final_mat, root, z=0.085)
    final_card.location = (HALF_W / 2, -HALF_H / 2, 0.085)
    final_card.hide_render = True
    final_card.keyframe_insert(data_path="hide_render", frame=1)
    final_card.keyframe_insert(data_path="hide_render", frame=200)
    final_card.hide_render = False
    final_card.keyframe_insert(data_path="hide_render", frame=207)
    for frame in (1, 198):
        key_scale(final_card, frame, (0.001, 0.001, 0.001))
    for frame in (210, END_FRAME):
        key_scale(final_card, frame, (1, 1, 1))

    right_panel.hide_render = False
    right_panel.keyframe_insert(data_path="hide_render", frame=1)
    right_panel.keyframe_insert(data_path="hide_render", frame=59)
    right_panel.hide_render = True
    right_panel.keyframe_insert(data_path="hide_render", frame=60)
    for back_panel in (back_bottom, back_top):
        back_panel.keyframe_insert(data_path="hide_render", frame=1)
        back_panel.keyframe_insert(data_path="hide_render", frame=209)
        back_panel.hide_render = True
        back_panel.keyframe_insert(data_path="hide_render", frame=210)
    for obj in (center_fold, glue_root, tape_root):
        obj.scale = (1, 1, 1)
        obj.keyframe_insert(data_path="scale", frame=1)
        obj.keyframe_insert(data_path="scale", frame=209)
        obj.scale = (0.001, 0.001, 0.001)
        obj.keyframe_insert(data_path="scale", frame=210)

    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.09))
    table = bpy.context.object
    table.name = "Warm wooden tabletop"
    table.data.materials.append(create_wood_material())

    bpy.ops.object.camera_add(location=(0.0, -1.68, 7.4))
    camera = bpy.context.object
    camera.name = "Top-down folding tutorial camera"
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 4.45
    camera.rotation_euler = (0, 0, 0)
    camera.location = (0, 0, 7.4)
    camera.keyframe_insert(data_path="location", frame=1)
    camera.keyframe_insert(data_path="location", frame=23)
    camera.location = (HALF_W / 2, 0, 7.4)
    camera.keyframe_insert(data_path="location", frame=60)
    camera.keyframe_insert(data_path="location", frame=115)
    camera.location = (HALF_W / 2, -HALF_H / 2, 7.4)
    camera.keyframe_insert(data_path="location", frame=150)
    camera.keyframe_insert(data_path="location", frame=198)
    camera.keyframe_insert(data_path="location", frame=216)
    camera.keyframe_insert(data_path="location", frame=END_FRAME)
    camera.data.keyframe_insert(data_path="ortho_scale", frame=1)
    camera.data.ortho_scale = 3.4
    camera.data.keyframe_insert(data_path="ortho_scale", frame=216)
    camera.data.keyframe_insert(data_path="ortho_scale", frame=END_FRAME)
    scene.camera = camera

    bpy.ops.object.light_add(type="AREA", location=(-2.8, -2.3, 5.5))
    key = bpy.context.object
    key.name = "Soft warm key light"
    key.data.energy = 680
    key.data.shape = "DISK"
    key.data.size = 4.8
    aim_at(key, (0, 0, 0))
    bpy.ops.object.light_add(type="AREA", location=(2.5, 2.4, 4.2))
    fill = bpy.context.object
    fill.name = "Soft daylight fill"
    fill.data.energy = 340
    fill.data.size = 3.7
    fill.data.color = (1.0, 0.78, 0.53)
    aim_at(fill, (0, 0, 0))

    world = bpy.data.worlds.new("Warm studio world")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.31, 0.24, 0.17, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.28

    scene.render.filepath = "//gift-fold-"
    bpy.context.view_layer.objects.active = None
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))

    preview_frames = [12, 42, 81, 135, 157, 178, 196, 228]
    if os.environ.get("FOLD_PREVIEW_ONLY") == "1":
        PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
        for frame in preview_frames:
            scene.frame_set(frame)
            scene.render.filepath = str(PREVIEW_DIR / f"fold-preview-{frame:03d}.png")
            bpy.ops.render.render(write_still=True)
        print("Rendered fold sequence review frames")
        return

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is required to encode the Blender render as MP4")
    frame_dir = Path(tempfile.mkdtemp(prefix="clavastack-gift-fold-"))
    try:
        scene.render.filepath = str(frame_dir / "fold-")
        bpy.ops.render.render(animation=True)
        subprocess.run(
            [ffmpeg, "-y", "-framerate", str(FPS), "-i", str(frame_dir / "fold-%04d.png"),
             "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p",
             "-movflags", "+faststart", str(OUTPUT)],
            check=True,
        )
    finally:
        shutil.rmtree(frame_dir, ignore_errors=True)
    print(f"Rendered corrected folding animation: {OUTPUT}")


if __name__ == "__main__":
    main()
