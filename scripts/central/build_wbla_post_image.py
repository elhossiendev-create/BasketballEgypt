#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the 1080x1350 WBLA support post image from the user's hall photo.
The banner photo is trimmed to the banner itself (no golden players, spotlights or floor
clutter) and shown whole inside a rounded card on a navy gradient, text underneath. Text colours: #1B2A41 / #E8590C / #FFF4E8.
Usage: python3 scripts/central/build_wbla_post_image.py /downloads/image-cfeb11b7.jpg out.png
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageEnhance
src = sys.argv[1]; out = sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
tmp = tempfile.mkdtemp()
im = Image.open(src).convert("RGB")
bg = im.crop((180, 52, 1500, 432)).resize((1320, 380), Image.LANCZOS)
bg = ImageEnhance.Color(bg).enhance(1.08); bg = ImageEnhance.Contrast(bg).enhance(1.05)
bgp = os.path.join(tmp, "banner_card.jpg"); bg.save(bgp, quality=93)
html = open(os.path.join(here, "reels/wbla_2026/post_image.html"), encoding="utf-8").read().replace("banner_card.jpg", bgp)
hp = os.path.join(tmp, "p.html"); open(hp, "w", encoding="utf-8").write(html)
subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                "--force-device-scale-factor=1", "--window-size=1080,1350", "--screenshot=" + out,
                "file://" + hp], check=True, capture_output=True)
print("wrote", out)
