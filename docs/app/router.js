/* Switches between the Find and About views (#about) without leaving the page. */
(function () {
  "use strict";
  function show() {
    const view = location.hash === "#about" ? "about" : "find";
    document.getElementById("find-view").hidden = view !== "find";
    document.getElementById("about-view").hidden = view !== "about";
    document.querySelectorAll(".topnav a").forEach((a) => {
      if (a.dataset.view === view) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
    });
  }
  window.addEventListener("hashchange", () => { show(); window.scrollTo(0, 0); });
  show();
})();
