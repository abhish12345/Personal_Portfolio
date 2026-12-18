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

(() => {
  const form = document.getElementById("contact-form");
  const status = document.getElementById("msg");
  if (!form || !status) return;
  const submit = form.querySelector('[type="submit"]');
  const payload = () => JSON.stringify(Object.fromEntries(new FormData(form)));
  submit.disabled = false;
  form.addEventListener("submit", async event => {
    event.preventDefault();
    if (submit.disabled) return;
    const body = payload();
    submit.disabled = true;
    form.setAttribute("aria-busy", "true");
    status.classList.remove("is-error", "is-success");
    status.textContent = "Sending…";
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 15000);
    try {
      const response = await fetch(form.action, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body,
        signal: controller.signal
      });
      if (!response.ok || (await response.json()).ok !== true) throw new Error();
      if (payload() === body) form.reset();
      status.classList.add("is-success");
      status.textContent = "Thank you. Your message was received.";
    } catch {
      status.classList.add("is-error");
      status.textContent = "Receipt unconfirmed. Your draft is still here. Email me at ";
      const link = document.createElement("a");
      link.textContent = "abhishekkumarnwd71@gmail.com";
      link.href = "mailto:" + link.textContent;
      status.append(link);
    } finally {
      clearTimeout(timer);
      submit.disabled = false;
      form.removeAttribute("aria-busy");
    }
  });
})();
