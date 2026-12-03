(() => {
  "use strict";

  const toggle = document.getElementById("liga");
  const history = document.getElementById("history");
  const size = document.getElementById("size");
  const sizeValue = document.getElementById("size-value");
  const sample = document.getElementById("sample");

  const apply = () => {
    const liga = toggle.checked ? 1 : 0;
    const historical = history.checked ? 1 : 0;
    document.documentElement.style.setProperty("--size", `${size.value}px`);
    sizeValue.textContent = size.value;
    if (sample) {
      sample.style.fontFeatureSettings = `"liga" ${liga}, "ss09" ${historical}`;
    }
    try {
      localStorage.setItem(
        "ligen",
        JSON.stringify({ liga: toggle.checked, history: history.checked, size: size.value }),
      );
    } catch (_) {
      /* storage may be unavailable */
    }
  };

  try {
    const saved = JSON.parse(localStorage.getItem("ligen") || "null");
    if (saved) {
      toggle.checked = saved.liga !== false;
      history.checked = saved.history === true;
      size.value = saved.size || size.value;
    }
  } catch (_) {
    /* nothing to restore */
  }

  toggle.addEventListener("change", apply);
  history.addEventListener("change", apply);
  size.addEventListener("input", apply);
  apply();

  const tbody = document.getElementById("ligatures");
  if (!tbody || !Array.isArray(window.LIGATURES)) return;

  const cell = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    node.textContent = text;
    return node;
  };

  for (const lig of window.LIGATURES) {
    const row = document.createElement("tr");
    row.append(
      cell("td", "spelling", lig.grapheme),
      cell("td", "sound", lig.sound),
      cell("td", "example", lig.example),
      cell("td", "rendered", lig.example),
      cell("td", "historical", lig.example),
    );
    tbody.append(row);
  }
})();
