"""Create the fold guide from the user's four folding reference photos."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
SITE_MODE = (ROOT / "public" / "giftbitcoin-generator").is_dir()
ASSETS = ROOT / "public" / "giftbitcoin-generator" if SITE_MODE else ROOT / "assets"
REFERENCE = ROOT / "scripts" / "fold-reference" if SITE_MODE else ROOT / "animation" / "fold-reference"
PREVIEWS = ROOT / "qa" if SITE_MODE else ROOT / "animation" / "previews"
OUTPUT = ASSETS / "folding-guide.mp4"
QR_IMAGE = ASSETS / "sample-qr.png"

WIDTH, HEIGHT, FPS = 1280, 720, 24
BG = (247, 248, 246)
INK = (23, 48, 62)
MUTED = (91, 110, 118)
ACCENT = (218, 89, 65)
CARD = (255, 255, 255)

STEPS = [
    {
        "image": "01-open.png",
        "de": "Lege den ausgedruckten Bogen ganz geöffnet vor dich.",
        "en": "Lay the printed sheet fully open in front of you.",
        "photo": "Lege den Bogen aus",
    },
    {
        "image": "02-half-fold.png",
        "de": "Falte die untere Hälfte an der Mittellinie nach oben.",
        "en": "Fold the lower half up along the center line.",
        "photo": "Untere Hälfte nach oben",
    },
    {
        "image": "03-triangle.png",
        "de": "Falte die linke Dreieckslasche entlang der Diagonale nach rechts.",
        "en": "Fold the left triangular flap to the right along the diagonal.",
        "photo": "Linke Dreieckslasche einschlagen",
    },
    {
        "image": "03-triangle.png",
        "de": "Bestreiche die Rückseite der Lasche mit einem Klebestift.",
        "en": "Apply glue stick to the back of the flap.",
        "photo": "Rückseite der Lasche kleben",
        "glue": True,
    },
    {
        "image": "04-finished.png",
        "de": "Falte den linken Teil hinter die Gutscheinseite. Tesa ist optional.",
        "en": "Fold the left section behind the voucher face. Tape is optional.",
        "photo": "Gutschein schließen",
    },
]


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        Path("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"),
        Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]
    for path in candidates:
        if path.is_file():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def crop_demo_qr(path: Path) -> Image.Image:
    image = Image.open(path).convert("L")
    mask = image.point(lambda value: 255 if value < 210 else 0)
    bounds = mask.getbbox()
    if bounds:
        image = image.crop(bounds)
    return image.convert("RGB")


def paste_qr(image: Image.Image, box: tuple[int, int, int, int], qr: Image.Image, angle: int = 0, diamond: bool = False) -> None:
    x0, y0, x1, y1 = box
    draw = ImageDraw.Draw(image)
    if diamond:
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        draw.polygon(((cx, y0), (x1, cy), (cx, y1), (x0, cy)), fill=(255, 255, 255), outline=(236, 237, 234))
        side = max(24, round(min(x1 - x0, y1 - y0) / 1.414) - 18)
    else:
        draw.rectangle(box, fill=(255, 255, 255), outline=(236, 237, 234), width=2)
        side = max(24, min(x1 - x0, y1 - y0) - 12)
    code = qr.resize((side, side), Image.Resampling.NEAREST)
    if angle:
        code = code.rotate(angle, resample=Image.Resampling.NEAREST, expand=True, fillcolor="white")
    image.paste(code, (round((x0 + x1 - code.width) / 2), round((y0 + y1 - code.height) / 2)))


def make_safe_references(sources: list[Path]) -> None:
    if not QR_IMAGE.is_file():
        raise FileNotFoundError(f"Demo QR not found: {QR_IMAGE}")
    qr = crop_demo_qr(QR_IMAGE)
    REFERENCE.mkdir(parents=True, exist_ok=True)
    patches = [
        [((158, 140, 276, 258), 45, True), ((646, 197, 714, 288), 0, False)],
        [((158, 139, 276, 257), 45, True), ((635, 195, 710, 280), 0, False)],
        [((565, 210, 664, 295), 0, False)],
        [((332, 116, 434, 220), 0, False)],
    ]
    for index, source in enumerate(sources):
        image = Image.open(source).convert("RGB")
        for box, angle, diamond in patches[index]:
            paste_qr(image, box, qr, angle, diamond)
        if index == 1 and image.width > 820:
            image = image.crop((0, 0, 820, image.height))
        output = REFERENCE / STEPS[index if index < 3 else 4]["image"]
        # The triangle frame is also reused for the glue-stick close-up.
        if index == 2:
            output = REFERENCE / "03-triangle.png"
        elif index == 3:
            output = REFERENCE / "04-finished.png"
        image.save(output, format="PNG", optimize=True)
        print(f"Saved QR-sanitized reference: {output}")


def draw_glue_diagram(canvas: Image.Image, bounds: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = bounds
    width, height = x1 - x0, y1 - y0
    draw = ImageDraw.Draw(canvas)
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    shadow_draw.rounded_rectangle((x0 + 7, y0 + 8, x1 + 7, y1 + 8), radius=18, fill=(20, 33, 41, 34))
    shadow = shadow.filter(ImageFilter.GaussianBlur(8))
    canvas.alpha_composite(shadow)
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle(bounds, radius=18, fill=CARD, outline=(222, 227, 224), width=2)
    draw.text((x0 + 22, y0 + 18), "RÜCKSEITE DER LASCHE", font=font(16, True), fill=MUTED)

    flap = [(x0 + 30, y0 + height - 32), (x1 - 28, y0 + height - 32), (x1 - 28, y0 + 72)]
    draw.polygon(flap, fill=(250, 249, 244), outline=(191, 199, 196))
    draw.line((x0 + 30, y0 + height - 32, x1 - 28, y0 + 72), fill=(188, 197, 194), width=3)

    # A simple top-down glue stick and three strokes make the reverse-side action clear.
    gx, gy = x0 + 92, y0 + 85
    draw.rounded_rectangle((gx, gy, gx + 47, gy + 142), radius=13, fill=(242, 178, 38), outline=(208, 144, 20), width=2)
    draw.rounded_rectangle((gx + 5, gy + 10, gx + 42, gy + 34), radius=6, fill=(254, 245, 214))
    draw.rectangle((gx + 6, gy + 107, gx + 41, gy + 136), fill=(231, 226, 212))
    draw.line((gx + 48, gy + 95, x1 - 63, y0 + 139), fill=ACCENT, width=6)
    draw.line((gx + 48, gy + 110, x1 - 75, y0 + 164), fill=ACCENT, width=5)
    draw.line((gx + 48, gy + 126, x1 - 91, y0 + 188), fill=ACCENT, width=4)
    draw.text((gx - 4, gy + 151), "KLEBESTIFT", font=font(13, True), fill=MUTED)


def rounded_photo(canvas: Image.Image, image_path: Path, bounds: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = bounds
    photo = Image.open(image_path).convert("RGB")
    photo.thumbnail((x1 - x0, y1 - y0), Image.Resampling.LANCZOS)
    px = x0 + (x1 - x0 - photo.width) // 2
    py = y0 + (y1 - y0 - photo.height) // 2
    mask = Image.new("L", photo.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, photo.width - 1, photo.height - 1), radius=8, fill=255)
    canvas.paste(photo, (px, py), mask)


def make_slide(step: dict, number: int, output: Path) -> None:
    canvas = Image.new("RGBA", (WIDTH, HEIGHT), (*BG, 255))
    draw = ImageDraw.Draw(canvas)
    draw.text((58, 22), "BITCOIN VERSCHENKEN", font=font(15, True), fill=ACCENT)
    draw.text((58, 44), "So faltest du den Gutschein", font=font(28, True), fill=INK)
    draw.text((1118, 44), f"{number:02d} / {len(STEPS):02d}", font=font(18, True), fill=MUTED)
    draw.rounded_rectangle((58, 82, 1222, 84), radius=1, fill=(224, 229, 226))

    panel = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    panel_draw = ImageDraw.Draw(panel)
    panel_draw.rounded_rectangle((48, 100, 1232, 585), radius=20, fill=(255, 255, 255, 110))
    panel = panel.filter(ImageFilter.GaussianBlur(1.5))
    canvas.alpha_composite(panel)
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle((48, 98, 1232, 584), radius=20, fill=CARD, outline=(226, 231, 228), width=2)

    image_path = REFERENCE / step["image"]
    if not image_path.is_file():
        raise FileNotFoundError(f"Missing sanitized reference: {image_path}. Run --sanitize with the four screenshots first.")
    if step.get("glue"):
        rounded_photo(canvas, image_path, (64, 117, 806, 562))
        draw_glue_diagram(canvas, (832, 160, 1207, 520))
    else:
        rounded_photo(canvas, image_path, (72, 111, 1208, 570))

    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle((58, 606, 105, 653), radius=15, fill=INK)
    draw.text((70, 613), str(number), font=font(23, True), fill=(255, 255, 255))
    draw.text((123, 606), step["de"], font=font(23, True), fill=INK)
    draw.text((123, 641), step["en"], font=font(17), fill=MUTED)
    draw.rounded_rectangle((1082, 612, 1220, 645), radius=15, fill=(250, 236, 229))
    draw.text((1094, 619), "DEMO-QR · NUR BEISPIEL", font=font(11, True), fill=ACCENT)

    progress_y = 691
    draw.rounded_rectangle((58, progress_y, 1222, progress_y + 5), radius=2, fill=(220, 226, 223))
    segment_width = 1164 / len(STEPS)
    draw.rounded_rectangle((58, progress_y, 58 + segment_width * number, progress_y + 5), radius=2, fill=ACCENT)
    canvas.convert("RGB").save(output, format="PNG", optimize=True)


def render() -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("FFmpeg is required to encode the fold guide as MP4.")
    PREVIEWS.mkdir(parents=True, exist_ok=True)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    durations = [3.0, 3.2, 3.2, 3.4, 4.0]
    with tempfile.TemporaryDirectory(prefix="gift-fold-guide-") as temp_name:
        temp = Path(temp_name)
        slides = []
        for index, step in enumerate(STEPS, start=1):
            slide = temp / f"slide-{index:02d}.png"
            make_slide(step, index, slide)
            slides.append(slide)
            shutil.copy2(slide, PREVIEWS / f"fold-step-{index:02d}.png")

        command = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error"]
        for slide, duration in zip(slides, durations):
            command.extend(["-loop", "1", "-t", str(duration), "-i", str(slide)])

        filters = []
        for index in range(len(STEPS)):
            filters.append(
                f"[{index}:v]zoompan=z='min(zoom+0.00025,1.025)':"
                "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:"
                f"s={WIDTH}x{HEIGHT}:fps={FPS},setsar=1,settb=1/{FPS},setpts=N,format=yuv420p[v{index}]"
            )
        previous = "v0"
        fade = 0.32
        for index in range(1, len(STEPS)):
            label = f"mix{index}"
            offset = sum(durations[:index]) - index * fade
            filters.append(f"[{previous}][v{index}]xfade=transition=fade:duration={fade}:offset={offset:.3f}[{label}]")
            previous = label

        command.extend([
            "-filter_complex", ";".join(filters), "-map", f"[{previous}]", "-an",
            "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", str(OUTPUT),
        ])
        subprocess.run(command, check=True)
    print(f"Rendered fold guide: {OUTPUT}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sanitize", nargs=4, type=Path, metavar=("OPEN", "HALF", "TRIANGLE", "FINISHED"), help="copy the four supplied screenshots into the project and replace visible QR codes with the safe demo QR")
    args = parser.parse_args()
    if args.sanitize:
        make_safe_references(args.sanitize)
        return
    render()


if __name__ == "__main__":
    main()
