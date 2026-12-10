"""Render .drawio models to PNG with draw.io's own viewer (viewer.diagrams.net) in headless Edge."""
import json, os, subprocess, sys, html
from PIL import Image, ImageChops

OUT = sys.argv[1]
only = sys.argv[2:] or None
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
models = json.load(open(os.path.join(OUT, "_models.json")))
tmp = os.path.join(OUT, "_html")
os.makedirs(tmp, exist_ok=True)

for key, xml in models.items():
    if only and key not in only:
        continue
    cfg = json.dumps({"highlight": "none", "nav": False, "resize": True, "toolbar": "", "lightbox": False, "xml": xml})
    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>body{{margin:0;padding:20px;background:#fff}}</style></head>
<body><div class="mxgraph" style="max-width:100%" data-mxgraph="{html.escape(cfg)}"></div>
<script src="https://viewer.diagrams.net/js/viewer-static.min.js"></script></body></html>"""
    hp = os.path.join(tmp, key + ".html")
    open(hp, "w", encoding="utf-8").write(page)
    png = os.path.join(OUT, key + ".png")
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    "--window-size=1700,1500", "--virtual-time-budget=20000", f"--screenshot={png}",
                    "file:///" + hp.replace("\\", "/")], capture_output=True, timeout=120)
    im = Image.open(png).convert("RGB")
    bg = Image.new("RGB", im.size, (255, 255, 255))
    box = ImageChops.difference(im, bg).getbbox()
    if box:
        pad = 16
        im = im.crop((max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad)))
    im.save(png)
    print(key, im.size)
