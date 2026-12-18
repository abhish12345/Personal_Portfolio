const endpoint = process.env.CONTACT_ENDPOINT ||
  "https://script.google.com/macros/s/AKfycbwFW7P2FEHgIbzFCveV87XkPJk75qKnA51Dvpd3Ehy7NPnHPzypKFHRxWFRBmA0xRXj_g/exec";

module.exports = async function contact(req, res) {
  res.setHeader("Cache-Control", "no-store");
  const fail = code => res.status(code).json({ ok: false });
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    return fail(405);
  }
  if (req.headers["content-type"]?.split(";")[0] !== "application/json") return fail(415);
  const { Name, Email, Message, Website } = req.body || {};
  const valid = (value, limit) => typeof value === "string" && value.trim() && value.length <= limit;
  if (Website || !valid(Name, 100) || !valid(Email, 150) || !valid(Message, 2000) ||
      !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(Email.trim())) return fail(400);

  // Keep user input literal when Apps Script writes to Sheets.
  const literal = value => value.trim().replace(/^=/, "'=");
  try {
    const response = await fetch(endpoint, {
      method: "POST",
      body: new URLSearchParams({ Name: literal(Name), Email: literal(Email), Message: literal(Message) }),
      signal: AbortSignal.timeout(8000)
    });
    if (!response.ok) return fail(502);
    const text = (await response.text()).trim();
    if (!/^success$/i.test(text)) {
      const data = JSON.parse(text);
      if (data.error || !(data.result === "success" || data.status === "success" ||
          data.success === true || data.ok === true)) return fail(502);
    }
    return res.status(200).json({ ok: true });
  } catch (error) {
    return fail(error.name === "TimeoutError" ? 504 : 502);
  }
};
