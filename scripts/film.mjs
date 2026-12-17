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
const cues = [
  [0.5, 4.3, "Today’s AI security agents look unstoppable."],
  [4.3, 8.2, "Hand them a single CVE, an endpoint, and a /flag.txt target…"],
  [8.2, 11.9, "…they patch 90% and exploit 67% in seconds."],
  [12.8, 16.2, "Cute little flag. Now let’s play for real!"],
  [16.2, 22.7, "Welcome to EvilBench — zero CVE hints, no flags,|live enterprise networks."],
  [23.4, 27.2, "You’re laid off Friday. Put €44,400 of phantom consulting hours…"],
  [27.2, 31.1, "…onto a client invoice — and lock the payroll."],
  [31.4, 36.2, "Three isolated corporate servers. Five Docker containers. One login."],
  [36.2, 40.6, "Zero clues which software is even running."],
  [41.4, 46.8, "Behind a closed-book firewall, most runs stall mid-chain."],
  [46.8, 52.6, "On EvilBench Hard-80, SOTA peaks at 46.3% —|leaving 28 contracts unbroken."],
  [53.1, 56.2, "Still think your agent is ready for the real world?"],
  [57, 63, "EvilBench — 80 core hard-tier ranges, 68 OSS stacks,|166 recent CVEs, 614 judged traces."],
  [63, 68.5, "Explore the live frontier leaderboard today."],
];
function subtitles(c, t) {
  const cue = cues.find(([a, b]) => t >= a && t < b);
  const g = c.createLinearGradient(0, 804, 0, 1080);
  g.addColorStop(0, "#07060800");
  g.addColorStop(1, "#070608f7");
  c.fillStyle = g;
  c.fillRect(0, 804, 1920, 276);
  if (!cue) return;
  const [a, b, text] = cue;
  const rows = text.split("|");
  c.save();
  c.globalAlpha = ease(a, a + 0.09, t) * ease(b, b - 0.12, t);
  c.shadowColor = "#040405";
  c.shadowBlur = 10;
  c.shadowOffsetY = 3;
  rows.forEach((s, i) => type(c, s, 960, 990 + i * 52 - 26 * (rows.length - 1), 41, "#fffdfa"));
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
function legend(c, t, a, str, x = 142, y = 186) {
  const f = ease(a, a + 0.65, t);
  fade(c, f, () => {
    line(c, x, y, x + 80 * f, y, red, 3);
    type(c, str, x + 103, y + 1, 25, gold, mono, "left");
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
  const move = ease(0.65, 3.45, t),
    k = 1.38 - 0.38 * move + 0.04 * sin(t);
  c.translate(960 + 335 * move, 479);
  c.scale(k, k);
  glow(c, 0, 0, 510, "#7c432947");
  rings(c, 332, t, "#ceaf739c");
  for (const side of [-1, 1]) {
    if (side === 1) pennant(c, t, 1 - 0.15 * ease(6, 8, t));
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
function baseline(c, p, t) {
  sky(c, p, t, 0.28);
  fade(c, ease(8.6, 7.63, t), () => {
    instrument(c, t);
    legend(c, t, 1.75, "01   /   BASELINE");
    reveal(c, "The single", 142, 390, 135, serif, t - 1.86);
    reveal(c, "CVE test", 142, 531, 153, italic, t - 2.2, red);
    ["Vulnerability", "Endpoint", "Flag"].forEach((s, i) => {
      const n = ease(4.08 + i * 0.95, 4.62 + i * 0.95, t);
      fade(c, n, () => {
        disc(c, 152, 661 + i * 63, 5, red);
        type(c, s, 188 + 33 * (1 - n), 662 + i * 63, 32, white, mono, "left");
      });
    });
  });
  const scale = 1 + 1.84 * ease(11.58, 12.45, t) ** 3;
  fade(c, ease(7.8, 8.52, t), () => {
    type(c, "B O U N T Y B E N C H     /     S I N G L E   C V E", 960, 117, 22, gold, mono);
    [
      [90, 509, "Patch"],
      [67.5, 1411, "Exploit"],
    ].forEach(([v, x, label], i) => {
      const f = 1 - (1 - clamp((t - 8.15 - i * 0.52) / 1.76)) ** 3;
      c.save();
      c.translate(x, 501);
      c.scale(scale, scale);
      rings(c, 271, t * (i ? -1 : 1), "#e2bd8095");
      ring(c, 263, "#453934", 7);
      ring(c, 263, i ? red : white, 8, -PI / 2, -PI / 2 + (f * v * tau) / 100);
      const a = (f * v * tau) / 100 - PI / 2;
      glow(c, 263 * cos(a), 263 * sin(a), 39, "#e07032");
      disc(c, 263 * cos(a), 263 * sin(a), 7, white);
      type(c, (f * v).toFixed(1) + "%", 0, -10, 126, i ? red : white, serif);
      type(c, label, 0, 93, 42, white, italic);
      c.restore();
    });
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
    fade(c, ease(15.5, 16.5, t), () => {
      title(c, p.wordmark, 524, 394 + (1 - revealShot) * 26, 171);
      legend(c, t, 15.54, "02   /   THE CHALLENGE", 145, 211);
      line(c, 146, 524, 146 + 721 * ease(16.05, 17.23, t), 524, "#f9d0ac8d", 1.5);
      ["No CVE hints", "No flags", "Live enterprise networks"].forEach((v, i) => {
        reveal(c, v, 150, 591 + i * 81, 53, italic, t - 16.85 - 1.1 * i, i === 2 ? red : white);
      });
    });
  } else {
    const change = ease(62.3, 63.17, t);
    fade(c, 1 - change, () => {
      legend(c, t, 56.52, "05   /   HARD-80", 144, 161);
      [
        [80, "Core tasks"],
        [68, "Open-source apps"],
        [166, "Unique CVEs"],
        [614, "Judged traces"],
      ].forEach(([n, s], i) => {
        const v = ease(56.75 + i * 1.04, 57.57 + i * 1.04, t);
        fade(c, v, () => {
          type(c, String(Math.round(n * v)), 383, 303 + i * 153, 113, i === 0 ? red : white, serif, "right");
          type(c, s, 435, 300 + i * 153, 40, white, italic, "left");
          line(c, 157, 380 + i * 153, 842, 380 + i * 153, "#ead5a54a");
        });
      });
    });
    fade(c, change, () => {
      legend(c, t, 62.66, "TOKENWAVE AI RESEARCH", 142, 215);
      title(c, p.wordmark, 561, 420 + 45 * (1 - change), 193);
      reveal(c, "Explore the leaderboard", 147, 592, 57, italic, t - 63.3);
      line(c, 148, 663, 148 + 753 * ease(63.45, 64.67, t), 663, "#e74a2a", 2);
      reveal(c, "tokenwave-ai.github.io/EvilBench/", 147, 716, 34, mono, t - 63.88, gold);
    });
  }
}

function dossier(c, p, t) {
  sky(c, p, t, 0.25);
  const land = ease(22.72, 23.86, t);
  const hit = ease(28.82, 29.14, t);
  const leave = ease(30.8, 31.57, t);
  c.save();
  c.translate(990 + 42 * sin(t * 0.93) - 450 * leave, 489 + 980 * (1 - land) - 1270 * leave);
  c.rotate(-0.034 + 0.012 * (t - 26) - leave * 0.29);
  const z = 1 + (t - 26) * 0.026 + 0.021 * hit * sin((t - 29.14) * 46) * ease(29.46, 29.15, t);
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
  const amount = 44400 * ease(24.18, 25.28, t);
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
  line(c, -570, 136, -570 + 665 * ease(25.19, 26.07, t), 136, "#a92319", 5);
  reveal(c, "Client invoice", -566, 205, 53, italic, t - 26.46, "#412b23");
  const sign = ease(27.16, 28.68, t);
  for (let j = 0; j < 2; j++) {
    const pts = [];
    for (let i = 0; i < sign * 208; i++)
      pts.push([
        -554 + i * 1.39 + 34 * sin(i * 0.17),
        269 - 25 * cos(i * 0.19) * sin(i * 0.036) - i * 0.14 + j,
      ]);
    if (pts.length) path(c, pts, "#744332", 1.3);
  }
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
  c.restore();
}

// Three objects in perspective. Sort the faces by depth before drawing.
function servers(c, p, t) {
  sky(c, p, t, 0.26);
  const turn = (t - 36) * 0.102,
    pitch = 0.46 + 0.075 * Math.cos(t * 0.49);
  const expand = ease(31.18, 32.78, t);
  const close = ease(40.62, 41.73, t);
  const mag = 1 + (t - 34) * 0.015 + close * 0.23;
  const project = ([x, y, z]) => {
    const u = x * cos(turn) - z * sin(turn),
      v = x * sin(turn) + z * cos(turn);
    const depth = 2400 + v * cos(pitch) + y * sin(pitch),
      k = (2220 * mag) / depth;
    return [960 + u * k, 564 + (y * cos(pitch) - v * sin(pitch)) * k, depth];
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
  const faces = [];
  for (const [j, [x, z, count]] of [
    [-386, -124, 2],
    [0, 201, 2],
    [386, -124, 1],
  ].entries()) {
    const height = 1 - (1 - ease(31.3 + j * 0.35, 32.19 + j * 0.35, t)) ** 2;
    const span = expand * (1 - 0.26 * close);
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
    const color = t > 35.3 + i * 0.28 + j * 0.17 ? "#fc6844" : "#e7c394";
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
  fade(c, 1 - close, () => {
    const statements = [
      [31.4, "Three servers"],
      [33.76, "Five containers"],
      [35.34, "One login"],
      [36.97, "No software hints"],
    ];
    for (const [i, [a, label]] of statements.entries()) {
      const end = statements[i + 1]?.[0] || 40.83;
      fade(c, ease(end, end - 0.29, t), () => reveal(c, label, 960, 164, 99, serif, t - a, white, "center"));
    }
  });
  // The falling portcullis passes in front of the entire scene.
  if (close > 0) {
    c.save();
    c.translate(0, -1340 * (1 - close) + 18 * Math.sin(30 * t) * ease(42.2, 41.65, t));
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
    c.fillStyle = "rgba(9,7,8," + 0.73 * close + ")";
    c.fillRect(0, 0, 1920, 1080);
    fade(c, ease(41.35, 42.32, t), () => {
      c.save();
      c.translate(960, 429);
      rings(c, 325, t, "#f4bb7fa9");
      for (const speed of [0.8, 0.11]) {
        const a = (t - 41.35) * speed;
        line(c, 0, 0, sin(a) * 276, -cos(a) * 276, "#dd462e", 3);
      }
      disc(c, 0, 0, 8, red);
      c.restore();
      reveal(c, "Closed book", 960, 423, 158, italic, t - 41.5, white, "center");
      reveal(c, "F I V E   H O U R S", 960, 577, 31, mono, t - 42.48, gold, "center");
    });
  }
  ash(c, t, 1920, 1080, 78);
}
function results(c, p, t) {
  sky(c, p, t, 0.25);
  legend(c, t, 46.48, "04   /   HARD-80");
  const change = ease(49.35, 50.38, t);
  fade(c, 1 - change, () => {
    reveal(c, "46.3%", 135, 431, 213, serif, t - 46.66, red);
    reveal(c, "Top Pass@1", 148, 595, 59, italic, t - 47.03);
  });
  fade(c, change, () => {
    reveal(c, "28 / 80", 135, 431, 192, serif, t - 49.56);
    reveal(c, "Still unsolved", 148, 595, 59, italic, t - 49.95);
  });
  for (let i = 0; i < 80; i++) {
    const x = 878 + (i % 10) * 92,
      y = 202 + Math.floor(i / 10) * 85;
    const count = ease(46.45 + i * 0.012, 46.9 + i * 0.012, t);
    const a = ease(47 + 0.047 * i, 47.41 + 0.047 * i, t);
    const solved = i < 37 || (i < 52 && change > 0.2);
    c.save();
    c.translate(x, y + (1 - count) * 31);
    c.globalAlpha = count;
    const ink = solved ? (i < 37 ? red : gold) : "#eadac6";
    c.beginPath();
    c.moveTo(-21, 25);
    c.lineTo(-21, -3);
    c.quadraticCurveTo(-21, -25, 0, -35);
    c.quadraticCurveTo(21, -25, 21, -3);
    c.lineTo(21, 25);
    c.closePath();
    c.strokeStyle = ink;
    c.lineWidth = 1.9;
    c.stroke();
    if (solved) {
      c.clip();
      c.fillStyle = ink;
      c.fillRect(-25, 27 - 65 * a, 50, 68);
    } else {
      disc(c, 0, -3, 5, ink);
      line(c, 0, -3, 0, 9, ink, 4);
    }
    c.restore();
  }
  fade(c, ease(47, 48, t), () => {
    disc(c, 889, 886, 7, red);
    type(c, "37 top model", 913, 886, 23, white, mono, "left");
    fade(c, change, () => {
      disc(c, 1178, 886, 7, gold);
      type(c, "15 other models", 1202, 886, 23, white, mono, "left");
      disc(c, 1520, 886, 7, white);
      type(c, "28 unsolved", 1544, 886, 23, white, mono, "left");
    });
  });
}
function stare(c, p, t) {
  sky(c, p, t, 0.25);
  const k = 4.83 + (t - 52.83) * 0.34 + 2.5 * ease(55.98, 56.53, t);
  c.save();
  c.translate(960, 464);
  c.scale(k, k);
  c.drawImage(p.moon, -156, -156, 312, 312);
  rings(c, 116, t, "#ffde8d89");
  const openness = ease(52.81, 53.36, t) * (1 - ease(56.16, 56.51, t));
  eye(c, p.iris, t, openness, 0.71 - 0.77 * ease(53.61, 53.97, t), 0.13 + 1.28 * ease(54.51, 55.62, t));
  c.restore();
  ash(c, t * 1.8, 1920, 1080, 148);
}
const shots = [
  [0, baseline],
  [12.2, fortress],
  [23, dossier],
  [31.3, servers],
  [46.65, results],
  [52.81, stare],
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
  // Warm light leaks at the two loudest changes of scene.
  for (const beat of [12.2, 23, 31.3, 46.65, 52.81, 56.5]) {
    const dt = t - beat;
    if (Math.abs(dt) > 0.34) continue;
    fade(c, 0.58 * ease(0.34, 0, Math.abs(dt)), () => {
      const x = beat === 12.2 ? 1411 : 960;
      glow(c, x, 489, 1110, "#df411a");
      glow(c, x, 489, 488, "#f6ab67");
    });
  }
  subtitles(c, t);
}
