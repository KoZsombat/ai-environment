/* product-ui progressive interactions: no dependencies, no frameworks. */
(() => {
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
  const reduce = () => matchMedia("(prefers-reduced-motion: reduce)").matches;

  function initCalculator() {
    $$("[data-calculator]").forEach((root) => {
      const total = Number(root.dataset.total || 0);
      const currency = (root.dataset.currency || "USD").toUpperCase();
      const items = $$("[data-calculator-item]", root);
      const output = $("[data-calculator-output]", root);
      const breakdown = $("[data-calculator-breakdown]", root);
      if (!output) return;
      const fmt = (n) => {
        try {
          return new Intl.NumberFormat("en-US", {
            style: "currency", currency, currencyDisplay: "code",
            maximumFractionDigits: currency === "HUF" ? 0 : 2,
          }).format(n);
        } catch { return `${currency} ${Math.round(n).toLocaleString("en-US")}`; }
      };
      const update = () => {
        let reserved = 0;
        items.forEach((item) => { if (item.checked) reserved += Number(item.dataset.amount || 0); });
        const safe = total - reserved;
        output.textContent = fmt(safe);
        output.dataset.value = String(safe);
        if (breakdown) breakdown.textContent = `${fmt(total)} − ${fmt(reserved)}`;
      };
      items.forEach((item) => item.addEventListener("change", update));
      update();
    });
  }

  function initTabs() {
    $$("[data-tabs]").forEach((root) => {
      const tabs = $$('[role="tab"]', root);
      const panels = tabs.map((tab) => document.getElementById(tab.getAttribute("aria-controls") || ""));
      const select = (i, focus = false) => {
        tabs.forEach((tab, j) => {
          const on = i === j;
          tab.setAttribute("aria-selected", String(on));
          tab.tabIndex = on ? 0 : -1;
          if (panels[j]) panels[j].hidden = !on;
        });
        if (focus && tabs[i]) tabs[i].focus();
      };
      tabs.forEach((tab, i) => {
        tab.addEventListener("click", () => select(i));
        tab.addEventListener("keydown", (e) => {
          const keys = ["ArrowLeft", "ArrowRight", "Home", "End"];
          if (!keys.includes(e.key)) return;
          e.preventDefault();
          let next = i;
          if (e.key === "ArrowLeft") next = (i - 1 + tabs.length) % tabs.length;
          if (e.key === "ArrowRight") next = (i + 1) % tabs.length;
          if (e.key === "Home") next = 0;
          if (e.key === "End") next = tabs.length - 1;
          select(next, true);
        });
      });
      const initial = Math.max(0, tabs.findIndex((t) => t.getAttribute("aria-selected") === "true"));
      select(initial);
    });
  }

  function initDialogs() {
    $$("[data-dialog-open]").forEach((trigger) => {
      const dialog = document.getElementById(trigger.getAttribute("data-dialog-open") || "");
      if (!dialog) return;
      trigger.setAttribute("aria-expanded", "false");
      const open = () => {
        trigger.setAttribute("aria-expanded", "true");
        if (typeof dialog.showModal === "function") dialog.showModal(); else dialog.setAttribute("open", "");
        const first = dialog.querySelector("button, [href], input, select, textarea");
        if (first) first.focus();
      };
      const close = () => {
        trigger.setAttribute("aria-expanded", "false");
        if (typeof dialog.close === "function") dialog.close(); else dialog.removeAttribute("open");
        trigger.focus();
      };
      trigger.addEventListener("click", open);
      $$("[data-dialog-close]", dialog).forEach((el) => el.addEventListener("click", close));
      dialog.addEventListener("click", (e) => { if (e.target === dialog) close(); });
      dialog.addEventListener("close", () => trigger.setAttribute("aria-expanded", "false"));
    });
  }

  function initAccordions() {
    $$("details[data-animated]").forEach((details) => {
      const summary = details.querySelector("summary");
      const body = details.querySelector(".accordion-body");
      if (!summary || !body) return;
      let isOpen = details.open;
      let current = null;
      const sync = () => summary.setAttribute("aria-expanded", String(isOpen));
      sync();

      const finish = (open) => {
        details.open = open;
        isOpen = open;
        body.style.height = "";
        body.style.paddingBottom = "";
        body.style.overflow = "";
        details.dataset.animating = "false";
        sync();
        current = null;
      };

      summary.addEventListener("click", (e) => {
        if (!body.animate) { isOpen = !isOpen; details.open = isOpen; sync(); return; }
        e.preventDefault();
        const cs = getComputedStyle(body);
        const from = current ? body.getBoundingClientRect().height : (details.open ? body.getBoundingClientRect().height : 0);
        const fromPad = parseFloat(cs.paddingBottom) || 0;
        if (current) { current.cancel(); current = null; }
        const next = !isOpen;
        isOpen = next;
        details.dataset.animating = "true";
        const duration = reduce() ? 1 : (next ? 240 : 180);
        const easing = "cubic-bezier(0.2, 0, 0, 1)";
        body.style.overflow = "hidden";
        if (next) {
          details.open = true;
          const to = body.scrollHeight;
          body.style.height = "0px";
          body.style.paddingBottom = "0px";
          current = body.animate(
            [{ height: `${from}px`, paddingBottom: "0px", opacity: from > 0 ? 1 : 0 },
             { height: `${to}px`, paddingBottom: `${fromPad}px`, opacity: 1 }],
            { duration, easing, fill: "none" }
          );
          current.onfinish = () => finish(true);
        } else {
          current = body.animate(
            [{ height: `${from}px`, paddingBottom: `${fromPad}px`, opacity: 1 },
             { height: "0px", paddingBottom: "0px", opacity: 0 }],
            { duration, easing, fill: "none" }
          );
          current.onfinish = () => { body.style.height = "0px"; body.style.paddingBottom = "0px"; finish(false); };
        }
      });
    });
  }

  function initToast() {
    let timer;
    const show = (msg) => {
      let toast = $("[data-toast]");
      if (!toast) {
        toast = document.createElement("div");
        toast.className = "toast";
        toast.setAttribute("role", "status");
        toast.setAttribute("aria-live", "polite");
        toast.dataset.toast = "";
        document.body.append(toast);
      }
      toast.textContent = msg;
      toast.setAttribute("data-open", "true");
      clearTimeout(timer);
      timer = setTimeout(() => toast.setAttribute("data-open", "false"), 2600);
    };
    window.productUiToast = show;
    $$("[data-copy]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const sel = btn.getAttribute("data-copy");
        const target = sel ? (sel.startsWith("#") ? $(sel) : document.getElementById(sel)) : null;
        const text = target ? (target.textContent || "").trim() : (btn.getAttribute("data-copy-text") || "");
        try { await navigator.clipboard.writeText(text); show(`Copied ${btn.dataset.copyLabel || "text"}`); }
        catch { show("Copy unavailable — select and copy manually"); }
      });
    });
  }

  function initScrollFilm() {
    const films = $$("[data-scroll-film]");
    if (!films.length) return;
    const layers = films.flatMap((f) => $$("[data-scroll-layer]", f).map((el) => ({ el, film: f })));
    let raf = 0;
    const update = () => {
      raf = 0;
      if (reduce()) {
        layers.forEach(({ el }) => { el.style.transform = "none"; el.style.opacity = ""; });
        return;
      }
      const vh = innerHeight;
      layers.forEach(({ el, film }) => {
        const r = film.getBoundingClientRect();
        if (r.bottom < -vh || r.top > vh * 2) return;
        const p = Math.max(0, Math.min(1, (vh - r.top) / (vh + r.height)));
        const mid = p - 0.5;
        const speed = Number(el.dataset.scrollSpeed || 24);
        const state = el.dataset.scrollState || "transform";
        el.style.transform = `translate3d(0, ${(-mid * speed).toFixed(1)}px, 0)`;
        if (state === "focus") el.style.opacity = String(Math.min(1, 0.35 + Math.abs(mid) * 1.2));
      });
    };
    const schedule = () => { if (!raf) raf = requestAnimationFrame(update); };
    addEventListener("scroll", schedule, { passive: true });
    addEventListener("resize", schedule);
    matchMedia("(prefers-reduced-motion: reduce)").addEventListener?.("change", schedule);
    update();
  }

  function initHeader() {
    const header = $(".site-header[data-auto-hide]");
    if (!header) return;
    let last = scrollY;
    addEventListener("scroll", () => {
      if (reduce()) return;
      const y = scrollY;
      if (Math.abs(y - last) < 8) return;
      header.setAttribute("data-compact", String(y > last && y > 96));
      last = y;
    }, { passive: true });
  }

  function initPwa() {
    if (document.documentElement.dataset.sw !== "true") return;
    if ("serviceWorker" in navigator && location.protocol.startsWith("http")) {
      if (!document.querySelector('link[rel="manifest"]')) {
        const link = document.createElement("link");
        link.rel = "manifest";
        link.href = "./manifest.webmanifest";
        document.head.append(link);
      }
      navigator.serviceWorker.register("./sw.js").catch(() => {});
    }
  }

  function init() {
    initCalculator();
    initTabs();
    initDialogs();
    initAccordions();
    initToast();
    initScrollFilm();
    initHeader();
    initPwa();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
