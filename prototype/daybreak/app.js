/* Daybreak progressive interactions: sticky header state, sample-week planner and demo waitlist. */
(() => {
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

  // Sticky header shadow once the page has moved away from the top.
  const header = $("#site-header");
  if (header) {
    const updateHeader = () => header.setAttribute("data-stuck", String(window.scrollY > 8));
    addEventListener("scroll", updateHeader, { passive: true });
    updateHeader();
  }

  // Scroll reveal for below-the-fold sections; no-JS and reduced-motion stay fully visible.
  const revealTargets = $$(".how__head, .step, .manifesto__copy, .faq__grid, .waitlist__grid");
  if (revealTargets.length && "IntersectionObserver" in window && matchMedia("(prefers-reduced-motion: no-preference)").matches) {
    const revealObserver = new IntersectionObserver((entries, observer) => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        entry.target.classList.add("is-in");
        observer.unobserve(entry.target);
      }
    }, { rootMargin: "0px 0px -6% 0px", threshold: 0.08 });
    revealTargets.forEach((el, index) => {
      el.classList.add("reveal");
      el.style.transitionDelay = `${Math.min(index % 4, 3) * 55}ms`;
      revealObserver.observe(el);
    });
  }

  // Interactive sample week. All figures are illustrative.
  const planner = $("[data-planner]");
  if (planner) {
    const range = $("#pay-range", planner);
    const payOutput = $("#pay-output", planner);
    const items = $$("[data-planner-item]", planner);
    const leftEl = $("#planner-left", planner);
    const splitEl = $("#planner-split", planner);
    const statusEl = $("#planner-status", planner);
    const reset = $("#planner-reset", planner);
    const fmt = (n) => new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(n);

    const update = (animate = false) => {
      const pay = Number(range.value || 0);
      const active = items.filter((item) => item.checked);
      const setAside = active.reduce((sum, item) => sum + Number(item.dataset.amount || 0), 0);
      const left = pay - setAside;
      payOutput.textContent = fmt(pay);
      leftEl.textContent = fmt(left);
      const parts = active.map((item) => `${item.dataset.label} ${fmt(Number(item.dataset.amount))}`);
      splitEl.textContent = active.length ? `${parts.join(", ")} of ${fmt(pay)}.` : `Nothing set aside yet from ${fmt(pay)}.`;
      const tight = left < 0;
      planner.dataset.state = tight ? "tight" : "ok";
      if (tight) {
        statusEl.textContent = `That is ${fmt(Math.abs(left))} more than this paycheck. Lower a set-aside or raise the weekly pay.`;
      } else if (!active.length) {
        statusEl.textContent = "No set-asides chosen. Turn on bills, saving or fun to shape the week.";
      } else {
        statusEl.textContent = `Left for the week after set-asides: ${fmt(left)}.`;
      }
      if (animate) {
        leftEl.classList.remove("is-bumped");
        void leftEl.offsetWidth;
        leftEl.classList.add("is-bumped");
      }
    };

    range.addEventListener("input", () => update(true));
    items.forEach((item) => item.addEventListener("change", () => update(true)));
    if (reset) {
      reset.addEventListener("click", () => {
        range.value = "760";
        items.forEach((item) => { item.checked = true; });
        update(true);
      });
    }
    update(false);
  }

  // Demo-only early-access waitlist: validates, shows loading, then a local success state.
  const form = $("#waitlist-form");
  if (form) {
    const input = $("#waitlist-email", form);
    const error = $("#waitlist-error", form);
    const submit = $("#waitlist-submit", form);
    const success = $("#waitlist-success");
    const reset = $("#waitlist-reset");
    const successTitle = $("#waitlist-success-title");
    const idleLabel = "Join the early-access list";
    let timer = 0;

    const clearError = () => {
      error.hidden = true;
      error.textContent = "";
      input.removeAttribute("aria-invalid");
    };
    const showError = (message) => {
      error.textContent = message;
      error.hidden = false;
      input.setAttribute("aria-invalid", "true");
      input.focus();
    };

    form.addEventListener("submit", (event) => {
      event.preventDefault();
      if (submit.disabled) return;
      const value = input.value.trim();
      if (!value) {
        showError("Enter an email address for the demo confirmation.");
        return;
      }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(value)) {
        showError("Enter an email address in the format name@example.com.");
        return;
      }
      clearError();
      submit.disabled = true;
      submit.setAttribute("aria-busy", "true");
      submit.textContent = "Joining the list...";
      timer = setTimeout(() => {
        submit.disabled = false;
        submit.removeAttribute("aria-busy");
        submit.textContent = idleLabel;
        form.hidden = true;
        success.hidden = false;
        successTitle.focus();
      }, 320);
    });

    input.addEventListener("input", () => {
      if (!error.hidden) clearError();
    });

    if (reset) {
      reset.addEventListener("click", () => {
        clearTimeout(timer);
        success.hidden = true;
        form.hidden = false;
        input.value = "";
        clearError();
        submit.disabled = false;
        submit.removeAttribute("aria-busy");
        submit.textContent = idleLabel;
        input.focus();
      });
    }
  }
})();
