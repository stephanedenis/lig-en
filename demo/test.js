(() => {
  "use strict";

  const MEASURE_PX = 64;
  const MIN_DROP = 0.03;
  const $ = (id) => document.getElementById(id);

  const score = $("score");
  const status = $("status");
  const statusDot = $("status-dot");
  const statusText = $("status-text");
  const tbody = $("tbody");

  const measure = (text, liga) => {
    const span = document.createElement("span");
    span.className = "measure";
    span.style.fontFeatureSettings = `"liga" ${liga ? 1 : 0}`;
    span.textContent = text;
    document.body.append(span);
    const width = span.getBoundingClientRect().width;
    span.remove();
    return width;
  };

  const badge = (ok) => {
    const node = document.createElement("span");
    node.className = `badge ${ok ? "pass" : "fail"}`;
    node.textContent = ok ? "OK" : "FAIL";
    return node;
  };

  const cell = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    node.textContent = text;
    return node;
  };

  const setStatus = (kind, text) => {
    statusDot.className = `dot ${kind}`;
    statusText.textContent = text;
  };

  async function run() {
    setStatus("loading", "Loading the font…");
    tbody.replaceChildren();
    try {
      await document.fonts.load(`${MEASURE_PX}px "Lig-EN"`);
    } catch (_) {
      /* the check below tells whether it is available */
    }
    await document.fonts.ready;
    const available = document.fonts.check(`${MEASURE_PX}px "Lig-EN"`);

    const ligatures = Array.isArray(window.LIGATURES) ? window.LIGATURES : [];
    let passed = 0;
    for (const lig of ligatures) {
      const on = measure(lig.example, true);
      const off = measure(lig.example, false);
      const delta = off > 0 ? (off - on) / off : 0;
      const ok = available && delta >= MIN_DROP;
      if (ok) passed += 1;
      const row = document.createElement("tr");
      const state = document.createElement("td");
      state.append(badge(ok));
      row.append(
        cell("td", "spelling", lig.grapheme),
        cell("td", "rendered", lig.example),
        cell("td", "", `${on.toFixed(1)} / ${off.toFixed(1)} px`),
        cell("td", "", `${(delta * 100).toFixed(1)} %`),
        state,
      );
      tbody.append(row);
    }

    score.textContent = `${passed}/${ligatures.length}`;
    if (!available) {
      setStatus("error", "Font not loaded — check dist/LigEN-Regular.woff2.");
    } else if (passed === ligatures.length) {
      setStatus("ok", `Lig-EN loaded: ${passed}/${ligatures.length} ligatures active.`);
    } else {
      setStatus("error", `Lig-EN loaded, but ${ligatures.length - passed} test(s) failed.`);
    }
  }

  $("run").addEventListener("click", run);
  run();
})();
