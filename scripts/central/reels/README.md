# Reel recipes (1080x1920, 30fps, site colours)

Each folder holds a `build.py` that writes cards (`cN.html`), renders them with headless Chrome,
cuts one segment per card with 0.3s navy fades, and concatenates to `video.mp4`.
Audio is always CC0 (Freesound via the Openverse API, `license=cc0`), trimmed, gained and limited:

```
ffmpeg -i video.mp4 -stream_loop 4 -i track.mp3 -filter_complex \
 "[1:a]atrim=0:<DUR>,asetpts=N/SR/TB,volume=7dB,alimiter=limit=0.68:attack=5:release=60:level=false,\
  afade=t=in:st=0:d=0.3,afade=t=out:st=<DUR-1.8>:d=1.8[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -movflags +faststart out.mp4
```

`loudnorm` alone overshoots (measured +1.8 dB peak once), so the limiter is mandatory; check with
`ffmpeg -i out.mp4 -af astats=metadata=1:reset=0 -f null -` and require peak <= -1 dB.
Always review frames (start / middle / end) before delivery; no black tail.

- `wbla_2026/` — WBLA draw reel (27.7s, 6 cards) + `post_image.html` and the post-image builder.
- `super_cup_2024/` — 2024 Super Cup final reel (57s, 12 cards). Facts: Al-Masry Al-Youm 3317394.
- `murtabit_men_2026/` — Murtabit men's final reel (57s, 7 cards). Scores from the site DB.
