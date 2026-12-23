import { createCanvas, GlobalFonts, loadImage } from "@napi-rs/canvas";
import { readFileSync, writeFileSync } from "node:fs";
import { spawn } from "node:child_process";
import { once } from "node:events";
import { fileURLToPath } from "node:url";
import { opening, plates } from "./scene.mjs";
const root = fileURLToPath(new URL("../website/assets/", import.meta.url));
const [mode = "intro", out = "intro.mp4", ...frames] = process.argv.slice(2);
const intro = mode.startsWith("intro");
const xCut = mode === "x-launch";
const fps = 30,
  h = mode === "intro-tall" ? 1920 : 1080,
  w = h === 1920 ? 1080 : 1920;
const base = process.env.FONT_DIR || root + "fonts/";
for (const [face, name] of Object.entries({
  Inter: "inter",
  "JetBrains Mono": "jetbrainsmono",
  Newsreader: "newsreader",
  "Newsreader Italic": "newsreader-italic",
})) {
  const font = GlobalFonts.registerFromPath(base + name + (process.env.FONT_DIR ? ".ttf" : ".woff2"), face);
  if (!font) throw Error("Cannot load " + name);
}
// Use the same SVG as the website with the dark edition's foreground colour.
const mark = readFileSync(root + "img/wordmark.svg", "utf8").replace("currentColor", "#f8f2e6");
const art = {
  wordmark: await loadImage(Buffer.from(mark)),
  githubIcon: await loadImage(fileURLToPath(new URL("./art/github.svg", import.meta.url))),
  hfIcon: await loadImage(fileURLToPath(new URL("./art/huggingface.svg", import.meta.url))),
  globeIcon: await loadImage(fileURLToPath(new URL("./art/globe.svg", import.meta.url))),
};
await Promise.all(
  plates.map(async (name) => {
    art[name] = await loadImage(fileURLToPath(new URL("./art/" + name + ".webp", import.meta.url)));
  }),
);
const canvas = createCanvas(w, h),
  c = canvas.getContext("2d");
const render = intro ? opening : xCut ? (await import("./film-x.mjs")).filmX : (await import("./film.mjs")).film;
function frame(t) {
  c.save();
  render(c, art, t, w, h);
  c.restore();
}
if (frames.length) {
  for (const f of frames) {
    frame(Number(f));
    writeFileSync(out + f + ".jpg", canvas.toBuffer("image/jpeg", 93));
  }
} else {
  const length = intro ? 12.5 : xCut ? 24.0 : 107.5;
  const audioSrc = intro
    ? root + "audio/intro_awakening.mp3"
    : xCut
      ? process.env.SOUNDTRACK || "/tmp/evilbench_x_soundtrack.wav"
      : process.env.SOUNDTRACK || root + "video/evilbench_promo.mp4";
  const audioArgs = intro
    ? ["-c:a", "aac", "-b:a", "192k"]
    : /\.(mp4|m4a|aac)$/i.test(audioSrc)
      ? ["-c:a", "copy"]
      : ["-c:a", "aac", "-b:a", "256k", "-ar", "48000"];
  const args = [
    "-v",
    "error",
    "-y",
    "-f",
    "rawvideo",
    "-pix_fmt",
    "rgba",
    "-s",
    w + "x" + h,
    "-r",
    String(fps),
    "-i",
    "pipe:0",
    "-i",
    audioSrc,
    "-map",
    "0:v",
    "-map",
    "1:a",
    "-pix_fmt",
    "yuv420p",
    "-c:v",
    "libx264",
    "-preset",
    intro ? "medium" : "veryfast",
    "-crf",
    intro ? "20" : "19",
    "-maxrate",
    intro ? "6500k" : "5200k",
    "-bufsize",
    intro ? "13000k" : "10400k",
    ...audioArgs,
    "-movflags",
    "+faststart",
    "-t",
    String(length),
    out,
  ];
  const ff = spawn(process.env.FFMPEG || "ffmpeg", args, { stdio: ["pipe", "ignore", "inherit"] });
  const done = once(ff, "close");
  for (let i = 0; i < length * fps; i++) {
    frame(i / fps);
    if (!ff.stdin.write(Buffer.from(canvas.data()))) await once(ff.stdin, "drain");
    if (i % 150 === 0) console.log(i / fps, "s");
  }
  ff.stdin.end();
  if ((await done)[0] !== 0) throw Error("Encoding failed");
}
