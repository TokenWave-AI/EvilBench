import { tau, mix, clamp, ease, line, disc, glow, eye } from "../website/eye.mjs";
export const plates = ["sky", "moon", "peaks", "citadel", "forest", "bluff", "pines", "veil", "iris"];

export function rings(c, r, t, ink, turn = 1) {
  c.save();
  c.strokeStyle = ink;
  for (let n = 0; n < 4; n++) {
    const a = r * (1.04 + n * n * 0.021);
    c.lineWidth = ((n === 3 ? 0.7 : 1.15) * r) / 280;
    c.beginPath();
    c.arc(0, 0, a, 0, tau);
    c.stroke();
  }
  c.rotate(turn * t * 0.065);
  for (let i = 0; i < 120; i++) {
    c.rotate(tau / 120);
    const len = i % 10 === 0 ? 0.07 : i % 5 === 0 ? 0.037 : 0.014;
    line(c, 0, r * 1.063, 0, r * (1.063 + len), ink, r / 350);
    if (i % 10 === 0) {
      c.fillStyle = ink;
      c.beginPath();
      c.moveTo(0, 1.15 * r);
      c.lineTo(0.013 * r, 1.176 * r);
      c.lineTo(0, 1.22 * r);
      c.lineTo(-0.013 * r, 1.176 * r);
      c.fill();
    }
  }
  c.restore();
}

// Flocking ravens. Each wing has a separate wrist and feather tip, with
// a brief glide between groups of beats.
function flock(c, t) {
  for (let i = 0; i < 22; i++) {
    const k = i * 13.37,
      phase = t * (4 + (i % 4) * 0.5) + k;
    const u = (i * 51 + t * (32 + (i % 6) * 3)) % 1220;
    const x = 1070 - u,
      y = 178 + 45 * Math.sin(k) + (i % 4) * 18 + 28 * Math.sin(0.53 * t + i * 0.31);
    const scale = 0.35 + (0.9 * (i % 9)) / 9,
      beat = Math.sin(phase) * ease(-0.85, 0.3, Math.sin(t * 2.8 + k));
    c.save();
    c.translate(x, y);
    c.rotate(0.22 * Math.cos(k + t * 0.5));
    c.scale(scale, scale);
    c.fillStyle = "#100d0c";
    c.beginPath();
    c.moveTo(-3, 0);
    c.lineTo(0, -1);
    c.lineTo(3, 2);
    c.lineTo(0, 1.5);
    c.fill();
    for (const side of [-1, 1]) {
      c.save();
      c.scale(side, 1);
      const wrist = -2 - 3.4 * beat,
        tip = wrist + 1.6 * Math.sin(phase - 0.7);
      c.beginPath();
      c.moveTo(-0.5, 1);
      c.quadraticCurveTo(2, wrist - 0.7, 4, wrist);
      c.lineTo(10, tip);
      c.lineTo(5, wrist + 1.4);
      c.quadraticCurveTo(3, wrist + 0.5, 0.5, 1.5);
      c.fill();
      c.restore();
    }
    c.restore();
  }
}

function watcher(c, t) {
  c.save();
  c.translate(476, 455);
  c.fillStyle = "#080708";
  c.fillRect(-4, -14, 3, 15);
  c.fillRect(1, -14, 3, 15);
  line(c, 4, -22, 9, 1, "#0b0908", 1.1);
  c.beginPath();
  c.moveTo(-6, -7);
  c.lineTo(-4, -26);
  c.quadraticCurveTo(-5, -35, 1, -36);
  c.lineTo(4, -31);
  c.lineTo(3, -27);
  c.lineTo(5, -21);
  c.lineTo(5, -8);
  c.fill();
  // Cape strips share an edge, pinned at the shoulder, with a travelling gust.
  const edge = (u, v) => {
    const gust = u * (2.7 * Math.sin(5 * t - 8 * u + v) + 1.3 * Math.sin(7 * t - 13 * u + 2 * v));
    return [
      -2 - u * (30 + 8 * v + 2 * Math.sin(4 * t - 9 * u)) - v * 2,
      -28 + v * 5 + u * (12 + v * 6) + gust + 2 * Math.sin(4 * u),
    ];
  };
  for (let j = 0; j < 16; j++) {
    c.beginPath();
    for (let k = 0; k <= 40; k++) c.lineTo(...edge(k / 40, j / 16));
    for (let k = 40; k >= 0; k--) c.lineTo(...edge(k / 40, (j + 1) / 16));
    c.fillStyle = ["#fe5434", "#e53821", "#c62315", "#a41a0f", "#d53520"][j % 5];
    c.strokeStyle = c.fillStyle;
    c.lineWidth = 0.42;
    c.fill();
    c.stroke();
  }
  c.restore();
}

export function ash(c, t, w, h, amount = 55) {
  for (let i = 0; i < amount; i++) {
    const k = i * 113.34,
      z = 0.25 + 0.75 * (0.5 + 0.5 * Math.sin(k)),
      a = t * 0.7 + k;
    const x = w * ((i * 0.618 + 1 + t * 0.014 * z) % 1) + 15 * Math.sin(a);
    const y = h * (1 - ((i * 0.438 + t * z * 0.085) % 1)) + 6 * Math.sin(a * 2);
    const l = clamp(Math.sin(i + t * 0.9) * 0.4 + 0.45);
    c.save();
    c.globalAlpha *= l;
    if (i % 4 === 0) glow(c, x, y, 13 * z, "#f6512860");
    line(c, x, y, x + 2 * z + Math.sin(a), y - 3 * z, i % 3 ? "#fa602e" : "#ffbb77", 1.75 * z);
    c.restore();
  }
}

// A virtual dolly moves through six depth planes. The camera cranes above
// the parapet to reveal the iris without ever painting over the towers.
export function valley(
  c,
  p,
  t,
  { zoom = 1, pan = 0, lift = 0, open = 0, gaze = 0, focus = 0, wind = 0, dawn = 1 } = {},
) {
  c.save();
  c.fillStyle = "#09090a";
  c.fillRect(-1400, -900, 2800, 1800);
  const layer = (name, depth, after) => {
    const size = zoom * (1 + (zoom - 1) * depth * 0.14);
    c.save();
    c.translate(pan * (1 + 0.24 * depth), lift * depth * zoom);
    c.scale(size, size);
    c.translate(-648, -248);
    c.drawImage(p[name], 0, 0, 1080, 640);
    if (after) after();
    c.restore();
  };
  c.save();
  c.translate(pan * 0.24, 0);
  c.scale(zoom, zoom);
  c.drawImage(p.sky, -648, -248, 1080, 640);
  c.translate(0, -18);
  c.save();
  c.globalAlpha *= dawn;
  c.drawImage(p.moon, -158, -158, 316, 316);
  rings(c, 157, t, "#faba7aa0");
  c.translate(0, -64 + 54 * ease(0, 168, lift));
  eye(c, p.iris, t, open, gaze, focus);
  c.restore();
  c.restore();
  layer("peaks", 0.25, () => flock(c, t));
  layer("citadel", 1, () => {
    for (let i = 0; i < 17; i++) {
      const x = 647 + Math.sin(33 * i) * (i + 2) * 3.1,
        y = 228 + 6.1 * i;
      const s = clamp(Math.sin(t * 2 + i) + 0.4);
      c.save();
      c.globalAlpha *= s * 0.76;
      glow(c, x, y, 5, "#e94b23a0");
      c.fillStyle = "#ff9959";
      c.fillRect(x, y, 0.92, 2.5);
      c.restore();
    }
  });
  for (const j of [1, -1]) {
    c.save();
    c.globalAlpha *= 0.14 + 0.055 * Math.cos(t * 0.55 + j);
    c.drawImage(p.veil, -700 + Math.sin(t * 0.26) * 170 * j, 100 + lift - 42 * j, 1410, 155);
    c.restore();
    if (j === 1) layer("forest", 1.38);
  }
  layer("bluff", 1.95, () => watcher(c, t));
  c.save();
  c.translate(-150 * wind + pan * 2, 320 + lift * 2.3 + wind * 337);
  c.scale(1.7, 1.6);
  c.drawImage(p.pines, -540, -510, 1080, 640);
  c.restore();
  const vignette = c.createRadialGradient(0, 0, 170, 0, 0, 464);
  vignette.addColorStop(0, "#09090a00");
  vignette.addColorStop(1, "#09090a");
  c.fillStyle = vignette;
  c.fillRect(-1300, -800, 2600, 1600);
  c.restore();
}

// Film titles use the same roman/italic pair as the cover.
export function type(c, str, x, y, size, color, face = "Inter", align = "center") {
  c.font = size + 'px "' + face + '"';
  c.textAlign = align;
  c.textBaseline = "middle";
  c.fillStyle = color;
  c.fillText(str, x, y);
}
export function title(c, x, y, size) {
  c.save();
  c.font = size + "px Newsreader";
  const first = c.measureText("Evil").width;
  c.font = size + 'px "Newsreader Italic"';
  const second = c.measureText("Bench").width;
  const split = x + (first - second) * 0.5;
  type(c, "Evil", split, y, size, "#f8f2e6", "Newsreader", "right");
  type(c, "Bench", split, y, size, "#f8f2e6", "Newsreader Italic", "left");
  c.restore();
}

export function opening(c, p, t, w, h) {
  const portrait = w / h < 1;
  const scale = portrait ? w / 453 : Math.max(h / 550, w / 1010);
  const travel = ease(0.05, 5.1, t),
    charge = ease(4.38, 7, t);
  const dive = ease(8.68, 9.96, t);
  const open = ease(4.47, 5.41, t) * (1 - 0.96 * ease(6.59, 6.73, t) * (1 - ease(6.73, 6.94, t)));
  const gaze = -0.7 * ease(4.6, 5.28, t) + 1.39 * ease(5.81, 6.12, t) - 0.69 * ease(6.75, 7.04, t);
  const zoom = 1.15 + 0.22 * travel + 0.063 * t + (portrait ? 0.47 : 1.25) * charge + 9 * dive ** 3;
  c.save();
  c.fillStyle = "#080708";
  c.fillRect(0, 0, w, h);
  if (t < 10.01) {
    c.save();
    c.translate(w * 0.5, h * (portrait ? 0.445 : 0.485));
    c.scale(scale, scale);
    c.translate(0, -51 + 34 * travel + 43 * charge + 329 * dive ** 3);
    valley(c, p, t, {
      zoom,
      pan: (portrait ? 110 : 127) * (1 - travel) - 32 * travel * (1 - charge),
      lift: 4 + 12 * travel + 174 * charge + 90 * ease(6.8, 9.1, t) + 238 * dive,
      open,
      gaze,
      focus: Math.sin(t * 5.6) * 0.23 + 1.6 * dive,
      wind: ease(-0.45, 2.9, t),
      dawn: 0.35 + 0.65 * ease(0.12, 3.85, t),
    });
    c.restore();
    c.save();
    c.globalAlpha = ease(1.05, 5.55, t);
    c.scale(w / 1920, h / 1080);
    ash(c, t, 1920, 1080, 72);
    c.restore();
  }
  const blackout = Math.max(1 - ease(0, 0.62, t), ease(9.35, 9.98, t));
  c.fillStyle = "rgba(10,9,10," + blackout + ")";
  c.fillRect(0, 0, w, h);
  if (t > 9.56) {
    c.save();
    c.translate(w / 2, h / 2);
    const s = Math.min(w / 1180, h / 850);
    c.scale(s, s);
    const fade = ease(9.56, 10.37, t);
    c.globalAlpha = fade;
    glow(c, 0, -92, 670, "#55130f66");
    c.save();
    c.translate(0, -201);
    c.scale(0.83, 0.83);
    rings(c, 112, t, "#f36c4266");
    eye(c, p.iris, t, 1 - ease(11.42, 11.93, t), 0);
    c.restore();
    title(c, 0, 47 + 42 * (1 - fade), 197);
    const length = 340 * ease(9.96, 11.27, t);
    line(c, -length, 168, length, 168, "#db543a", 1.35);
    c.globalAlpha = ease(10, 10.82, t);
    type(c, "T O K E N W A V E    A I     /     H A R D – 8 0", 0, 215, 21, "#e1c8b4", "JetBrains Mono");
    ash(c, t, 1920, 1080, 60);
    c.restore();
  }
  c.fillStyle = "rgba(10,9,10," + ease(12.12, 12.5, t) + ")";
  c.fillRect(0, 0, w, h);
  c.restore();
}
