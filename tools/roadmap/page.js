// Progressive enhancement of the roadmap page: without it the groups keep their own state (the
// implemented group closed, the others open) and the buttons stay hidden.
(() => {
  const groups = () => document.querySelectorAll("details.grp");
  document.querySelectorAll(".tall").forEach((b) => (b.onclick = () => groups().forEach((d) => (d.open = true))));
  document.querySelectorAll(".tnone").forEach((b) => (b.onclick = () => groups().forEach((d) => (d.open = false))));
  document.querySelectorAll(".bar").forEach((bar) => (bar.hidden = false));
})();
