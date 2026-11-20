"""Render the finished Blender voucher with a transparent background."""
from pathlib import Path
import os
import bpy
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SITE = (ROOT / 'public' / 'giftbitcoin-generator').is_dir()
ANIMATION = ROOT / 'scripts' if SITE else ROOT / 'animation'
ASSETS = ROOT / 'public' / 'giftbitcoin-generator' if SITE else ROOT / 'assets'
design = os.environ.get('GIFT_DESIGN', 'christmas')
if design not in ('christmas', 'bitcoin'):
    raise ValueError('GIFT_DESIGN must be christmas or bitcoin')
blend = ANIMATION / (('gift-voucher-fold.blend' if SITE else 'gift-fold.blend') if design == 'christmas' else 'gift-bitcoin-fold.blend')
output = ASSETS / f'folded-voucher-{design}.png'

bpy.ops.wm.open_mainfile(filepath=str(blend))
scene = bpy.context.scene
scene.frame_set(300)
scene.render.film_transparent = True
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.cycles.samples = 64
scene.cycles.use_denoising = True
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'CUDA'
    prefs.get_devices()
    for device in prefs.devices:
        device.use = device.type == 'CUDA'
    if any(device.use for device in prefs.devices):
        scene.cycles.device = 'GPU'
except (RuntimeError, AttributeError):
    pass
table = bpy.data.objects.get('Plane')
if table is None:
    raise RuntimeError('Could not find the tabletop in the Blender scene')
table.hide_render = True
scene.render.filepath = str(output)
bpy.ops.render.render(write_still=True)
image = Image.open(output).convert('RGBA')
box = image.getchannel('A').getbbox()
if not box:
    raise RuntimeError('The rendered voucher is empty')
padding = 12
left, top, right, bottom = box
image.crop((max(0, left-padding), max(0, top-padding), min(image.width, right+padding), min(image.height, bottom+padding))).save(output, optimize=True)
print(f'Saved transparent voucher to {output}')
