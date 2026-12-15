// Progressive enhancement of the roadmap page: without it every group is open and every EPIC shown.
(() => {
  const body = document.body;
  const toggle = document.getElementById("tpast");
  const archived = document.querySelectorAll("tr.past").length;
  const groups = () => document.querySelectorAll("details.grp");
  const hidePast = (on) => {
    body.classList.toggle("hide-past", on);
    toggle.setAttribute("aria-pressed", String(!on));
    toggle.textContent = on ? `Show past EPICs (${archived})` : "Hide past EPICs";
  };
  toggle.onclick = () => hidePast(!body.classList.contains("hide-past"));
  document.getElementById("tall").onclick = () => groups().forEach((d) => (d.open = true));
  document.getElementById("tnone").onclick = () => groups().forEach((d) => (d.open = false));
  hidePast(true);
  document.querySelector(".bar").hidden = false;
})();
