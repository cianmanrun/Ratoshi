(() => {
  const screen = document.body.dataset.screen;
  if (['feed', 'dial', 'contacts'].includes(screen)) return;

  // Resolve navigation from the script so nested entries also work on GitHub Pages.
  const root = new URL('../', document.currentScript.src);
  const destinations = [
    ['Skills', 'projects/'], ['Articles', 'articles/'], ['Web3 Finds', 'webweaver/'],
    ['Microblog', 'microblog.html'], ['Guestbook', 'guestbook.html']
  ];
  const bar = document.createElement('header');
  bar.className = 'desktop-bar';
  const brand = document.createElement('a');
  brand.className = 'desktop-brand';
  brand.href = root.href;
  const icon = document.createElement('img');
  icon.src = new URL('favicon.png', root).href;
  icon.alt = '';
  brand.append(icon, "Fattoo's Webspace");

  const nav = document.createElement('nav');
  nav.setAttribute('aria-label', 'Main navigation');
  const current = location.pathname.replace(/index\.html$/, '');
  for (const [name, path] of destinations) {
    const url = new URL(path, root);
    const link = document.createElement('a');
    link.href = url.href;
    link.textContent = name;
    if (current === url.pathname) link.setAttribute('aria-current', 'page');
    else if (path.endsWith('/') && current.startsWith(url.pathname)) link.setAttribute('aria-current', 'location');
    nav.append(link);
  }
  bar.append(brand, nav);
  document.body.prepend(bar);
})();
