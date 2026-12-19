import { eye, ease } from "./eye.mjs";

const canvas = document.querySelector("#moon-eye");
const context = canvas.getContext("2d");
const intro = document.querySelector("#intro-curtain");
const reduced = matchMedia("(prefers-reduced-motion: reduce)");
const iris = new Image();
let visible = false;
let timer, frame, start;
let side = -1;

function animate(now) {
  start ??= now;
  const t = (now - start) / 1000;
  context.clearRect(0, 0, 632, 632);
  if (t >= 3.65) {
    timer = setTimeout(wake, 9200 + Math.random() * 4800);
    return;
  }
  const scanBlink = 1 - 0.18 * ease(2.08, 2.16, t) * (1 - ease(2.16, 2.26, t));
  const open = ease(0, 0.67, t) * (1 - ease(2.89, 3.65, t)) * scanBlink;
  const refocus = ease(2.16, 2.36, t) * (1 - ease(2.48, 2.82, t));
  const gaze =
    side *
    (0.62 +
      0.24 * ease(0.85, 1.09, t) -
      1.67 * ease(1.45, 1.8, t) +
      0.15 * ease(2.1, 2.3, t) +
      0.1 * refocus +
      0.72 * ease(2.68, 3.12, t));
  context.save();
  // 316 × 316 crop of the engraving. Keep the steeple and birds in front.
  context.scale(2, 2);
  context.translate(158, 107);
  context.scale(1, 0.88);
  eye(context, iris, t, open, gaze, 0.24 * Math.sin(3 * t) - 0.6 * refocus);
  context.restore();
  frame = requestAnimationFrame(animate);
}

function wake() {
  start = null;
  side *= -1;
  frame = requestAnimationFrame(animate);
}

function update() {
  clearTimeout(timer);
  cancelAnimationFrame(frame);
  context.clearRect(0, 0, 632, 632);
  if (!visible || document.hidden || reduced.matches || intro.open) return;
  if (!iris.src) iris.src = new URL("assets/scene/iris.webp", import.meta.url);
  if (iris.naturalWidth) timer = setTimeout(wake, 1800);
}

iris.onload = update;
document.addEventListener("visibilitychange", update);
reduced.addEventListener("change", update);
new MutationObserver(update).observe(intro, { attributes: true, attributeFilter: ["open"] });
new IntersectionObserver(
  ([entry]) => {
    visible = entry.isIntersecting && entry.intersectionRatio >= 0.45;
    update();
  },
  { threshold: [0, 0.45] },
).observe(canvas);
