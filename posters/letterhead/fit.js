// Size every [data-fit] line so its text spans exactly data-fit px.
function fitAll(){
  document.querySelectorAll('[data-fit]').forEach(function(el){
    var target = +el.dataset.fit, lo = 8, hi = 700;
    for (var i = 0; i < 32; i++) {
      var m = (lo + hi) / 2; el.style.fontSize = m + 'px';
      if (el.getBoundingClientRect().width > target) hi = m; else lo = m;
    }
    el.style.fontSize = lo + 'px';
  });
  document.body.classList.add('ready');
}
document.fonts.ready.then(fitAll);
