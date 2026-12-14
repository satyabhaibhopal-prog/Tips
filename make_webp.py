"""Put your photos in photos/ named <article-slug>-<1..8>.jpg, then run: python3 make_webp.py (pip install pillow)"""
import glob, os
from PIL import Image
os.makedirs("assets/images", exist_ok=True)
for f in glob.glob("photos/*.*"):
    im = Image.open(f).convert("RGB"); im.thumbnail((1200, 1200))
    im.save("assets/images/" + os.path.splitext(os.path.basename(f))[0] + ".webp", "WEBP", quality=78)
