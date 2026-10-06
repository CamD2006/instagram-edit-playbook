// Collect status ids from an X search results page, for the UFCR social library.
//
// 1. In a browser that can view X, open:  https://x.com/search?q=from%3AUFCR%20filter%3Avideos&f=live
//    (repeat later with filter:media and with the profile's Videos tab; each pass adds to the same list).
// 2. Paste this whole file into the page console (or run it through a browser-automation tool), once to
//    define the collector. Each call of  await window.__c()  records the visible posts, scrolls 1400 px and
//    returns "<count> <oldest date seen>". Call it repeatedly (3 s apart) until the count stops growing.
// 3. Export:  copy(Object.values(window.__all).join("\n"))  and save it as $CRAWL_DIR/xlist.txt.
//
// Line format: <status id> <ISO minute> <has video 0/1> <author> <is quote/retweet 0/1>
// x_download.sh tries every id; posts without a video fail harmlessly and are logged.
window.__all = window.__all || {};
window.__c = async () => {
  document.querySelectorAll('article').forEach(a => {
    const t = a.querySelector('a[href*="/status/"] time');
    if (!t) return;
    const m = t.closest('a').getAttribute('href').match(/^\/([^/]+)\/status\/(\d+)/);
    if (!m) return;
    const k = m[2];
    const v = a.querySelector('video,[data-testid="videoPlayer"],[data-testid="videoComponent"]') ? 1 : 0;
    const p = window.__all[k];
    window.__all[k] = [k, t.getAttribute('datetime').slice(0, 16),
                       (p && p.split(' ')[2] === '1') ? 1 : v, m[1],
                       a.querySelectorAll('time').length > 1 ? 1 : 0].join(' ');
  });
  window.scrollBy(0, 1400);
  await new Promise(r => setTimeout(r, 3000));
  const e = Object.values(window.__all);
  return e.length + ' ' + e.map(x => x.split(' ')[1]).sort()[0];
};
