# The PDF browser test includes layout, data handling, QR decoding and printing.
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).with_name("pdf-browser-check.py")),run_name="__main__")
