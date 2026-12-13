(() => {
  const key = 'dark-mode-enabled';
  const body = document.body;
  const button = document.getElementById('theme-toggle');
  function apply(enabled) {
    body.classList.toggle('dark', enabled);
    if (button) {
      button.setAttribute('aria-label', 'Dark theme');
      button.setAttribute('aria-pressed', String(enabled));
    }
  }
  apply(localStorage.getItem(key) === 'true');
  if (button) button.addEventListener('click', () => {
    const enabled = !body.classList.contains('dark');
    apply(enabled);
    localStorage.setItem(key, String(enabled));
  });
  window.addEventListener('storage', event => {
    if (event.key === key || event.key === null) apply(localStorage.getItem(key) === 'true');
  });
})();
