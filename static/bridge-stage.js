/* FEFU Guide — large soft university emblem watermark (design only) */
(function () {
  if (window.__fefuBridge) return;
  window.__fefuBridge = true;
  function inject() {
    if (document.querySelector(".bridge-stage")) return;

    var stage = document.createElement("div");
    stage.className = "bridge-stage";
    stage.setAttribute("aria-hidden", "true");
    stage.innerHTML =
      '<img class="fefu-mark" src="/static/brand/fefu-logo-en.png" alt="" decoding="async" draggable="false">';
    document.body.appendChild(stage);

    var waves = document.createElement("div");
    waves.className = "wave-stage";
    waves.setAttribute("aria-hidden", "true");
    document.body.appendChild(waves);
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", inject);
  } else {
    inject();
  }
})();
