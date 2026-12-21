// Browser-side frame painter for Horor Nusantara 2D.
// Loaded into the page by renderer.mjs; exposes window.renderFrame(state).
//
// CPU-safe by design: flat silhouettes, a few radial gradients for fog and light,
// no canvas filters, no blur, no particle systems. Every random value comes from a
// seeded RNG keyed by (seed, cutscene id, frame) so renders are reproducible and
// resumable across browser restarts.
(function () {
  const TAU = Math.PI * 2;
  const INK = '#030305';

  // ---------- deterministic randomness ----------
  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function hashKey(seed, key, n) {
    let h = (seed >>> 0) ^ 0x811c9dc5;
    for (let i = 0; i < key.length; i++) h = Math.imul(h ^ key.charCodeAt(i), 16777619);
    return (h ^ Math.imul((n | 0) + 1, 2654435761)) >>> 0;
  }
  const rand = (seed, key, n) => mulberry32(hashKey(seed, key, n))();
  // Smooth 1D value noise in [0,1]: interpolates seeded values between integer steps.
  function noise(seed, key, x) {
    const i = Math.floor(x), f = x - i;
    const a = rand(seed, key, i), b = rand(seed, key, i + 1);
    const s = f * f * (3 - 2 * f);
    return a + (b - a) * s;
  }

  const lerp = (a, b, t) => a + (b - a) * t;
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const ease = (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2);
  const range = (v, t, def) => (Array.isArray(v) ? lerp(v[0], v[1], ease(t)) : v ?? def);
  // 0 outside [a,b], rising to 1 in the middle of the window.
  const bump = (t, a, b) => (t < a || t > b ? 0 : Math.sin(((t - a) / (b - a)) * Math.PI));

  // ---------- shared painters ----------
  function sky(ctx, W, H, top, bottom) {
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, top);
    g.addColorStop(1, bottom);
    ctx.fillStyle = g;
    ctx.fillRect(-W, -H, W * 3, H * 3);
  }

  function moon(ctx, x, y, r, alpha) {
    const g = ctx.createRadialGradient(x, y, r * 0.2, x, y, r * 3);
    g.addColorStop(0, `rgba(228,228,231,${0.18 * alpha})`);
    g.addColorStop(1, 'rgba(228,228,231,0)');
    ctx.fillStyle = g;
    ctx.fillRect(x - r * 3, y - r * 3, r * 6, r * 6);
    ctx.fillStyle = `rgba(212,212,216,${0.55 * alpha})`;
    ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill();
  }

  // A few large, slow-drifting radial blobs: reads as fog without any blur filter.
  function fog(ctx, W, H, s, strength) {
    const blobs = 4;
    for (let i = 0; i < blobs; i++) {
      const bx = (rand(s.seed, 'fogx', i) * 1.4 - 0.2) * W + Math.sin(s.time * 0.15 + i * 1.7) * 60;
      const by = H * (0.35 + rand(s.seed, 'fogy', i) * 0.5);
      const r = H * (0.25 + rand(s.seed, 'fogr', i) * 0.2);
      const g = ctx.createRadialGradient(bx, by, 0, bx, by, r);
      g.addColorStop(0, `rgba(30,32,44,${0.32 * strength})`);
      g.addColorStop(1, 'rgba(30,32,44,0)');
      ctx.fillStyle = g;
      ctx.fillRect(bx - r, by - r, r * 2, r * 2);
    }
  }

  // Rain: fixed seeded streaks scrolled by time. ~70 strokes in one path.
  function rain(ctx, W, H, s, count, alpha) {
    ctx.strokeStyle = `rgba(161,161,170,${alpha})`;
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    for (let i = 0; i < count; i++) {
      const x0 = rand(s.seed, 'rainx', i) * (W + 200) - 100;
      const len = 30 + rand(s.seed, 'rainl', i) * 40;
      const speed = 900 + rand(s.seed, 'rains', i) * 500;
      const y = ((rand(s.seed, 'rainy', i) * (H + 200) + s.time * speed) % (H + 200)) - 100;
      ctx.moveTo(x0, y);
      ctx.lineTo(x0 - len * 0.18, y + len);
    }
    ctx.stroke();
  }

  // Rumah Gadang silhouette: stilted body under a saddle roof with curved gonjong spires.
  function rumahGadang(ctx, cx, baseY, w, opts = {}) {
    const h = w * 0.32;
    const bodyTop = baseY - h;
    const x0 = cx - w / 2, x1 = cx + w / 2;
    ctx.fillStyle = INK;
    // stilts
    for (let i = 0; i <= 6; i++) ctx.fillRect(x0 + 20 + i * ((w - 50) / 6), baseY, 7, w * 0.07);
    // body (slightly wider at the top, like the real house)
    ctx.beginPath();
    ctx.moveTo(x0 + 18, baseY); ctx.lineTo(x1 - 18, baseY);
    ctx.lineTo(x1, bodyTop); ctx.lineTo(x0, bodyTop); ctx.closePath(); ctx.fill();
    // roof: spires at the ends and two inner ones, sagging between them
    // Built as a band: a ridge line that sweeps up into sharp horns, and an eave
    // line under it that tapers to nothing at each horn tip.
    const spires = [x0 - w * 0.1, cx - w * 0.2, cx + w * 0.2, x1 + w * 0.1];
    const tipY = [bodyTop - w * 0.58, bodyTop - w * 0.46, bodyTop - w * 0.46, bodyTop - w * 0.58];
    const ridge = [], eave = [];
    const steps = 18;
    for (let i = 0; i < spires.length - 1; i++) {
      const ax = spires[i], ay = tipY[i], bx = spires[i + 1], by = tipY[i + 1];
      // control point low and near the middle: steep rise into each horn
      const qx = (ax + bx) / 2, qy = bodyTop + w * (i === 1 ? 0.16 : 0.2);
      for (let k = i === 0 ? 0 : 1; k <= steps; k++) {
        const u = k / steps, iu = 1 - u;
        const x = iu * iu * ax + 2 * iu * u * qx + u * u * bx;
        const y = iu * iu * ay + 2 * iu * u * qy + u * u * by;
        const taper = Math.pow(Math.min(u, 1 - u) * 2, 0.6);
        ridge.push([x, y]);
        eave.push([x, y + w * 0.17 * taper + 2]);
      }
    }
    ctx.beginPath();
    ctx.moveTo(ridge[0][0], ridge[0][1]);
    for (const [x, y] of ridge) ctx.lineTo(x, y);
    for (let i = eave.length - 1; i >= 0; i--) ctx.lineTo(eave[i][0], eave[i][1]);
    ctx.closePath();
    ctx.fill();
    // solid roof mass over the body: only the outer horns stand free
    ctx.save();
    ctx.beginPath(); ctx.rect(x0, -1e4, w, bodyTop + 2 + 1e4); ctx.clip();
    ctx.beginPath();
    ctx.moveTo(ridge[0][0], bodyTop + 2);
    for (const [x, y] of ridge) ctx.lineTo(x, y);
    ctx.lineTo(ridge[ridge.length - 1][0], bodyTop + 2);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
    // faint moonlit rim along the ridge so the horns read against the sky
    ctx.strokeStyle = 'rgba(161,161,170,0.28)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(ridge[0][0], ridge[0][1]);
    for (const [x, y] of ridge) ctx.lineTo(x, y);
    ctx.stroke();
    // lit windows
    if (opts.windows) {
      const glow = opts.windowGlow ?? 1;
      for (let i = 0; i < 4; i++) {
        const wx = x0 + w * (0.17 + i * 0.2), wy = bodyTop + h * 0.3;
        ctx.fillStyle = `rgba(217,119,6,${(i === opts.litIndex ? 0.75 : 0.12) * glow})`;
        ctx.fillRect(wx, wy, w * 0.07, h * 0.36);
      }
    }
  }

  function sumatraPath(ctx) {
    const pts = [
      // west coast, NW (Aceh) down to SE (Lampung)
      [130, 290], [170, 370], [215, 450], [265, 530], [315, 610], [365, 690], [415, 770],
      [460, 850], [500, 930], [530, 990],
      // east coast, back up north
      [590, 960], [612, 890], [602, 820], [572, 750], [540, 690], [500, 620], [455, 550],
      [400, 470], [340, 400], [270, 330], [200, 280], [150, 270],
    ];
    ctx.beginPath();
    ctx.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length; i++) {
      const [px, py] = pts[i - 1], [x, y] = pts[i];
      ctx.quadraticCurveTo(px, py, (px + x) / 2, (py + y) / 2);
    }
    ctx.closePath();
  }

  // Palasik: a detached floating head with long trailing hair, no gore.
  function palasik(ctx, x, y, r, s, eyeGlow) {
    // trailing hair strands
    ctx.strokeStyle = INK;
    ctx.lineCap = 'round';
    for (let i = 0; i < 14; i++) {
      const off = (i / 13 - 0.5) * r * 1.6;
      const sway = Math.sin(s.time * 2.2 + i * 0.7) * r * 0.25;
      const len = r * (2.2 + rand(s.seed, 'hair', i) * 1.4);
      ctx.lineWidth = r * (0.09 + rand(s.seed, 'hairw', i) * 0.07);
      ctx.beginPath();
      ctx.moveTo(x + off * 0.8, y + r * 0.3);
      ctx.bezierCurveTo(x + off, y + len * 0.4, x + off * 1.4 + sway, y + len * 0.7, x + off * 1.2 + sway * 1.6, y + len);
      ctx.stroke();
    }
    // head
    ctx.fillStyle = INK;
    ctx.beginPath(); ctx.ellipse(x, y, r * 0.82, r, 0, 0, TAU); ctx.fill();
    // eyes with fake glow (gradient, not blur)
    const ex = r * 0.32, ey = y - r * 0.08;
    for (const sx of [-1, 1]) {
      const gx = x + sx * ex;
      const g = ctx.createRadialGradient(gx, ey, 0, gx, ey, r * 0.55);
      g.addColorStop(0, `rgba(220,38,38,${0.55 * eyeGlow})`);
      g.addColorStop(1, 'rgba(220,38,38,0)');
      ctx.fillStyle = g;
      ctx.fillRect(gx - r * 0.55, ey - r * 0.55, r * 1.1, r * 1.1);
      ctx.fillStyle = `rgba(248,113,113,${0.9 * eyeGlow + 0.1})`;
      ctx.beginPath(); ctx.ellipse(gx, ey, r * 0.13, r * 0.06, sx * 0.15, 0, TAU); ctx.fill();
    }
  }

  function woodWall(ctx, W, H, s, light) {
    ctx.fillStyle = '#120d0a';
    ctx.fillRect(-W, -H, W * 3, H * 3);
    ctx.strokeStyle = `rgba(0,0,0,${0.7})`;
    ctx.lineWidth = 3;
    ctx.beginPath();
    for (let x = -W; x < W * 2; x += 72) { ctx.moveTo(x, -H); ctx.lineTo(x, H * 2); }
    ctx.stroke();
    ctx.strokeStyle = `rgba(68,48,32,${0.35 * light})`;
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    for (let i = 0; i < 40; i++) {
      const gx = Math.floor(rand(s.seed, 'grain', i) * 30 - 10) * 72 + 20 + rand(s.seed, 'graino', i) * 30;
      const gy = rand(s.seed, 'grainy', i) * H;
      ctx.moveTo(gx, gy);
      ctx.quadraticCurveTo(gx + 6, gy + 60, gx + 2, gy + 140);
    }
    ctx.stroke();
  }

  function lightPool(ctx, x, y, r, color, alpha) {
    const g = ctx.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, color.replace('A', alpha));
    g.addColorStop(1, color.replace('A', 0));
    ctx.fillStyle = g;
    ctx.fillRect(x - r, y - r, r * 2, r * 2);
  }

  function oilLamp(ctx, x, y, scale, intensity, s) {
    const k = scale;
    lightPool(ctx, x, y - 70 * k, 520 * k * (0.6 + 0.4 * intensity), 'rgba(217,119,6,A)', 0.32 * intensity);
    // base and stem
    ctx.fillStyle = '#1c1410';
    ctx.beginPath();
    ctx.ellipse(x, y, 70 * k, 18 * k, 0, 0, TAU); ctx.fill();
    ctx.fillRect(x - 14 * k, y - 60 * k, 28 * k, 60 * k);
    ctx.beginPath(); ctx.ellipse(x, y - 70 * k, 46 * k, 26 * k, 0, 0, TAU); ctx.fill();
    // glass chimney
    ctx.strokeStyle = `rgba(212,212,216,${0.25 + 0.2 * intensity})`;
    ctx.lineWidth = 3 * k;
    ctx.beginPath();
    ctx.moveTo(x - 26 * k, y - 90 * k);
    ctx.bezierCurveTo(x - 50 * k, y - 140 * k, x - 20 * k, y - 190 * k, x - 18 * k, y - 230 * k);
    ctx.moveTo(x + 26 * k, y - 90 * k);
    ctx.bezierCurveTo(x + 50 * k, y - 140 * k, x + 20 * k, y - 190 * k, x + 18 * k, y - 230 * k);
    ctx.stroke();
    // flame
    const sway = (noise(s.seed, 'flame', s.time * 6) - 0.5) * 10 * k;
    const fh = (55 + 25 * intensity) * k;
    const fy = y - 100 * k;
    ctx.fillStyle = `rgba(251,191,36,${0.5 + 0.5 * intensity})`;
    ctx.beginPath();
    ctx.moveTo(x - 12 * k, fy);
    ctx.quadraticCurveTo(x - 14 * k, fy - fh * 0.5, x + sway, fy - fh);
    ctx.quadraticCurveTo(x + 14 * k, fy - fh * 0.5, x + 12 * k, fy);
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = `rgba(254,243,199,${0.6 * intensity})`;
    ctx.beginPath(); ctx.ellipse(x, fy - 12 * k, 5 * k, 12 * k, 0, 0, TAU); ctx.fill();
  }

  // ---------- scene types ----------
  // Each scene draws in the 720x1280 frame with the camera already applied.
  // The focal subject sits around (W/2, H*0.45), the camera's pivot.
  const SCENES = {
    map_intro(ctx, W, H, s) {
      sky(ctx, W, H, '#0b1020', '#050507');
      fog(ctx, W, H, s, 0.8);
      // sea grid lines for a map feel
      ctx.strokeStyle = 'rgba(63,63,70,0.25)'; ctx.lineWidth = 1;
      ctx.beginPath();
      for (let y = 200; y < 1100; y += 80) { ctx.moveTo(60, y); ctx.lineTo(W - 60, y); }
      for (let x = 60; x < W; x += 80) { ctx.moveTo(x, 200); ctx.lineTo(x, 1100); }
      ctx.stroke();
      sumatraPath(ctx);
      ctx.fillStyle = '#16161a'; ctx.fill();
      ctx.strokeStyle = 'rgba(228,228,231,0.35)'; ctx.lineWidth = 2; ctx.stroke();
      // Sumatera Barat marker on the west coast, pulsing
      const mx = 338, my = 600;
      const pulse = (s.time * 0.9) % 1;
      for (const p of [pulse, (pulse + 0.5) % 1]) {
        ctx.strokeStyle = `rgba(220,38,38,${0.7 * (1 - p)})`;
        ctx.lineWidth = 3;
        ctx.beginPath(); ctx.arc(mx, my, 14 + p * 90, 0, TAU); ctx.stroke();
      }
      lightPool(ctx, mx, my, 70, 'rgba(220,38,38,A)', 0.55);
      ctx.fillStyle = '#ef4444';
      ctx.beginPath(); ctx.arc(mx, my, 9, 0, TAU); ctx.fill();
    },

    establishing(ctx, W, H, s) {
      sky(ctx, W, H, '#0c1018', '#050506');
      moon(ctx, W * 0.72, H * 0.24, 34, 0.8);
      fog(ctx, W, H, s, 0.9);
      // ground
      ctx.fillStyle = '#060607';
      ctx.fillRect(-W, H * 0.62, W * 3, H);
      rumahGadang(ctx, W / 2, H * 0.6, W * 0.66, { windows: true, litIndex: 2 });
      // palm silhouette on the left
      ctx.strokeStyle = INK; ctx.lineWidth = 9;
      ctx.beginPath(); ctx.moveTo(60, H * 0.63); ctx.quadraticCurveTo(80, H * 0.45, 40, H * 0.33); ctx.stroke();
      ctx.lineWidth = 6;
      for (let i = 0; i < 6; i++) {
        const a = -Math.PI * 0.9 + i * 0.36;
        ctx.beginPath(); ctx.moveTo(40, H * 0.33);
        ctx.quadraticCurveTo(40 + Math.cos(a) * 70, H * 0.33 + Math.sin(a) * 40, 40 + Math.cos(a) * 120, H * 0.33 + Math.sin(a) * 30 + 50);
        ctx.stroke();
      }
      rain(ctx, W, H, s, 80, 0.22);
    },

    taboo(ctx, W, H, s) {
      woodWall(ctx, W, H, s, 1);
      // open window: night outside
      const wx = W * 0.22, wy = H * 0.24, ww = W * 0.56, wh = H * 0.3;
      ctx.save();
      ctx.beginPath(); ctx.rect(wx, wy, ww, wh); ctx.clip();
      sky(ctx, W, H, '#101626', '#07080c');
      moon(ctx, wx + ww * 0.7, wy + wh * 0.3, 22, 1);
      fog(ctx, W, H, s, 1);
      ctx.restore();
      // frame and swung-open shutters
      ctx.strokeStyle = '#050403'; ctx.lineWidth = 16;
      ctx.strokeRect(wx, wy, ww, wh);
      ctx.lineWidth = 8;
      ctx.beginPath(); ctx.moveTo(wx + ww / 2, wy); ctx.lineTo(wx + ww / 2, wy + wh); ctx.stroke();
      const swing = Math.sin(s.time * 1.3) * 6;
      ctx.fillStyle = '#0a0705';
      ctx.beginPath();
      ctx.moveTo(wx, wy); ctx.lineTo(wx - 70 - swing, wy + 20); ctx.lineTo(wx - 70 - swing, wy + wh - 20); ctx.lineTo(wx, wy + wh);
      ctx.closePath(); ctx.fill();
      ctx.beginPath();
      ctx.moveTo(wx + ww, wy); ctx.lineTo(wx + ww + 70 + swing, wy + 20); ctx.lineTo(wx + ww + 70 + swing, wy + wh - 20); ctx.lineTo(wx + ww, wy + wh);
      ctx.closePath(); ctx.fill();
      // cradle (buaian) hanging from a rope, gently swinging
      const ax = W / 2, ay = H * 0.58;
      const ang = Math.sin(s.time * 1.6) * 0.08;
      ctx.save();
      ctx.translate(ax, ay); ctx.rotate(ang);
      ctx.strokeStyle = '#2a2018'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(0, -60); ctx.lineTo(-90, 110); ctx.moveTo(0, -60); ctx.lineTo(90, 110); ctx.stroke();
      ctx.fillStyle = '#0a0806';
      ctx.beginPath(); ctx.moveTo(-110, 110); ctx.quadraticCurveTo(0, 230, 110, 110); ctx.closePath(); ctx.fill();
      ctx.restore();
      ctx.strokeStyle = '#2a2018'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(ax, -H); ctx.lineTo(ax, ay - 60); ctx.stroke();
      lightPool(ctx, W * 0.15, H * 0.75, 380, 'rgba(217,119,6,A)', 0.12);
    },

    tension(ctx, W, H, s) {
      woodWall(ctx, W, H, s, 0.8);
      // door
      const dx = W * 0.28, dy = H * 0.22, dw = W * 0.44, dh = H * 0.5;
      ctx.fillStyle = '#0e0907';
      ctx.fillRect(dx, dy, dw, dh);
      ctx.strokeStyle = '#040302'; ctx.lineWidth = 12; ctx.strokeRect(dx, dy, dw, dh);
      ctx.lineWidth = 4;
      ctx.strokeRect(dx + 30, dy + 30, dw - 60, dh * 0.4);
      ctx.strokeRect(dx + 30, dy + dh * 0.5, dw - 60, dh * 0.45);
      // light leaking under the door
      ctx.fillStyle = 'rgba(148,163,184,0.10)';
      ctx.fillRect(dx, dy + dh - 6, dw, 6);
      // knock ripples: "tok... tok..."
      const kx = dx + dw * 0.5, ky = dy + dh * 0.33;
      for (const [a, b] of [[0.18, 0.42], [0.42, 0.66]]) {
        if (s.t < a || s.t > b) continue;
        const p = (s.t - a) / (b - a);
        for (let r = 0; r < 3; r++) {
          const pr = clamp(p * 1.4 - r * 0.18, 0, 1);
          if (pr <= 0) continue;
          ctx.strokeStyle = `rgba(228,228,231,${0.35 * (1 - pr)})`;
          ctx.lineWidth = 3;
          ctx.beginPath(); ctx.arc(kx, ky, 10 + pr * 120, 0, TAU); ctx.stroke();
        }
      }
    },

    shadow(ctx, W, H, s) {
      woodWall(ctx, W, H, s, 0.7);
      // floor
      ctx.fillStyle = '#070504';
      ctx.fillRect(-W, H * 0.8, W * 3, H);
      lightPool(ctx, W * 0.1, H * 0.85, 700, 'rgba(217,119,6,A)', 0.22);
      // shadow stretching up the wall toward the ceiling as t grows
      const grow = ease(s.t);
      const baseX = W * 0.58, baseY = H * 0.8;
      const topY = lerp(H * 0.55, H * 0.2, grow);
      ctx.fillStyle = 'rgba(0,0,0,0.82)';
      ctx.beginPath();
      ctx.moveTo(baseX - 50, baseY);
      ctx.bezierCurveTo(baseX - 70, lerp(baseY, topY, 0.4), baseX - 40, lerp(baseY, topY, 0.75), baseX - 30, topY + 90);
      ctx.lineTo(baseX + 30, topY + 90);
      ctx.bezierCurveTo(baseX + 40, lerp(baseY, topY, 0.75), baseX + 80, lerp(baseY, topY, 0.4), baseX + 60, baseY);
      ctx.closePath(); ctx.fill();
      ctx.beginPath(); ctx.ellipse(baseX, topY + 40, 44, 56, 0, 0, TAU); ctx.fill();
      // long thin arms reaching along the ceiling
      ctx.strokeStyle = 'rgba(0,0,0,0.82)'; ctx.lineCap = 'round';
      for (const sx of [-1, 1]) {
        ctx.lineWidth = 11;
        ctx.beginPath();
        ctx.moveTo(baseX + sx * 40, lerp(baseY, topY, 0.55));
        ctx.quadraticCurveTo(baseX + sx * 200, lerp(baseY, topY, 0.8), baseX + sx * lerp(110, 210, grow), topY + 60);
        ctx.stroke();
      }
    },

    flicker(ctx, W, H, s) {
      ctx.fillStyle = '#060404';
      ctx.fillRect(-W, -H, W * 3, H * 3);
      // table edge
      ctx.fillStyle = '#0d0907';
      ctx.fillRect(-W, H * 0.62, W * 3, H);
      oilLamp(ctx, W / 2, H * 0.62, 1.3, s.flicker, s);
    },

    approach(ctx, W, H, s) {
      sky(ctx, W, H, '#0e1220', '#06070a');
      moon(ctx, W * 0.78, H * 0.3, 40, 0.9);
      fog(ctx, W, H, s, 0.8);
      // close-up of a gonjong roof tip in the lower half
      ctx.fillStyle = INK;
      ctx.beginPath();
      ctx.moveTo(-W, H * 0.78);
      ctx.quadraticCurveTo(W * 0.3, H * 0.72, W * 0.78, H * 0.5);
      ctx.lineTo(W * 0.86, H * 0.47);
      ctx.quadraticCurveTo(W * 0.74, H * 0.62, W * 0.6, H * 0.8);
      ctx.lineTo(W * 2, H * 0.8);
      ctx.lineTo(W * 2, H * 2); ctx.lineTo(-W, H * 2);
      ctx.closePath(); ctx.fill();
      // the shape descends from above toward the ridge
      const y = lerp(H * 0.08, H * 0.38, ease(s.t));
      const x = W * 0.55 + Math.sin(s.time * 1.4) * 30;
      palasik(ctx, x, y, 38, s, 0.5);
    },

    climax(ctx, W, H, s) {
      sky(ctx, W, H, '#0b0d16', '#040405');
      fog(ctx, W, H, s, 1);
      // the head right outside the window, staring in
      const glow = 0.75 + 0.25 * Math.sin(s.time * 3.0);
      palasik(ctx, W / 2, H * 0.4 + Math.sin(s.time * 1.2) * 10, 120, s, glow);
      // window frame in the foreground
      ctx.strokeStyle = '#020202';
      ctx.lineWidth = 28;
      ctx.strokeRect(W * 0.08, H * 0.12, W * 0.84, H * 0.62);
      ctx.lineWidth = 12;
      ctx.beginPath();
      ctx.moveTo(W * 0.08, H * 0.6); ctx.lineTo(W * 0.92, H * 0.6);
      ctx.stroke();
      // room interior darkness around the window
      ctx.fillStyle = '#050303';
      ctx.fillRect(-W, -H, W * 3, H * 1.12 - 14);
      ctx.fillRect(-W, H * 0.74 + 14, W * 3, H * 2);
      ctx.fillRect(-W, -H, W * 1.08 - 14, H * 3);
      ctx.fillRect(W * 0.92 + 14, -H, W * 2, H * 3);
    },

    lore(ctx, W, H, s) {
      ctx.fillStyle = '#080605';
      ctx.fillRect(-W, -H, W * 3, H * 3);
      ctx.fillStyle = '#110c09';
      ctx.fillRect(-W, H * 0.55, W * 3, H);
      lightPool(ctx, W * 0.5, H * 0.5, 520, 'rgba(217,119,6,A)', 0.2);
      // bowl of salt
      const bx = W * 0.36, by = H * 0.58;
      ctx.fillStyle = '#1c1512';
      ctx.beginPath(); ctx.ellipse(bx, by, 110, 30, 0, 0, Math.PI); ctx.lineTo(bx - 110, by); ctx.fill();
      ctx.beginPath(); ctx.moveTo(bx - 110, by); ctx.quadraticCurveTo(bx, by + 140, bx + 110, by); ctx.fill();
      ctx.fillStyle = 'rgba(228,228,231,0.75)';
      ctx.beginPath(); ctx.ellipse(bx, by - 4, 100, 26, 0, 0, TAU); ctx.fill();
      ctx.beginPath(); ctx.moveTo(bx - 70, by - 8); ctx.quadraticCurveTo(bx, by - 70, bx + 70, by - 8); ctx.fill();
      // garlic bulbs and shallots
      const bulbs = [[W * 0.64, H * 0.6, 46, 'rgba(214,211,209,0.8)'], [W * 0.78, H * 0.62, 38, 'rgba(214,211,209,0.7)'],
        [W * 0.58, H * 0.66, 30, 'rgba(159,18,57,0.75)'], [W * 0.72, H * 0.68, 26, 'rgba(159,18,57,0.7)']];
      for (const [x, y, r, c] of bulbs) {
        ctx.fillStyle = c;
        ctx.beginPath();
        ctx.moveTo(x, y - r * 1.3);
        ctx.bezierCurveTo(x + r * 1.2, y - r * 0.6, x + r * 1.1, y + r * 0.8, x, y + r * 0.8);
        ctx.bezierCurveTo(x - r * 1.1, y + r * 0.8, x - r * 1.2, y - r * 0.6, x, y - r * 1.3);
        ctx.fill();
        ctx.strokeStyle = 'rgba(0,0,0,0.35)'; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(x, y - r * 1.2); ctx.quadraticCurveTo(x - r * 0.3, y, x, y + r * 0.75); ctx.stroke();
      }
      // a slow sprinkle of salt grains falling from above the bowl
      ctx.fillStyle = 'rgba(244,244,245,0.8)';
      for (let i = 0; i < 24; i++) {
        const gx = bx - 40 + rand(s.seed, 'salt', i) * 80;
        const gy = ((rand(s.seed, 'salty', i) * 300 + s.time * 120) % 300) + by - 380;
        ctx.fillRect(gx, gy, 3, 3);
      }
    },

    outro(ctx, W, H, s) {
      sky(ctx, W, H, '#0c1018', '#040405');
      moon(ctx, W * 0.5, H * 0.22, 46, 0.9);
      fog(ctx, W, H, s, 1);
      ctx.fillStyle = '#050506';
      ctx.fillRect(-W, H * 0.6, W * 3, H);
      rumahGadang(ctx, W / 2, H * 0.58, W * 0.5, { windows: true, litIndex: -1 });
      // the floating head, small and distant, drifting away over the roof
      palasik(ctx, W * 0.7 + s.t * 60, H * 0.34 - s.t * 40, 16, s, 0.6);
    },
  };

  // ---------- frame entry point ----------
  window.renderFrame = (state) => {
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const { width: W, height: H, palette, cs, localFrame, totalFrames, safe, fps } = state;
    const vp = cs.visual_params || {};
    const t = totalFrames > 1 ? localFrame / (totalFrames - 1) : 0;
    const seed = state.seed ?? 1;
    const time = localFrame / (fps || 12);

    // flicker: smooth noise with occasional deep dips, seeded per cutscene
    let flicker = 1;
    if (vp.flicker) {
      const n = noise(seed, cs.id + ':flk', localFrame * 0.7);
      const dip = rand(seed, cs.id + ':dip', localFrame) < 0.1 ? 0.45 : 1;
      flicker = clamp((0.72 + 0.28 * n) * dip, 0.3, 1);
    }
    const s = { t, time, seed, flicker, frame: localFrame };

    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = palette.bg || '#09090b';
    ctx.fillRect(0, 0, W, H);

    // camera: zoom + pan around the focal pivot, plus seeded shake
    const zoom = range(vp.zoom, t, 1);
    const panX = range(vp.pan_x, t, 0);
    let shakeX = 0, shakeY = 0;
    if (vp.shake) {
      // stronger right after each knock in "tension"; elsewhere a steady tremble
      const hit = cs.scene_type === 'tension' ? Math.max(bump(t, 0.18, 0.3), bump(t, 0.42, 0.54)) : 0.5;
      const amp = vp.shake * (0.4 + 2.6 * hit);
      shakeX = (noise(seed, cs.id + ':sx', localFrame * 1.3) - 0.5) * 2 * amp;
      shakeY = (noise(seed, cs.id + ':sy', localFrame * 1.3) - 0.5) * 2 * amp;
    }
    const px = W / 2, py = H * 0.45;
    ctx.save();
    ctx.translate(px + shakeX, py + shakeY);
    ctx.scale(zoom, zoom);
    ctx.translate(-px + panX, -py);
    (SCENES[cs.scene_type] || SCENES.establishing)(ctx, W, H, s);
    ctx.restore();

    // flicker darkens the whole picture (text stays steady for legibility)
    if (flicker < 1) {
      ctx.fillStyle = `rgba(0,0,0,${(1 - flicker) * 0.75})`;
      ctx.fillRect(0, 0, W, H);
    }

    // vignette: visual_params.vignette (0..1) tightens and darkens the edges
    const v = clamp(vp.vignette ?? 0.5, 0, 1);
    const g = ctx.createRadialGradient(px, py, 0, px, py, H * (0.75 - 0.25 * v));
    g.addColorStop(0, 'rgba(153,27,27,0.10)');
    g.addColorStop(0.45, 'rgba(40,8,8,0.12)');
    g.addColorStop(1, `rgba(0,0,0,${0.8 + 0.2 * v})`);
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);

    // text layer: never moved by the camera so typography stays locked
    ctx.fillStyle = palette.accent || '#991b1b';
    ctx.font = 'bold 28px sans-serif';
    ctx.fillText(header(state.province, cs.id), safe.left, safe.top + 36);

    ctx.fillStyle = palette.fg || '#e4e4e7';
    ctx.font = '600 34px sans-serif';
    const maxW = W - safe.left - safe.right;
    const lineH = 44;
    const lines = wrapText(ctx, cs.caption || '', maxW);
    const yLast = H - safe.bottom - 40 - t * 8;
    // dark plate behind the caption so it reads over bright scenes
    const plateTop = yLast - (lines.length - 1) * lineH - 40;
    const plate = ctx.createLinearGradient(0, plateTop - 40, 0, yLast + 30);
    plate.addColorStop(0, 'rgba(0,0,0,0)');
    plate.addColorStop(0.35, 'rgba(0,0,0,0.55)');
    plate.addColorStop(1, 'rgba(0,0,0,0.55)');
    ctx.fillStyle = plate;
    ctx.fillRect(0, plateTop - 40, W, yLast + 30 - (plateTop - 40));
    ctx.fillStyle = palette.fg || '#e4e4e7';
    lines.forEach((line, i) => ctx.fillText(line, safe.left, yLast - (lines.length - 1 - i) * lineH));

    // fade_out: everything, text included, goes to black over the last 25%
    if (vp.fade_out) {
      const f = clamp((t - 0.75) / 0.25, 0, 1);
      if (f > 0) {
        ctx.fillStyle = `rgba(0,0,0,${ease(f)})`;
        ctx.fillRect(0, 0, W, H);
      }
    }
  };

  function wrapText(ctx, text, maxW) {
    const words = text.split(/\s+/).filter(Boolean);
    const lines = [];
    let cur = '';
    for (const w of words) {
      const next = cur ? cur + ' ' + w : w;
      if (cur && ctx.measureText(next).width > maxW) { lines.push(cur); cur = w; } else cur = next;
    }
    if (cur) lines.push(cur);
    return lines;
  }

  function header(prov, id) {
    return (prov || 'NUSANTARA').toUpperCase() + ' - ' + id.toUpperCase();
  }
})();
