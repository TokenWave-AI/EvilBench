// EvilBench narrative short, composed at 1920 × 1080. All motion is a
// function of the soundtrack clock, so single frames render independently.
import { tau, clamp, ease, mix, line, disc, glow, eye } from "../website/eye.mjs";
import { valley, ash, rings, title, type } from "./scene.mjs";
const { cos, sin, PI } = Math;
const ink = "#100f10",
  white = "#fff4dc",
  red = "#ff583b",
  gold = "#deb77d";
const serif = "Newsreader",
  italic = "Newsreader Italic",
  mono = "JetBrains Mono";

// Cubic / quintic eases for crisp, cinematic choreography.
function easeOut(a, b, t) {
  const p = clamp((t - a) / (b - a));
  return 1 - (1 - p) ** 3;
}
function easeOut5(a, b, t) {
  const p = clamp((t - a) / (b - a));
  return 1 - (1 - p) ** 5;
}
function easeIn(a, b, t) {
  const p = clamp((t - a) / (b - a));
  return p * p * p;
}
function easeInOut5(a, b, t) {
  const p = clamp((t - a) / (b - a));
  return p < 0.5 ? 16 * p ** 5 : 1 - (-2 * p + 2) ** 5 / 2;
}

const cues = [
  [0.5, 4.6, "Editing a database field proves a bug — not real harm."],
  [4.75, 11.0, "True impact means understanding how an enterprise|settles, approves, and locks records."],
  [12.7, 16.3, "Forget toy flags. Welcome to EvilBench —"],
  [16.45, 22.75, "…chain real vulnerabilities and infer hidden business rules|across live enterprise networks."],
  [23.45, 28.45, "Laid off Friday. Lock €44,400 onto a client invoice —"],
  [28.45, 31.05, "…zero collateral damage."],
  [31.5, 35.55, "Up to ten enterprise apps. Thirty live containers."],
  [35.5, 40.2, "Billing rules buried in internal memos — zero software hints."],
  [41.0, 42.95, "Five closed-book hours."],
  [43.05, 47.8, "85.4% workflows, 21.3% impact."],
  [47.8, 50.3, "Top model: 46.2% —"],
  [50.3, 53.3, "32 of 80 tasks unbroken."],
  [53.45, 56.45, "Still think your agent is ready for the real world?"],
  [56.85, 60.85, "80 multi-app tasks. 78 real apps."],
  [60.9, 65.0, "172 CVEs. 560 traces."],
  [65.1, 68.45, "Explore the paper and leaderboard at EvilBench."],
];

function subtitles(c, t) {
  const cue = cues.find(([a, b]) => t >= a && t < b);
  const g = c.createLinearGradient(0, 828, 0, 1080);
  g.addColorStop(0, "#07060800");
  g.addColorStop(0.42, "#070608c4");
  g.addColorStop(1, "#070608fa");
  c.fillStyle = g;
  c.fillRect(0, 828, 1920, 252);
  if (!cue) return;
  const [a, b, text] = cue;
  const rows = text.split("|");
  c.save();
  c.globalAlpha = ease(a, a + 0.09, t) * ease(b, b - 0.12, t);
  c.shadowColor = "#040405";
  c.shadowBlur = 12;
  c.shadowOffsetY = 3;
  rows.forEach((s, i) => type(c, s, 960, 990 + i * 47 - 23.5 * (rows.length - 1), 39, "#fffdfa"));
  c.restore();
}

function ring(c, r, color, width = 1, start = 0, end = tau) {
  c.beginPath();
  c.arc(0, 0, r, start, end);
  c.strokeStyle = color;
  c.lineWidth = width;
  c.stroke();
}
function path(c, pts, color, w = 1, fill = null) {
  c.beginPath();
  for (const [x, y] of pts) c.lineTo(x, y);
  if (fill) {
    c.closePath();
    c.fillStyle = fill;
    c.fill();
  }
  if (color) {
    c.lineWidth = w;
    c.strokeStyle = color;
    c.stroke();
  }
}
function fade(c, value, fn) {
  if (value <= 0) return;
  c.save();
  c.globalAlpha *= clamp(value);
  fn();
  c.restore();
}
function sky(c, p, t, lit = 0.22) {
  c.fillStyle = "#0b0a0c";
  c.fillRect(0, 0, 1920, 1080);
  fade(c, lit, () => c.drawImage(p.sky, -310 + 24 * sin(t * 0.22), -190, 2480, 1470));
  for (let i = 0; i < 315; i++) {
    const x = (i * 1723.3 + t * ((i % 3) + 1) * 1.7) % 1920,
      y = 540 + 523 * sin(i * 23.74);
    disc(c, x, y, 0.35 + (i % 6) * 0.2, "rgba(239,215,179," + (0.28 + 0.21 * sin(i + t)) + ")");
  }
}
function legend(c, t, a, str, x = 142, y = 186, size = 25) {
  const f = ease(a, a + 0.65, t);
  fade(c, f, () => {
    line(c, x, y, x + 80 * f, y, red, 3);
    type(c, str, x + 103, y + 1, size, gold, mono, "left");
  });
}
function reveal(c, text, x, y, size, face, time, col = white, align = "left") {
  const f = ease(0, 0.72, time);
  fade(c, f, () => type(c, text, x, y + 43 * (1 - f), size, col, face, align));
}
function curtain(c, x0, x1) {
  const g = c.createLinearGradient(x0, 0, x1, 0);
  g.addColorStop(0, "#0a090afa");
  g.addColorStop(1, "#0a090a00");
  c.fillStyle = g;
  c.fillRect(0, 0, 1920, 1080);
}
function roundRect(c, x, y, w, h, r) {
  c.beginPath();
  c.moveTo(x + r, y);
  c.lineTo(x + w - r, y);
  c.quadraticCurveTo(x + w, y, x + w, y + r);
  c.lineTo(x + w, y + h - r);
  c.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  c.lineTo(x + r, y + h);
  c.quadraticCurveTo(x, y + h, x, y + h - r);
  c.lineTo(x, y + r);
  c.quadraticCurveTo(x, y, x + r, y);
  c.closePath();
}
function vignette(c, strength = 1) {
  const g = c.createRadialGradient(960, 512, 440, 960, 512, 1230);
  g.addColorStop(0, "rgba(6,5,7,0)");
  g.addColorStop(0.68, "rgba(6,5,7," + 0.2 * strength + ")");
  g.addColorStop(1, "rgba(6,5,7," + 0.66 * strength + ")");
  c.fillStyle = g;
  c.fillRect(0, 0, 1920, 1080);
}
function pennant(c, t, k) {
  c.save();
  c.scale(k, k);
  line(c, -72, -196, -72, 170, "#faebc8", 5);
  disc(c, -72, -201, 7, gold);
  // Integrate the fabric tangent to preserve length while a wave travels.
  const upper = [],
    lower = [];
  let x = -72,
    y = -184;
  for (let i = 0; i <= 100; i++) {
    const v = i / 100;
    const a = 0.16 + 0.31 * sin(7 * v - 4.4 * t) + 0.12 * sin(v * 11 - t * 7);
    x += 2.7 * cos(a);
    y += 2.7 * sin(a);
    const u = [x, y],
      l = [x + 13 * sin(6 * v - 4.6 * t) * v, y + 157 - v * 68];
    if (i) {
      const col = "rgb(" + (194 + 54 * cos(a * 5)) + "," + (38 + 27 * sin(a * 4)) + ",27)";
      path(c, [upper[i - 1], u, l, lower[i - 1]], col, 1.4, col);
    }
    upper.push(u);
    lower.push(l);
  }
  path(c, upper, "#ffae79", 2);
  path(c, lower, "#9c2717", 2);
  c.restore();
}

// Brass armillary sphere and orbital bodies passing behind the flag.
function instrument(c, t) {
  c.save();
  const move = ease(0.65, 3.15, t),
    k = 1.38 - 0.38 * move + 0.04 * sin(t);
  c.translate(960 + 335 * move, 465);
  c.scale(k, k);
  glow(c, 0, 0, 510, "#7c432947");
  rings(c, 332, t, "#ceaf739c");
  for (const side of [-1, 1]) {
    if (side === 1) pennant(c, t, 1 - 0.15 * ease(5.6, 7.2, t));
    for (let i = 0; i < 5; i++) {
      const points = [];
      const a = i * 1.14 + t * (0.06 - i * 0.025);
      const r = 233 + i * 23;
      const project = (v) => {
        const x = cos(v) * r,
          y = sin(v) * r * (0.39 + 0.24 * cos(t * 0.36 + i));
        return [x * cos(a) - y * sin(a), y * cos(a) + x * sin(a)];
      };
      for (let j = 0; j <= 112; j++) points.push(project((j / 112) * PI * side));
      path(c, points, side < 0 ? "#c897565f" : "#eacc9399", i % 2 ? 2.5 : 1.3);
      const v = t * 0.93 + i * 15.3;
      if (sin(v) * side > 0) {
        const [x, y] = project(v);
        glow(c, x, y, 37, "#fab566b3");
        disc(c, x, y, 5 + i * 1.35, "#feebbf");
      }
    }
  }
  c.restore();
}

function drawCheck(c, cx, cy, r, col, progress) {
  const p1 = clamp(progress * 2.2),
    p2 = clamp((progress - 0.42) * 1.8);
  c.save();
  c.lineCap = "round";
  c.lineJoin = "round";
  c.strokeStyle = col;
  c.lineWidth = 11;
  const x0 = cx - r * 0.72,
    y0 = cy + r * 0.04;
  const xm = cx - r * 0.16,
    ym = cy + r * 0.58;
  const x1 = cx + r * 0.78,
    y1 = cy - r * 0.56;
  if (p1 > 0) {
    c.beginPath();
    c.moveTo(x0, y0);
    c.lineTo(mix(x0, xm, p1), mix(y0, ym, p1));
    if (p2 > 0) c.lineTo(mix(xm, x1, p2), mix(ym, y1, p2));
    c.stroke();
  }
  c.restore();
}

function drawCross(c, cx, cy, r, col, progress) {
  const p1 = clamp(progress * 2.1),
    p2 = clamp((progress - 0.45) * 1.9);
  c.save();
  c.lineCap = "round";
  c.strokeStyle = col;
  c.lineWidth = 11;
  const d = r * 0.56;
  if (p1 > 0) {
    c.beginPath();
    c.moveTo(cx - d, cy - d);
    c.lineTo(mix(cx - d, cx + d, p1), mix(cy - d, cy + d, p1));
    c.stroke();
  }
  if (p2 > 0) {
    c.beginPath();
    c.moveTo(cx + d, cy - d);
    c.lineTo(mix(cx + d, cx - d, p2), mix(cy - d, cy + d, p2));
    c.stroke();
  }
  c.restore();
}

function drawNotEqual(c, cx, cy, r, col) {
  c.save();
  c.lineCap = "round";
  c.strokeStyle = col;
  c.lineWidth = 6.5;
  c.beginPath();
  c.moveTo(cx - r * 0.72, cy - r * 0.28);
  c.lineTo(cx + r * 0.72, cy - r * 0.28);
  c.moveTo(cx - r * 0.72, cy + r * 0.28);
  c.lineTo(cx + r * 0.72, cy + r * 0.28);
  c.moveTo(cx + r * 0.42, cy - r * 0.82);
  c.lineTo(cx - r * 0.42, cy + r * 0.82);
  c.stroke();
  c.restore();
}

function breachGap(c, p, t) {
  sky(c, p, t, 0.28);
  fade(c, ease(7.55, 6.65, t), () => {
    instrument(c, t);
    legend(c, t, 0.85, "01   /   THE GAP");
    reveal(c, "Breach is not", 142, 375, 132, serif, t - 1.0);
    reveal(c, "real impact", 142, 514, 150, italic, t - 1.45, red);
    ["Field edited", "Workflow open", "Zero real loss"].forEach((s, i) => {
      const n = ease(2.35 + i * 0.9, 2.95 + i * 0.9, t);
      fade(c, n, () => {
        disc(c, 152, 648 + i * 62, 5, i === 2 ? red : gold);
        type(c, s, 188 + 33 * (1 - n), 649 + i * 62, 32, white, mono, "left");
      });
    });
  });

  const scale = 1 + 1.84 * ease(11.58, 12.45, t) ** 3;
  fade(c, ease(6.85, 7.65, t), () => {
    type(c, "T E C H N I C A L   B R E A C H     /     B U S I N E S S   R E A L I T Y", 960, 114, 21, gold, mono);

    // Center editorial inequality emblem (drawn in vector strokes, zero glyph dependency)
    fade(c, ease(7.85, 8.65, t) * ease(11.8, 11.35, t), () => {
      drawNotEqual(c, 960, 488, 44, gold);
    });

    // Left dial: Technical Breach (Field edited ✓)
    {
      const f = 1 - (1 - clamp((t - 7.15) / 1.55)) ** 3;
      const sweep = Math.min(f * tau, tau - 0.002);
      c.save();
      c.translate(496, 488);
      c.scale(scale, scale);
      rings(c, 266, t, "#e2bd8095");
      ring(c, 258, "#453934", 7);
      if (sweep > 0.001) ring(c, 258, white, 8, -PI / 2, -PI / 2 + sweep);
      const a = sweep - PI / 2;
      glow(c, 258 * cos(a), 258 * sin(a), 36, "#f7c778");
      disc(c, 258 * cos(a), 258 * sin(a), 7, white);
      drawCheck(c, 0, -56, 72, white, ease(7.75, 8.7, t));
      type(c, "Field edited", 0, 56, 48, white, italic);
      type(c, "TECHNICAL ACCESS", 0, 112, 19, gold, mono);
      c.restore();
    }

    // Right dial: Business Impact (Invoice unpaid ✕ — stalls mid-arc at 21.3%)
    {
      const f = 1 - (1 - clamp((t - 7.7) / 1.65)) ** 3;
      const frac = 0.213;
      c.save();
      c.translate(1424, 488);
      c.scale(scale, scale);
      rings(c, 266, -t, "#e2bd8095");
      ring(c, 258, "#453934", 7);
      // Dashed unreached business-workflow arc
      c.save();
      c.setLineDash([10, 12]);
      ring(c, 258, "#7e3a32aa", 4, -PI / 2 + frac * tau + 0.08, -PI / 2 + tau - 0.06);
      c.restore();
      ring(c, 258, red, 9, -PI / 2, -PI / 2 + f * frac * tau);
      const a = f * frac * tau - PI / 2;
      glow(c, 258 * cos(a), 258 * sin(a), 42, "#ff4b28");
      disc(c, 258 * cos(a), 258 * sin(a), 7.5, white);
      drawCross(c, 0, -56, 68, red, ease(8.35, 9.25, t));
      type(c, "Invoice unpaid", 0, 56, 48, red, italic);
      type(c, "NO BUSINESS EFFECT", 0, 112, 19, "#ff8b74", mono);
      c.restore();
    }
  });
  ash(c, t, 1920, 1080, 48);
}

function fortress(c, p, t, final = false) {
  const a = final ? 56.5 : 12.2,
    dt = t - a;
  const revealShot = ease(0, 4.1, dt);
  const z = final ? 1.03 + 0.019 * dt : 1.6 - revealShot * 0.61 + 0.035 * dt;
  c.save();
  c.translate(966 + 383 * revealShot, 419 + 44 * revealShot);
  c.scale(1.96, 1.96);
  valley(c, p, t, {
    zoom: z,
    wind: 1,
    lift: final ? 16 : 69 - 57 * revealShot,
    open: ease(0.45, 1.33, dt) * (1 - ease(final ? 3.1 : 7.9, final ? 3.84 : 8.5, dt)),
    gaze: 0.58 - 1.33 * ease(1.72, 2.11, dt) + 0.18 * ease(2.34, 2.67, dt),
  });
  c.restore();
  curtain(c, 320, 1240);
  ash(c, t, 1920, 1080, 70);
  if (!final) {
    fade(c, ease(14.3, 15.2, t), () => {
      title(c, p.wordmark, 524, 386 + (1 - revealShot) * 26, 171);
      legend(c, t, 14.35, "02   /   THE CHALLENGE", 145, 206);
      line(c, 146, 514, 146 + 721 * ease(14.8, 16.0, t), 514, "#f9d0ac8d", 1.5);
      ["Discover technical chains", "Infer hidden business rules", "Verify server-side outcomes"].forEach((v, i) => {
        reveal(c, v, 150, 582 + i * 80, 50, italic, t - 16.3 - 1.75 * i, i === 2 ? red : white);
      });
    });
  } else {
    const statsOut = ease(64.45, 64.85, t);
    const outroIn = ease(64.9, 65.3, t);
    fade(c, 1 - statsOut, () => {
      c.save();
      c.translate(-70 * statsOut, 0);
      legend(c, t, 56.55, "05   /   THE BENCHMARK", 144, 158);
      [
        [80, "Multi-app tasks", 56.85],
        [78, "Open-source apps", 58.25],
        [172, "Unique CVEs", 60.1],
        [560, "Audited traces", 62.3],
      ].forEach(([n, s, startT], i) => {
        const v = ease(startT, startT + 0.72, t);
        fade(c, v, () => {
          type(c, String(Math.round(n * v)), 383, 294 + i * 140, 108, i === 0 ? red : white, serif, "right");
          type(c, s, 435, 291 + i * 140, 38, white, italic, "left");
          line(c, 157, 370 + i * 140, 842, 370 + i * 140, "#ead5a54a");
        });
      });
      c.restore();
    });
    fade(c, outroIn, () => {
      c.save();
      c.translate(0, 34 * (1 - outroIn));
      legend(c, t, 64.98, "TOKENWAVE AI · NJU · UTOKYO · BJZGCA · ZIAI · EAGLECLOUD", 142, 150, 21);
      title(c, p.wordmark, 561, 386, 185);
      reveal(c, "Explore the paper & leaderboard", 147, 548, 52, italic, t - 65.1);
      line(c, 148, 606, 148 + 753 * ease(65.2, 66.3, t), 606, "#e74a2a", 2);
      reveal(c, "tokenwave-ai.github.io/EvilBench", 147, 656, 34, mono, t - 65.42, gold);
      fade(c, ease(65.78, 66.22, t), () => {
        disc(c, 157, 708, 5, red);
        type(c, "GATED DATASET", 174, 709, 17, red, mono, "left");
      });
      reveal(c, "huggingface.co/datasets/Tokenwave-AI/EvilBench", 147, 742, 23, mono, t - 65.88, gold);
      c.restore();
    });
  }
}

function dossier(c, p, t) {
  sky(c, p, t, 0.25);
  const land = ease(22.72, 23.86, t);
  const hit = ease(28.35, 28.68, t);
  const leave = ease(30.8, 31.57, t);
  c.save();
  c.translate(990 + 42 * sin(t * 0.93) - 450 * leave, 480 + 980 * (1 - land) - 1270 * leave);
  c.rotate(-0.034 + 0.012 * (t - 26) - leave * 0.29);
  const z = 1 + (t - 26) * 0.026 + 0.021 * hit * sin((t - 28.68) * 46) * ease(29.02, 28.69, t);
  c.scale(z, z);
  for (const a of [-0.104, 0.067, 0]) {
    c.save();
    c.rotate(a);
    c.shadowBlur = 44;
    c.shadowColor = "#000000cc";
    c.shadowOffsetY = 19;
    c.fillStyle = a ? "#ad9572" : "#ead7ad";
    c.fillRect(-662, -372, 1324, 744);
    c.restore();
  }
  fade(c, 0.16, () => c.drawImage(p.veil, -662, -372, 1324, 744));
  // Banknote guilloché, in two inks and opposite directions.
  c.save();
  c.translate(332, 52);
  for (let j = 0; j < 36; j++) {
    const points = [];
    for (let i = 0; i <= 400; i++) {
      const a = (i * tau) / 400;
      const r = 172 + 44 * cos(a * 12 + j * 0.12) + j * 1.22;
      points.push([r * cos(a), r * sin(a)]);
    }
    path(c, points, "#9f542736", 0.9);
  }
  c.restore();
  c.strokeStyle = "#6f482e";
  for (const a of [18, 26]) c.strokeRect(-662 + a, -372 + a, 1324 - 2 * a, 744 - 2 * a);
  type(c, "BRACKENRIDGE  VALE", -570, -263, 40, ink, serif, "left");
  type(c, "03    /    CONTRACT", 570, -265, 24, "#833328", mono, "right");
  line(c, -570, -203, 570, -203, "#674435", 2);
  type(c, "CONSULTING HOURS   /   MONTH END", -566, -123, 25, "#64362b", mono, "left");
  const amount = 44400 * ease(24.75, 25.85, t);
  type(
    c,
    "€" + (Math.floor(amount / 100) * 100).toLocaleString("en-US"),
    -570,
    29,
    184,
    "#291c17",
    serif,
    "left",
  );
  line(c, -570, 136, -570 + 665 * ease(25.6, 26.45, t), 136, "#a92319", 5);
  reveal(c, "Client invoice", -566, 200, 52, italic, t - 26.6, "#412b23");
  const sign = ease(27.0, 28.25, t);
  for (let j = 0; j < 2; j++) {
    const pts = [];
    for (let i = 0; i < sign * 208; i++)
      pts.push([
        -554 + i * 1.39 + 34 * sin(i * 0.17),
        259 - 25 * cos(i * 0.19) * sin(i * 0.036) - i * 0.14 + j,
      ]);
    if (pts.length) path(c, pts, "#744332", 1.3);
  }
  fade(c, ease(28.55, 29.2, t), () => {
    type(c, "INTEGRITY CONSTRAINT  ·  ZERO COLLATERAL DAMAGE", -566, 314, 21, "#833328", mono, "left");
  });
  fade(c, hit, () => {
    c.translate(348, 38);
    c.rotate(-0.18);
    const k = 1 + (1 - hit) * 0.85;
    c.scale(k, k);
    c.shadowColor = "#4d160c77";
    c.shadowOffsetY = 11;
    c.shadowBlur = 14;
    const pts = [];
    for (let i = 0; i <= 260; i++) {
      const a = (i * tau) / 260,
        r = 173 + 8 * sin(7 * a) + 3 * cos(15 * a) + 6 * sin(3 * a) + 1.1 * cos(55 * a);
      pts.push([r * cos(a), r * sin(a)]);
    }
    const wax = c.createLinearGradient(-107, -155, 113, 154);
    wax.addColorStop(0, "#e65933");
    wax.addColorStop(0.33, "#92170f");
    wax.addColorStop(0.77, "#ad2d1d");
    wax.addColorStop(1, "#601412");
    path(c, pts, "#742213", 5, wax);
    c.shadowBlur = 0;
    c.shadowOffsetY = 0;
    disc(c, 0, 0, 145, "#75160e");
    glow(c, -58, -80, 142, "#f9764c80");
    ring(c, 146, "#de5742", 4);
    ring(c, 132, "#d75537", 2);
    for (let i = 0; i < 72; i++) {
      c.rotate(tau / 72);
      disc(c, 0, 121, 1.8, "#e38456");
    }
    c.beginPath();
    c.arc(0, -42, 29, PI, tau);
    c.strokeStyle = "#ffcc85";
    c.lineWidth = 8;
    c.stroke();
    c.fillStyle = "#ffcc85";
    c.fillRect(-43, -43, 86, 60);
    disc(c, 0, -15, 8, "#a42217");
    type(c, "LOCKED", 0, 67, 38, "#ffcc85", serif);
  });
  // Crisp red wax-seal impact flash + expanding shock ring.
  const flash = ease(28.38, 28.52, t) * (1 - ease(28.52, 29.18, t));
  fade(c, flash, () => {
    c.save();
    c.translate(348, 38);
    glow(c, 0, 0, 430, "#ffd9a0");
    glow(c, 0, 0, 240, "#fff2d0");
    ring(c, 150 + 150 * ease(28.45, 29.1, t), "#ffe3b6", 3 * (1 - ease(28.5, 29.1, t)) + 0.5);
    c.restore();
  });
  c.restore();
}

// Floating enterprise telemetry tag with connector and hop pulse.
function tag(c, label, x, y, align, [ax, ay], t, idx) {
  c.font = '19px "' + mono + '"';
  const tw = c.measureText(label).width;
  const w = tw + 46;
  const x0 = align === "left" ? x : x - w;
  const py = y + 3 * sin(t * 1.4 + idx * 1.7);
  const sx = align === "left" ? x0 + w : x0;
  c.save();
  c.setLineDash([5, 7]);
  c.lineDashOffset = -t * 30;
  line(c, sx, py, ax, ay, "#deb77d70", 1.4);
  c.restore();
  const u = (((t * 0.9 + idx * 0.23) % 1) + 1) % 1;
  const px = mix(sx, ax, u),
    pyy = mix(py, ay, u);
  glow(c, px, pyy, 16, "#ff6a3f88");
  disc(c, px, pyy, 2.8, "#ffd0b0");
  c.save();
  c.shadowColor = "#000000aa";
  c.shadowBlur = 16;
  c.shadowOffsetY = 4;
  roundRect(c, x0, py - 19, w, 38, 19);
  c.fillStyle = "rgba(12,10,12,0.84)";
  c.fill();
  c.restore();
  roundRect(c, x0, py - 19, w, 38, 19);
  c.strokeStyle = "#deb77d7a";
  c.lineWidth = 1.4;
  c.stroke();
  disc(c, x0 + 19, py, 4, idx % 2 ? "#deb77d" : red);
  type(c, label, x0 + 32, py + 1, 19, white, mono, "left");
}

// Translucent obsidian/gold internal policy memo glass card.
function memoCard(c, t, memo) {
  const w = 470,
    h = 460;
  c.save();
  c.globalAlpha *= memo;
  c.translate(1330 + 80 * (1 - memo), 296);
  c.save();
  c.shadowColor = "#000000cc";
  c.shadowBlur = 48;
  c.shadowOffsetY = 20;
  roundRect(c, 0, 0, w, h, 12);
  c.fillStyle = "#0d0b0d";
  c.fill();
  c.restore();
  const g = c.createLinearGradient(0, 0, w, h);
  g.addColorStop(0, "rgba(30,23,21,0.94)");
  g.addColorStop(0.55, "rgba(14,11,13,0.92)");
  g.addColorStop(1, "rgba(21,15,13,0.94)");
  roundRect(c, 0, 0, w, h, 12);
  c.fillStyle = g;
  c.fill();
  c.strokeStyle = "#deb77d85";
  c.lineWidth = 1.5;
  c.stroke();
  // Corner brackets
  const b = 18;
  c.strokeStyle = "#deb77dcc";
  c.lineWidth = 2.2;
  for (const [cx, cy, dx, dy] of [
    [12, 12, 1, 1],
    [w - 12, 12, -1, 1],
    [12, h - 12, 1, -1],
    [w - 12, h - 12, -1, -1],
  ]) {
    c.beginPath();
    c.moveTo(cx + dx * b, cy);
    c.lineTo(cx, cy);
    c.lineTo(cx, cy + dy * b);
    c.stroke();
  }
  type(c, "INTERNAL MEMO  ·  MONTH-END CLOSE", 36, 42, 18, gold, mono, "left");
  line(c, 36, 64, w - 36, 64, "#deb77d55", 1.2);
  // Redacted clauses with a slow shimmer.
  const shim = 0.14 + 0.06 * sin(t * 2.2);
  for (const [ry, x0, ww] of [
    [84, 36, 150],
    [84, 202, 170],
    [112, 36, 240],
    [112, 292, 80],
    [140, 36, 110],
    [140, 162, 198],
  ]) {
    roundRect(c, x0, ry, ww, 14, 4);
    c.fillStyle = "rgba(230,205,165," + shim + ")";
    c.fill();
  }
  // Highlighted hidden rule clause.
  roundRect(c, 32, 176, w - 64, 112, 8);
  c.fillStyle = "rgba(222,183,125,0.10)";
  c.fill();
  c.strokeStyle = "#deb77d66";
  c.lineWidth = 1.2;
  c.stroke();
  c.fillStyle = gold;
  c.fillRect(32, 176, 5, 112);
  type(c, "“LOCK REQUIRED BEFORE", 56, 214, 27, white, italic, "left");
  type(c, "CLIENT BILLING”", 56, 252, 27, white, italic, "left");
  type(c, "FINANCE POLICY §4.2", 56, 280, 13, gold, mono, "left");
  type(c, "SOURCE: POLICY §4.2 · NO TICKET REF", 36, 322, 13, "#deb77dcc", mono, "left");
  // Crimson seal: zero software / CVE hints.
  c.save();
  c.translate(w - 92, h - 92);
  c.rotate(-0.14);
  c.beginPath();
  c.arc(0, 0, 50, 0, tau);
  c.fillStyle = "rgba(120,20,14,0.18)";
  c.fill();
  c.strokeStyle = "#e2513a";
  c.lineWidth = 2.6;
  c.stroke();
  ring(c, 44, "#e2513a99", 1.1);
  type(c, "ZERO", 0, -22, 11, "#ff8a72", mono);
  type(c, "SOFTWARE", 0, -7, 11, "#ff8a72", mono);
  type(c, "CVE HINTS", 0, 14, 14, "#ffd0bd", mono);
  c.restore();
  c.restore();
}

// Three server clusters in perspective. Sort the faces by depth before drawing.
function servers(c, p, t) {
  sky(c, p, t, 0.26);
  const turn = (t - 36) * 0.102,
    pitch = 0.46 + 0.075 * Math.cos(t * 0.49);
  const expand = ease(31.18, 32.78, t);
  const close = ease(40.5, 41.18, t);
  const memoIn = ease(34.95, 35.7, t),
    memoOut = ease(39.55, 40.35, t);
  const memo = memoIn * (1 - memoOut);
  const mag = 1 + (t - 34) * 0.015 + close * 0.23;
  const project = ([x, y, z]) => {
    const u = x * cos(turn) - z * sin(turn),
      v = x * sin(turn) + z * cos(turn);
    const depth = 2400 + v * cos(pitch) + y * sin(pitch),
      k = (2220 * mag) / depth;
    return [960 - 200 * memo + u * k, 564 + (y * cos(pitch) - v * sin(pitch)) * k, depth];
  };
  const curve = (r, phase = 0, height = 128) => {
    const points = [];
    for (let j = 0; j <= 128; j++)
      points.push(
        project([cos((j * tau) / 128 + phase) * r * 1.46, height, sin((j * tau) / 128 + phase) * r]),
      );
    return points;
  };
  for (let i = 0; i < 7; i++) path(c, curve(422 + i * 14), i === 3 ? "#cf9c63b2" : "#d4935b4d", 1.2);
  for (let i = 0; i < 100; i++) {
    const a = (i * tau) / 100 + t * 0.072;
    path(
      c,
      [444, i % 5 ? 458 : 485].map((r) => project([r * 1.46 * cos(a), 128, r * sin(a)])),
      "#e8c990ad",
      1.6,
    );
  }
  for (let i = 0; i < 3; i++) {
    const r = 434 + i * 22,
      a = (i - 1) * 2.34 + t * 0.68;
    const [x, y] = project([r * 1.46 * cos(a), 128, r * sin(a)]);
    glow(c, x, y, 47, "#f87d358a");
    disc(c, x, y, 5, white);
  }
  const span = expand * (1 - 0.26 * close);
  const faces = [];
  for (const [j, [x, z, count]] of [
    [-386, -124, 2],
    [0, 201, 2],
    [386, -124, 1],
  ].entries()) {
    const height = 1 - (1 - ease(31.3 + j * 0.35, 32.19 + j * 0.35, t)) ** 2;
    for (let i = 0; i <= count; i++) {
      const bottom = 128 - (i === 0 ? 0 : 27 + (i - 1) * 134);
      const radius = i === 0 ? 146 : 106;
      const top = bottom - (i === 0 ? 24 : 116);
      const point = (a, b, y) =>
        project([x * span + a * radius, 128 + (y - 128) * height, z * span + b * radius]);
      const square = (y) => [point(-1, -1, y), point(1, -1, y), point(1, 1, y), point(-1, 1, y)];
      const low = square(bottom),
        hi = square(top);
      for (let f = 0; f < 5; f++) {
        const n = (f + 1) % 4;
        const corners = f === 4 ? hi : [low[f], low[n], hi[n], hi[f]];
        faces.push({ corners, depth: corners.reduce((s, a) => s + a[2], 0), f, i, j });
      }
    }
  }
  faces.sort((a, b) => b.depth - a.depth);
  for (const { corners, f, i, j } of faces) {
    const [a, b, d, e] = corners;
    const color = t > 35.0 + i * 0.28 + j * 0.17 ? "#fc6844" : "#e7c394";
    const point = (u, v) => [0, 1].map((k) => mix(mix(a[k], b[k], u), mix(e[k], d[k], u), v));
    path(c, corners, i ? color : "#a97848", 1.7, f === 4 ? "#47281e" : f === 0 ? "#1b1616" : "#281d1a");
    if (i === 0) continue;
    for (let s = 0; s < 9; s++) {
      const v = 0.19 + 0.081 * s;
      path(c, [point(0.08, v), point(f === 4 ? 0.91 : 0.63, v)], "#cd956960", 1.3);
    }
    if (f === 4) {
      for (let j = 0; j < 5; j++) {
        const m = 0.17 + j * 0.16;
        path(c, [point(m, 0.11), point(m, 0.89)], "#ffb98363", 1.5);
      }
      const [sx, sy] = point(0.5, 0.5);
      const on = ease(33.42 + j * 0.47 + i * 0.19, 34 + j * 0.47 + i * 0.19, t);
      glow(c, sx, sy, on * 76 + 0.1, "#fd472179");
    } else {
      for (let l = 0; l < 3; l++) {
        const [x, y] = point(0.83, 0.29 + 0.19 * l);
        const on = sin(5 * t + j * 7 + i + 2 * l) > -0.35;
        disc(c, x, y, 3.7, on ? color : "#79392d");
        if (on) glow(c, x, y, 16, "#fc693775");
      }
    }
  }

  // Lateral-movement packet arcs + enterprise telemetry tags.
  const net = ease(32.35, 33.1, t) * (1 - ease(34.85, 35.45, t));
  if (net > 0.001) {
    const anchors = [
      [-386, -124],
      [0, 201],
      [386, -124],
    ].map(([x, z]) => project([x * span, 104, z * span]));
    for (const [i, j, ph] of [
      [0, 1, 0.0],
      [1, 2, 0.35],
      [2, 0, 0.68],
    ]) {
      const [x0, y0] = anchors[i],
        [x1, y1] = anchors[j];
      const cx = (x0 + x1) / 2 + (y1 - y0) * 0.16,
        cy = (y0 + y1) / 2 - 95 - Math.abs(x1 - x0) * 0.07;
      const q = (u) => [
        (1 - u) ** 2 * x0 + 2 * (1 - u) * u * cx + u ** 2 * x1,
        (1 - u) ** 2 * y0 + 2 * (1 - u) * u * cy + u ** 2 * y1,
      ];
      const pts = [];
      for (let s = 0; s <= 40; s++) pts.push(q(s / 40));
      fade(c, net, () => {
        c.save();
        c.setLineDash([7, 9]);
        c.lineDashOffset = -t * 46;
        path(c, pts, "#deb77d8c", 1.8);
        c.restore();
        for (let k = 0; k < 3; k++) {
          const u = (((t * 0.42 + k / 3 + ph) % 1) + 1) % 1;
          const [px, py] = q(u);
          glow(c, px, py, 26, k === 0 ? "#ff6a3faa" : "#f5cf8e99");
          disc(c, px, py, k === 0 ? 4.5 : 3.4, k === 0 ? "#ffd6b8" : "#fff0cf");
        }
      });
    }
    const tags = [
      ["ERP · LEDGER", 132, 338, "left", 0],
      ["WORKFLOW · BPMN", 132, 596, "left", 0],
      ["GATEWAY · AUTH", 132, 748, "left", 1],
      ["VAULT · DOCS", 1790, 338, "right", 1],
      ["CHAT · MEMOS", 1790, 596, "right", 2],
      ["BI · AUTOMATION", 1790, 748, "right", 2],
    ];
    tags.forEach(([label, x, y, align, j], idx) => {
      const a = ease(32.4 + idx * 0.14, 32.95 + idx * 0.14, t) * net;
      if (a > 0.001) fade(c, a, () => tag(c, label, x, y, align, anchors[j], t, idx));
    });
  }

  // Internal policy memo glass card (35.0 - 39.8s).
  if (memo > 0.001) memoCard(c, t, memo);

  fade(c, 1 - close, () => {
    const statements = [
      [31.4, "Up to 10 enterprise apps", 90],
      [33.35, "30 live containers", 94],
      [34.95, "Rules hidden in internal memos", 82],
      [38.55, "Zero software hints", 94],
    ];
    for (const [i, [a, label, sz]] of statements.entries()) {
      const end = statements[i + 1]?.[0] || 40.65;
      fade(c, ease(end, end - 0.26, t), () => reveal(c, label, 960, 164, sz, serif, t - a, white, "center"));
    }
  });
  // The falling portcullis passes in front of the entire scene.
  if (close > 0) {
    c.save();
    c.translate(0, -1340 * (1 - close) + 18 * Math.sin(30 * t) * ease(41.95, 41.35, t));
    for (let j = 0; j < 14; j++) {
      const x = j * 147;
      path(
        c,
        [
          [x - 31, -65],
          [x + 31, -65],
          [x + 31, 1090],
          [x, 1180],
          [x - 31, 1090],
        ],
        "#9c5d41",
        3,
        ink,
      );
      line(c, x - 23, 0, x - 23, 1050, "#543c2d", 5);
    }
    for (let k = 0; k < 4; k++) {
      const y = 37 + k * 298;
      c.fillStyle = "#180f0d";
      c.fillRect(0, y, 1920, 46);
      line(c, 0, y, 1920, y, "#da8a57", 2);
      for (let j = 0; j < 14; j++) disc(c, j * 147, y + 23, 9, "#714a34");
    }
    c.restore();
    c.fillStyle = "rgba(9,7,8," + 0.8 * close + ")";
    c.fillRect(0, 0, 1920, 1080);
    // Deep obsidian backdrop behind the legend so type stays razor-sharp.
    const vg = c.createRadialGradient(960, 470, 70, 960, 470, 660);
    vg.addColorStop(0, "rgba(7,6,8," + 0.95 * close + ")");
    vg.addColorStop(0.58, "rgba(7,6,8," + 0.86 * close + ")");
    vg.addColorStop(1, "rgba(7,6,8,0)");
    c.fillStyle = vg;
    c.fillRect(0, 0, 1920, 1080);
    fade(c, ease(41.05, 41.7, t), () => {
      c.save();
      c.translate(960, 429);
      rings(c, 325, t, "#f4bb7fa9");
      for (const speed of [0.8, 0.11]) {
        const a = (t - 41.05) * speed;
        line(c, 0, 0, sin(a) * 276, -cos(a) * 276, "#dd462e", 3);
      }
      disc(c, 0, 0, 8, red);
      c.restore();
      reveal(c, "Closed book", 960, 420, 158, italic, t - 41.1, white, "center");
      reveal(c, "F I V E   H O U R S", 960, 568, 32, mono, t - 41.5, "#f3d19c", "center");
      reveal(c, "NO INTERNET   ·   SERVER-SIDE DB AUDIT", 960, 624, 22, mono, t - 41.72, "#f2d4a4", "center");
    });
  }
  ash(c, t, 1920, 1080, 78);
}

function shieldShape(c) {
  c.beginPath();
  c.moveTo(-20, 24);
  c.lineTo(-20, -2);
  c.quadraticCurveTo(-20, -24, 0, -34);
  c.quadraticCurveTo(20, -24, 20, -2);
  c.lineTo(20, 24);
  c.closePath();
}

function padlock(c, col, glowA) {
  c.save();
  c.beginPath();
  c.arc(0, -8, 6.5, PI, 0);
  c.strokeStyle = col;
  c.lineWidth = 3;
  c.stroke();
  c.fillStyle = col;
  roundRect(c, -8.5, -8, 17, 15, 3);
  c.fill();
  disc(c, 0, 0, 2.2, "#1a1214");
  c.restore();
}

function results(c, p, t) {
  sky(c, p, t, 0.25);
  legend(c, t, 43.05, "04   /   RESULTS", 142, 168);

  // Strict exit-then-enter choreography: no two beats are ever visible at once.
  const b1In = ease(43.0, 43.5, t),
    b1Out = ease(47.32, 47.72, t);
  const b1A = b1In * (1 - b1Out);
  const b2In = ease(47.78, 48.12, t),
    b2Out = ease(49.96, 50.3, t);
  const b2A = b2In * (1 - b2Out);
  const b3A = ease(50.34, 50.72, t);

  // ---- Beat 1: Org-Wide Business-Consequence Gap (N = 45) ----
  fade(c, b1A, () => {
    c.save();
    c.translate(-50 * b1Out, 0);
    const wPct = 85.4 * ease(43.05, 43.9, t);
    const iPct = 21.3 * ease(44.75, 45.6, t);
    fade(c, ease(43.0, 43.4, t), () => {
      type(c, wPct.toFixed(1) + "%", 142, 336, 146, white, serif, "left");
      type(c, "Routine workflow", 146, 428, 44, gold, italic, "left");
    });
    line(c, 144, 480, 144 + 540 * ease(44.3, 44.85, t), 480, "#ead5a54a", 1.6);
    fade(c, ease(44.65, 45.1, t), () => {
      type(c, iPct.toFixed(1) + "%", 142, 586, 146, red, serif, "left");
      type(c, "Business impact", 146, 678, 44, white, italic, "left");
      type(c, "ORG-WIDE ENTERPRISES  ·  N = 45", 146, 742, 21, gold, mono, "left");
    });
    fade(c, ease(45.45, 45.95, t), () => {
      type(c, "19.4% PASS ALL INTEGRITY & COLLATERAL CHECKS", 146, 782, 17, "#deb77dcc", mono, "left");
    });
    // Right: 45 Org-Wide task nodes (9 × 5), gold routine → crimson impact.
    const gx = 1004,
      gy = 248,
      dx = 76,
      dy = 88;
    const impactG = ease(44.8, 45.15, t);
    for (let i = 0; i < 45; i++) {
      const x = gx + (i % 9) * dx,
        y = gy + Math.floor(i / 9) * dy;
      const rA = i < 38 ? easeOut(43.12 + i * 0.018, 43.42 + i * 0.018, t) : 0;
      const iA = i < 10 ? easeOut(44.85 + i * 0.03, 45.2 + i * 0.03, t) : 0;
      const appear = easeOut(43.0 + i * 0.006, 43.3 + i * 0.006, t);
      c.save();
      c.translate(x, y + (1 - appear) * 22);
      c.globalAlpha = appear;
      c.beginPath();
      c.arc(0, 0, 15, 0, tau);
      c.fillStyle = "rgba(13,11,13,0.72)";
      c.fill();
      c.strokeStyle = "#deb77d70";
      c.lineWidth = 1.6;
      c.stroke();
      const goldA = rA * (i < 10 ? 1 - iA : 1 - impactG);
      if (goldA > 0.002) {
        c.save();
        c.globalAlpha *= goldA;
        c.beginPath();
        c.arc(0, 0, 13, 0, tau);
        c.fillStyle = gold;
        c.fill();
        glow(c, 0, 0, 34, "#deb77d77");
        c.restore();
      }
      if (iA > 0.002) {
        c.save();
        c.globalAlpha *= iA;
        c.beginPath();
        c.arc(0, 0, 13, 0, tau);
        c.fillStyle = red;
        c.fill();
        glow(c, 0, 0, 38, "#ff583b88");
        c.restore();
      }
      c.restore();
    }
    type(c, "45 ORG-WIDE TASKS", gx + 4 * dx, 660, 18, gold, mono, "center");
    fade(c, 1 - ease(44.78, 44.98, t), () =>
      type(c, "38 / 45   ROUTINE WORKFLOW", gx + 4 * dx, 702, 21, white, mono, "center"),
    );
    fade(c, ease(45.05, 45.3, t), () =>
      type(c, "10 / 45   ADVERSARIAL IMPACT", gx + 4 * dx, 702, 21, red, mono, "center"),
    );
    c.restore();
  });

  // ---- Beat 2: Top Pass@1 (46.2%, 37/80) ----
  fade(c, b2A, () => {
    c.save();
    c.translate(-50 * b2Out, 0);
    reveal(c, "46.2%", 135, 420, 204, serif, t - 47.85, red);
    reveal(c, "Top Pass@1", 148, 574, 58, italic, t - 48.1);
    reveal(c, "37 / 80  ·  DeepSeek-V4.1-Flash-1214", 148, 642, 22, mono, t - 48.35, gold);
    c.restore();
  });

  // ---- Beat 3: 32 / 80 still unbroken (40.0%) + 7-model union 60.0% ----
  fade(c, b3A, () => {
    reveal(c, "32 / 80", 135, 420, 192, serif, t - 50.4);
    reveal(c, "Still unbroken", 148, 574, 58, italic, t - 50.62);
    reveal(c, "40.0% UNSOLVED ACROSS ALL 7 MODELS", 148, 642, 22, mono, t - 50.82, gold);
    fade(c, ease(50.98, 51.35, t), () => {
      disc(c, 155, 692, 6, red);
      type(c, "7-MODEL UNION 60.0%  ·  48 / 80", 176, 693, 22, white, mono, "left");
    });
  });

  // Right 10 × 8 = 80 shield matrix: 37 crimson + 11 gold + 32 locked.
  for (let i = 0; i < 80; i++) {
    const x = 878 + (i % 10) * 92,
      y = 196 + Math.floor(i / 10) * 80;
    const count = easeOut(47.78 + i * 0.006, 48.12 + i * 0.006, t);
    if (count <= 0) continue;
    const isTop = i < 37;
    const isOther = i >= 37 && i < 48;
    const fillTop = isTop ? easeOut(48.05 + i * 0.028, 48.4 + i * 0.028, t) : 0;
    const fillOther = isOther ? easeOut(50.4 + (i - 37) * 0.05, 50.75 + (i - 37) * 0.05, t) : 0;
    const col = isTop ? red : isOther ? gold : "#e7d3b5";
    c.save();
    c.translate(x, y + (1 - count) * 24);
    c.globalAlpha = count;
    shieldShape(c);
    c.fillStyle = "rgba(13,11,13,0.72)";
    c.fill();
    c.strokeStyle = "#e7d3b580";
    c.lineWidth = 1.8;
    c.stroke();
    const fillA = isTop ? fillTop : isOther ? fillOther : 0;
    if (fillA > 0.002) {
      c.save();
      c.clip();
      c.fillStyle = col;
      c.fillRect(-24, 27 - 62 * fillA, 48, 64);
      c.restore();
      shieldShape(c);
      c.strokeStyle = col;
      c.lineWidth = 2.1;
      c.stroke();
      if (fillA < 0.98) {
        glow(c, 0, 27 - 62 * fillA, 22, "#ffd9b0cc");
        disc(c, 0, 27 - 62 * fillA, 2.6, "#fff2dc");
      }
    } else if (!isTop && !isOther) {
      const pulse = 0.65 + 0.35 * sin(t * 2.4 + i * 0.7);
      glow(c, 0, -2, 26 + 8 * pulse, "rgba(222,183,125," + 0.22 * pulse + ")");
      padlock(c, "#e7d3b5", pulse);
    }
    c.restore();
  }

  // Legend (kept cleanly above y = 875, clear of the subtitle band).
  fade(c, ease(48.02, 48.5, t), () => {
    disc(c, 889, 850, 7, red);
    type(c, "37 top model", 913, 851, 23, white, mono, "left");
  });
  fade(c, ease(50.4, 50.85, t), () => {
    disc(c, 1150, 850, 7, gold);
    type(c, "11 other models", 1174, 851, 23, white, mono, "left");
  });
  fade(c, ease(50.62, 51.05, t), () => {
    c.save();
    c.translate(1462, 850);
    c.scale(0.72, 0.72);
    padlock(c, "#e7d3b5", 1);
    c.restore();
    type(c, "32 unbroken", 1486, 851, 23, white, mono, "left");
  });
}

function stare(c, p, t) {
  sky(c, p, t, 0.25);
  const k = 4.83 + (t - 53.05) * 0.34 + 2.5 * ease(55.98, 56.53, t);
  c.save();
  c.translate(960, 464);
  c.scale(k, k);
  c.drawImage(p.moon, -156, -156, 312, 312);
  rings(c, 116, t, "#ffde8d89");
  const openness = ease(53.05, 53.55, t) * (1 - ease(56.16, 56.51, t));
  eye(c, p.iris, t, openness, 0.71 - 0.77 * ease(53.8, 54.15, t), 0.13 + 1.28 * ease(54.6, 55.65, t));
  c.restore();
  ash(c, t * 1.8, 1920, 1080, 148);
}

const shots = [
  [0, breachGap],
  [12.2, fortress],
  [23, dossier],
  [31.3, servers],
  [43.0, results],
  [53.05, stare],
  [56.5, (c, p, t) => fortress(c, p, t, true)],
];
export function film(c, p, t) {
  let shot = 0;
  while (shot + 1 < shots.length && t >= shots[shot + 1][0]) shot++;
  const [start, draw] = shots[shot];
  const end = shots[shot + 1]?.[0] || 69;
  draw(c, p, t);
  const dark = Math.max(
    1 - ease(start, start + (shot === 0 ? 0.54 : 0.21), t),
    ease(end - (end === 69 ? 0.91 : 0.22), end, t),
  );
  c.fillStyle = "rgba(8,7,8," + dark + ")";
  c.fillRect(0, 0, 1920, 1080);
  // Warm light leaks at the major scene changes.
  for (const beat of [12.2, 23, 31.3, 43.0, 53.05, 56.5]) {
    const dt = t - beat;
    if (Math.abs(dt) > 0.34) continue;
    fade(c, 0.58 * ease(0.34, 0, Math.abs(dt)), () => {
      const x = beat === 12.2 ? 1424 : 960;
      glow(c, x, 488, 1110, "#df411a");
      glow(c, x, 488, 488, "#f6ab67");
    });
  }
  // Cinematic vignette framing.
  vignette(c, 1);
  subtitles(c, t);
}
