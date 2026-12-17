// Progressive enhancement of the roadmap page: without it the groups keep their own state (the
// implemented group closed, the others open) and the buttons stay hidden.
(() => {
  const groups = () => document.querySelectorAll("details.grp");
  document.getElementById("tall").onclick = () => groups().forEach((d) => (d.open = true));
  document.getElementById("tnone").onclick = () => groups().forEach((d) => (d.open = false));
  document.querySelector(".bar").hidden = false;
})();
