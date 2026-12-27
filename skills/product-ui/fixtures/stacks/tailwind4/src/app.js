(function () {
  var buttons = Array.prototype.slice.call(document.querySelectorAll("[data-set-state]"));
  var component = document.querySelector('[data-component="receipt-row"]');
  if (!buttons.length || !component) return;
  var panels = Array.prototype.slice.call(component.querySelectorAll("[data-panel]"));

  function show(state) {
    component.setAttribute("data-state", state);
    buttons.forEach(function (button) {
      button.setAttribute("aria-pressed", button.getAttribute("data-set-state") === state ? "true" : "false");
    });
    panels.forEach(function (panel) {
      var on = panel.getAttribute("data-panel") === state;
      if (on) panel.removeAttribute("hidden");
      else panel.setAttribute("hidden", "");
    });
  }

  buttons.forEach(function (button) {
    button.addEventListener("click", function () {
      show(button.getAttribute("data-set-state"));
    });
  });
})();
