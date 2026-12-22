// product-ui: async action state machine. idle -> pending -> success | error -> idle
// Usage: const save = createAction(btn, async () => { await api.save(); });  btn.onclick = save;
// btn markup: <button class="btn"><span class="btn-label">Save</span><span class="btn-spinner"></span><span class="btn-check">✓</span></button>
// (use an SVG check with class "check-draw" in .btn-check for the draw-in effect)

export function createAction(button, task, { successMs = 1500, minPendingMs = 400, spinnerDelayMs = 150, onError } = {}) {
  let running = false;
  const live = document.querySelector('[aria-live="polite"]');
  return async function run(event) {
    if (running) return;            // no double submit
    running = true;
    const t0 = performance.now();
    // Acknowledge instantly via CSS :active; show spinner only if work takes longer than spinnerDelayMs
    const spinnerTimer = setTimeout(() => button.setAttribute('data-state', 'pending'), spinnerDelayMs);
    try {
      await task(event);
      clearTimeout(spinnerTimer);
      const elapsed = performance.now() - t0;
      if (button.getAttribute('data-state') === 'pending' && elapsed < minPendingMs + spinnerDelayMs) {
        await new Promise(r => setTimeout(r, minPendingMs + spinnerDelayMs - elapsed)); // avoid spinner flash
      }
      button.setAttribute('data-state', 'success');
      if (live) live.textContent = button.dataset.successMessage || 'Done';
      setTimeout(() => button.removeAttribute('data-state'), successMs);
    } catch (err) {
      clearTimeout(spinnerTimer);
      button.removeAttribute('data-state');
      button.classList.add('shake');
      setTimeout(() => button.classList.remove('shake'), 260);
      if (live) live.textContent = 'Something went wrong. Try again.';
      onError?.(err);              // show inline error text near the control with a retry
    } finally {
      running = false;
    }
  };
}

// Optimistic update helper: apply immediately, roll back on failure.
export async function optimistic({ apply, rollback, commit, onError }) {
  apply();
  try { await commit(); } catch (e) { rollback(); onError?.(e); }
}
