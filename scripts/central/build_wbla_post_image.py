#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the 1080x1350 WBLA support post image from the user's hall photo.
Crop removes the golden players, spotlights and floor clutter at the sides
(the C of CHAMPIONS sits behind the golden player, so the frame starts at A),
then a navy gradient carries the text block. Text colours: #1B2A41 / #E8590C / #FFF4E8.
Usage: python3 scripts/central/build_wbla_post_image.py /downloads/image-cfeb11b7.jpg out.png
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageEnhance
src = sys.argv[1]; out = sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
tmp = tempfile.mkdtemp()
im = Image.open(src).convert("RGB")
bg = im.crop((600, 0, 1420, 719)).resize((1080, 947), Image.LANCZOS)
bg = ImageEnhance.Color(bg).enhance(1.08); bg = ImageEnhance.Contrast(bg).enhance(1.05)
bgp = os.path.join(tmp, "bgF.jpg"); bg.save(bgp, quality=93)
html = open(os.path.join(here, "reels/wbla_2026/post_image.html"), encoding="utf-8").read().replace("bgF.jpg", bgp)
hp = os.path.join(tmp, "p.html"); open(hp, "w", encoding="utf-8").write(html)
subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                "--force-device-scale-factor=1", "--window-size=1080,1350", "--screenshot=" + out,
                "file://" + hp], check=True, capture_output=True)
print("wrote", out)
