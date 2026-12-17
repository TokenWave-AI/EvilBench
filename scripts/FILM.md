# Rendering the EvilBench films

The published MP4s play directly from GitHub Pages. The commands below only apply when editing the animation. They run from the repository root with Node, Python 3 and FFmpeg. The rendered files go to a temporary directory.

```sh
work=$(mktemp -d)
npm install --prefix scripts --no-save --package-lock=false @napi-rs/canvas@0.1.80
python3 -m venv "$work/python"
"$work/python/bin/python" -m pip install fonttools brotli
export FONT_DIR="$work/fonts/"
python3_bin="$work/python/bin/python"
"$python3_bin" scripts/film-fonts.py "$FONT_DIR"
node scripts/render-film.mjs intro "$work/awakening.mp4"
node scripts/render-film.mjs intro-tall "$work/awakening-portrait.mp4"
node scripts/render-film.mjs film "$work/evilbench_promo.mp4"
```

The renderer uses the existing promo's audio track by default. Keep that file in place during rendering or point `SOUNDTRACK` at an AAC mix. Set `FFMPEG` to select an FFmpeg executable.

For a contact sheet, render individual frames by adding timestamps in seconds. The output argument becomes a filename prefix.

```sh
node scripts/render-film.mjs film "$work/frame-" 6 14 29.5 34 44 51 55 65
```

The web cover and both films share the eye geometry in `website/eye.mjs`. The engraving layers in `scripts/art/` are only used for rendering. The homepage uses a smaller iris and a transparent mask that keeps the tower and birds in silhouette.

For muted autoplay, export 24 fps copies of both cuts at 720p. The sound track stays available through the sound button. Manual replays use the original HD exports.

```sh
for cut in awakening awakening-portrait; do
  size=1280:720
  if [ "$cut" = awakening-portrait ]; then size=720:1280; fi
  ffmpeg -i "$work/$cut.mp4" -vf "scale=${size}:flags=lanczos,fps=24" \
    -pix_fmt yuv420p -c:v libx264 -preset slow -crf 23 -maxrate 1350k \
    -bufsize 1650k -movflags +faststart -c:a copy "$work/$cut-lite.mp4"
done
```
