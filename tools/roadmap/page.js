// Progressive enhancement of the roadmap page: without it the groups keep their own state (the
// implemented group closed, the others open) and the buttons stay hidden.
(() => {
  const groups = () => document.querySelectorAll("details.grp");
  document.querySelectorAll(".tall").forEach((b) => (b.onclick = () => groups().forEach((d) => (d.open = true))));
  document.querySelectorAll(".tnone").forEach((b) => (b.onclick = () => groups().forEach((d) => (d.open = false))));
  document.querySelectorAll(".bar").forEach((bar) => (bar.hidden = false));
  // Mermaid comes from the network; without it the diagrams stay readable as text. The fixed sizes make a
  // narrow window scroll a diagram instead of shrinking it, and the padding keeps lane titles off the bars.
  if (window.mermaid) {
    window.mermaid.initialize({
      startOnLoad: true,
      flowchart: { useMaxWidth: false },
      gantt: { leftPadding: 240, useWidth: 1200, useMaxWidth: false },
    });
  }
})();
