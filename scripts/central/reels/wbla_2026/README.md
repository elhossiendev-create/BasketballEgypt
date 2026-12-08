# WBLA 2026 reel + post image recipe

- Cards: `c1.html` … `c6.html` (1080x1920, Noto Kufi Arabic, site colours). Card 6 carries the
  «شجع الأهلي في WBLA» band. Render each with
  `google-chrome --headless=new --window-size=1080,1920 --screenshot=cN.png file://.../cN.html`.
- Segments (durations 5.0s then 4.5333s x5, 0.3s navy fades):
  `ffmpeg -loop 1 -t DUR -i cN.png -vf "scale=1080:1920,setsar=1,fps=30,fade=t=in:st=0:d=0.3:color=0x1B2A41,fade=t=out:st=DUR-0.3:d=0.3:color=0x1B2A41" -c:v libx264 -pix_fmt yuv420p -r 30 segN.mp4`
- Concat the six segments, then mux CC0 music (27.7s total) with
  `volume=7dB,alimiter=limit=0.68:attack=5:release=60:level=false` plus 0.25s fade in / 1.75s fade out.
  Peak must land at or below -2 dB; a plain `loudnorm` overshot to +1.8 dB once, so the limiter is required.
- Post image: `post_image.html` + `build_wbla_post_image.py` (crop 600..1420 of the source photo).
