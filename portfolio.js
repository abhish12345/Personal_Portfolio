/* Experience starts with the January 2024 internship. */
(() => {
  const now = new Date();
  const months = (now.getFullYear() - 2024) * 12 + now.getMonth();
  document.querySelectorAll('[data-tenure]').forEach(el => {
    el.textContent = Math.floor(months / 6) / 2 + '+';
  });
  const copy = document.querySelector('.copy-address');
  if (copy && navigator.clipboard) {
    const status = document.querySelector('.copy-status');
    let timer;
    copy.hidden = false;
    copy.addEventListener('click', async () => {
      const email = document.querySelector('.email-body a[href^="mailto:"]').href.slice(7);
      try {
        await navigator.clipboard.writeText(email);
        copy.dataset.result = 'success';
        status.textContent = 'Email copied';
      } catch {
        copy.dataset.result = 'error';
        status.textContent = 'Copy failed. Select the email address manually.';
      }
      clearTimeout(timer);
      timer = setTimeout(() => { delete copy.dataset.result; status.textContent = ''; }, 2500);
    });
  }
})();
