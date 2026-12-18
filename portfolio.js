/* Experience starts with the January 2024 internship. */
(() => {
  const now = new Date();
  const months = (now.getFullYear() - 2024) * 12 + now.getMonth();
  document.querySelectorAll('[data-tenure]').forEach(el => {
    el.textContent = Math.floor(months / 6) / 2 + '+';
  });
  const copy = document.querySelector('.copy-address');
  if (copy && navigator.clipboard) {
    copy.hidden = false;
    copy.addEventListener('click', async () => {
      const email = document.querySelector('.contact-item[href^="mailto:"]').href.slice(7);
      try {
        await navigator.clipboard.writeText(email);
        copy.textContent = 'Email copied';
      } catch {
        copy.textContent = 'Select the address above to copy';
      }
      setTimeout(() => { copy.textContent = 'Copy email'; }, 2500);
    });
  }
})();
