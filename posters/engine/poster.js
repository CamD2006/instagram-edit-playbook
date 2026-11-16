// Shared poster helpers. <script src="../../../engine/poster.js"></script>
// data-fit="W"  : scale font-size so the element's ink width is exactly W px (single-line display type)
// data-fith="H" : same, by height
function fitAll() {
  document.querySelectorAll('[data-fit],[data-fith]').forEach(e => {
    e.style.whiteSpace = 'nowrap'; e.style.display = 'inline-block';
    const fs = parseFloat(getComputedStyle(e).fontSize), r = e.getBoundingClientRect();
    const k = e.dataset.fit ? +e.dataset.fit / r.width : +e.dataset.fith / r.height;
    e.style.fontSize = (fs * k) + 'px';
  });
}
document.fonts.ready.then(fitAll);
