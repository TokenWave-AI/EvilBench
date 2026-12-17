// Shared by the browser and the offline film renderer. Coordinates in the
// engraving are 1080 × 640, with the lunar disk centred on (648, 230).
export const tau = 2 * Math.PI;
export const mix = (a, b, t) => a + (b - a) * t;
export const clamp = (x) => Math.min(1, Math.max(0, x));
export function ease(a, b, t) {
  const p = clamp((t - a) / (b - a));
  return p * p * (3 - 2 * p);
}
export function line(c, x1, y1, x2, y2, ink, w = 1) {
  c.beginPath();
  c.moveTo(x1, y1);
  c.lineTo(x2, y2);
  c.strokeStyle = ink;
  c.lineWidth = w;
  c.stroke();
}
export function disc(c, x, y, r, ink) {
  c.beginPath();
  c.arc(x, y, r, 0, tau);
  c.fillStyle = ink;
  c.fill();
}
export function glow(c, x, y, r, ink) {
  const gradient = c.createRadialGradient(x, y, 0, x, y, r);
  gradient.addColorStop(0, ink);
  gradient.addColorStop(1, "rgba(189,36,8,0)");
  disc(c, x, y, r, gradient);
}

function lid(c, open, depth) {
  const rise = -open * 73 - depth;
  const fall = open * 62 + depth;
  c.beginPath();
  c.moveTo(-122, 2);
  c.bezierCurveTo(-43, rise, 40, rise - 1, 122, 2);
  c.bezierCurveTo(44, fall + 2, -46, fall + 2, -122, 2);
  c.closePath();
}

// The upper lid travels further than the lower lid. The pupil narrows
// and the curved iris foreshortens as it turns away from the viewer.
export function eye(c, iris, t, open, gaze, focus = 0, light = 0) {
  if (open <= 0) return;
  c.save();
  c.globalAlpha *= ease(0, 0.26, open);
  const strength = c.globalAlpha;
  const angle = gaze * 0.5;
  const dx = 127 * Math.sin(angle),
    dy = 1.2 * Math.sin(t * 3) - 2 * Math.abs(gaze);
  const limbus = 55;
  glow(c, 0, 0, 158, "rgba(255,83,12," + 0.32 * open + ")");
  for (let i = 6; i >= 0; --i) {
    lid(c, open, i * 4 * open);
    c.lineWidth = i === 0 ? 4.5 : 1.15 - 0.11 * i;
    c.strokeStyle = i === 1 ? "#ff9c53" : "rgba(37,3,2," + (1 - i / 7) + ")";
    c.stroke();
  }
  lid(c, open, 0);
  c.clip();
  const shade = c.createRadialGradient(dx, dy, 8, dx, dy, 125);
  shade.addColorStop(0, "#e24b1f");
  shade.addColorStop(0.42, "#94280e");
  shade.addColorStop(0.78, "#290707");
  shade.addColorStop(1, "#100405");
  c.fillStyle = shade;
  c.fillRect(-130, -65, 260, 130);
  for (let i = 0; i < 82; i++) {
    const side = i % 2 ? 1 : -1,
      a = Math.sin(29 * i);
    c.beginPath();
    c.moveTo(side * 127, a * 10);
    c.quadraticCurveTo(side * 89, a * 36, side * (i % 52), a * 61);
    c.lineWidth = 0.2 + (i % 4) * 0.09;
    c.strokeStyle = "rgba(253,138,72,.23)";
    c.stroke();
  }
  c.save();
  c.translate(dx, dy);
  c.scale(Math.cos(angle), 1);
  c.rotate(0.035 * Math.sin(t * 1.8) - 0.036 * gaze);
  c.drawImage(iris, -limbus, -limbus, limbus * 2, limbus * 2);
  c.fillStyle = "#070405";
  const p = 21 + 5 * focus + Math.sin(3 * t) - 5 * Math.abs(gaze);
  c.beginPath();
  c.moveTo(0, -46);
  c.bezierCurveTo(p * 0.86, -20, p * 0.86, 20, 0, 46);
  c.bezierCurveTo(-p * 0.86, 20, -p * 0.86, -20, 0, -46);
  c.fill();
  c.strokeStyle = "#ffb344";
  c.lineWidth = 0.7;
  c.stroke();
  c.restore();
  const shadow = c.createLinearGradient(0, -54 * open, 0, 52 * open);
  shadow.addColorStop(0, "#160404");
  shadow.addColorStop(0.44, "rgba(40,0,0,0)");
  shadow.addColorStop(0.77, "rgba(40,0,0,0)");
  shadow.addColorStop(1, "#210604");
  c.fillStyle = shadow;
  c.fillRect(-130, -65, 260, 130);
  const hx = dx * 0.79 - 16;
  glow(c, hx, -20, 19, "#ffda8cac");
  disc(c, hx, -20, 4.6, "#ffefcf");
  disc(c, hx + 7, -15, 1.6, "#fffcda");
  c.strokeStyle = "#fff9d282";
  c.lineWidth = 0.9;
  c.beginPath();
  c.arc(dx, dy, 41, 1.04, 1.76);
  c.stroke();
  c.globalAlpha = strength * light;
  glow(c, dx, 0, 95, "#ffb366");
  c.restore();
}
