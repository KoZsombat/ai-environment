/* product-ui pixel-life: redraw only ephemeral pixels on a low-resolution canvas.
   Base pixel art stays a static <img>; wind leaves, sun halo/rays, fireflies and birds move on the
   integer pixel grid at a throttled tick, like game sprites. Respects reduced motion and pauses offscreen/hidden. */
(() => {
  const canvases = Array.from(document.querySelectorAll("canvas.pixel-life[data-pixel-life]"));
  if (!canvases.length) return;
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const TICK_MS = 90;

  const seeded = (input) => {
    let s = input >>> 0;
    return () => {
      s = (s + 0x6d2b79f5) >>> 0;
      let t = s;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  };

  const start = (canvas) => {
    let cfg;
    try { cfg = JSON.parse(canvas.dataset.pixelLife || "{}"); } catch { return; }
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    const w = canvas.width;
    const h = canvas.height;
    const style = getComputedStyle(canvas);
    const css = (name, fallback) => (style.getPropertyValue(name).trim() || style.getPropertyValue(fallback).trim());
    const colors = {
      accent: css("--life-accent", "--color-action"),
      light: css("--life-light", "--color-text"),
      leaf: css("--life-leaf", "--color-text-muted"),
    };
    if (!colors.accent || !colors.light || !colors.leaf) return;
    const rnd = seeded((Number(cfg.seed) || 1) + w * 31 + h);
    const int = (n) => Math.max(0, Math.round(n));

    const leafDefs = Array.from({ length: Number(cfg.leaves) || 0 }, (_, i) => ({
      x: rnd() * (w + 8) - 4,
      y: h * (0.12 + rnd() * 0.64),
      speed: 2 + Math.floor(rnd() * 3),
      offset: Math.floor(rnd() * 12),
      phase: Math.floor(rnd() * 7),
      color: i % 3 === 0 ? colors.accent : (i % 3 === 1 ? colors.leaf : colors.light),
    }));
    const fireflyDefs = Array.from({ length: Number(cfg.fireflies) || 0 }, (_, i) => ({
      x: 2 + Math.floor(rnd() * Math.max(1, w - 4)),
      y: 2 + Math.floor(rnd() * Math.max(1, h * 0.8)),
      phase: Math.floor(rnd() * 8),
      color: i % 3 === 0 ? colors.light : colors.accent,
    }));
    const birdDefs = Array.from({ length: Number(cfg.birds) || 0 }, (_, i) => ({
      x: rnd() * (w + 10),
      y: h * (0.12 + rnd() * 0.26),
      speed: 4 + Math.floor(rnd() * 4),
      offset: Math.floor(rnd() * 16),
      color: i % 2 ? colors.light : colors.leaf,
    }));
    const sun = Array.isArray(cfg.sun) && cfg.sun.length === 3 ? cfg.sun.map(Number) : null;

    const px = (x, y, color) => {
      if (!color) return;
      const ix = int(x), iy = int(y);
      if (ix < 0 || iy < 0 || ix >= w || iy >= h) return;
      ctx.fillStyle = color;
      ctx.fillRect(ix, iy, 1, 1);
    };

    const paint = (ticks) => {
      ctx.clearRect(0, 0, w, h);
      if (sun && cfg.sun !== false) {
        const [sx, sy, sr] = sun;
        const pulse = Math.floor(ticks / 3);
        for (let ring = 0; ring < 3; ring += 1) {
          const radius = sr * (1.08 + ring * 0.14);
          const count = 18 - ring * 4;
          for (let k = 0; k < count; k += 1) {
            if ((k + ring * 3 + pulse) % 4 === 0) continue;
            const angle = (Math.PI * 2 * k) / count + ring * 0.37;
            px(sx + Math.cos(angle) * radius, sy + Math.sin(angle) * radius, ring === 0 ? colors.light : colors.accent);
          }
        }
        const flash = Math.floor(ticks / 4);
        for (let k = 0; k < 8; k += 1) {
          const angle = (k * Math.PI) / 4 + 0.22;
          const len = 2 + ((k + flash) % 3);
          for (let d = 0; d < len; d += 1) {
            if ((d + flash) % 2 === 0) px(sx + Math.cos(angle) * (sr * 1.48 + d), sy + Math.sin(angle) * (sr * 1.48 + d), colors.accent);
          }
        }
      }
      for (let i = 0; i < leafDefs.length; i += 1) {
        const leaf = leafDefs[i];
        const step = Math.floor((ticks + leaf.offset) / leaf.speed);
        const lx = ((Math.round(leaf.x) + step) % (w + 8)) - 4;
        const ly = Math.round(leaf.y + Math.round(Math.sin((ticks + leaf.phase) * 0.55) * 2));
        const flap = Math.floor((ticks + leaf.phase) / 2) % 2;
        if (flap === 0) {
          px(lx, ly, leaf.color); px(lx + 1, ly, leaf.color); px(lx + 2, ly + 1, leaf.color); px(lx + 1, ly + 1, leaf.color); px(lx + 3, ly + 1, leaf.color);
        } else {
          px(lx, ly + 1, leaf.color); px(lx + 1, ly + 1, leaf.color); px(lx + 1, ly, leaf.color); px(lx + 2, ly, leaf.color); px(lx + 3, ly, leaf.color);
        }
      }
      for (let i = 0; i < birdDefs.length; i += 1) {
        const bird = birdDefs[i];
        const step = Math.floor((ticks + bird.offset) / bird.speed);
        const bx = ((Math.round(bird.x) - step) % (w + 10) + w + 10) % (w + 10) - 4;
        const by = Math.round(bird.y + Math.round(Math.sin((ticks + bird.offset) * 0.3) * 1));
        const up = Math.floor((ticks + bird.offset) / 3) % 2 === 0;
        if (up) {
          px(bx, by, bird.color); px(bx + 1, by, bird.color); px(bx + 2, by + 1, bird.color);
        } else {
          px(bx, by + 1, bird.color); px(bx + 1, by, bird.color); px(bx + 2, by, bird.color);
        }
      }
      for (let i = 0; i < fireflyDefs.length; i += 1) {
        const fly = fireflyDefs[i];
        if ((Math.floor(ticks / 2) + fly.phase) % 4 === 0) continue;
        const jitter = Math.floor((ticks + fly.phase) / 4) % 2;
        px(fly.x + jitter, fly.y, fly.color);
        if ((ticks + i) % 5 === 0) px(fly.x + jitter, fly.y + 1, colors.accent);
      }
    };

    let raf = 0;
    let last = 0;
    let epoch = 0;
    let visible = true;
    const tick = (now) => {
      if (now - last >= TICK_MS) {
        last = now;
        paint(Math.floor((now - epoch) / TICK_MS));
      }
      raf = requestAnimationFrame(tick);
    };
    const startLoop = () => {
      cancelAnimationFrame(raf);
      raf = 0;
      if (motion.matches) paint(0);
      else if (visible && !document.hidden) {
        epoch = performance.now();
        last = 0;
        raf = requestAnimationFrame(tick);
      }
    };
    const stopLoop = () => { cancelAnimationFrame(raf); raf = 0; };
    const io = "IntersectionObserver" in window ? new IntersectionObserver((entries) => {
      visible = entries[0]?.isIntersecting ?? true;
      if (visible) startLoop(); else stopLoop();
    }) : null;
    io?.observe(canvas);
    document.addEventListener("visibilitychange", () => { if (document.hidden) stopLoop(); else startLoop(); });
    motion.addEventListener?.("change", startLoop);
    paint(0);
    startLoop();
  };

  canvases.forEach(start);
})();
