"""Prepare print artwork and final product photo for the Blender fold animation."""

from pathlib import Path

import cv2
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SITE_ASSETS = ROOT / "public" / "giftbitcoin-generator"
ASSETS = SITE_ASSETS if SITE_ASSETS.exists() else ROOT / "assets"


def make_final_photo_crop() -> None:
    source = cv2.imread(str(ASSETS / "folded-preview.webp"), cv2.IMREAD_COLOR)
    # Perspective-correct just the folded paper, leaving the wooden table out.
    corners = np.float32([[193, 118], [454, 109], [456, 246], [200, 259]])
    target_w, target_h = 1048, 600
    destination = np.float32([[0, 0], [target_w - 1, 0], [target_w - 1, target_h - 1], [0, target_h - 1]])
    transform = cv2.getPerspectiveTransform(corners, destination)
    crop = cv2.warpPerspective(source, transform, (target_w, target_h), flags=cv2.INTER_CUBIC)
    cv2.imwrite(str(ASSETS / "folded-card-face.png"), crop, [cv2.IMWRITE_PNG_COMPRESSION, 3])


if __name__ == "__main__":
    make_final_photo_crop()
