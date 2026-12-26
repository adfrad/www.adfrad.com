/**
 * Contact form endpoint — POST /api/contact
 *
 * WHY THIS EXISTS
 * The site used to print its email addresses in the page, which meant anyone
 * could lift them with a one-line regex. This endpoint is the replacement: no
 * address ever appears in the HTML, so there is nothing to harvest.
 *
 * CURRENTLY INERT ON PURPOSE.
 * Cloudflare Email Service requires the domain to be on Cloudflare DNS, and
 * duckgoesquack.com's nameservers are still at Squarespace Domains. Until that
 * changes there is no way to send, so this returns an explicit
 * `not_configured` error rather than pretending. A contact form that silently
 * swallows messages is worse than no contact form.
 * See HANDOFF.md D-24 for the activation steps.
 *
 * DEFENCE
 * Turnstile is verified server-side before anything else happens, so a bot has
 * to solve a real challenge to reach any of this logic. There is no rate
 * limiting here — a Pages Function is stateless and this is a low-value target;
 * Turnstile is the gate. Add a KV-backed limiter if it ever gets abused.
 */

const LIMITS = { name: 120, email: 254, message: 5000 };

/** Turnstile's server-side verification. */
async function verifyTurnstile(token, secret, ip) {
  if (!secret) return { ok: false, reason: "missing_secret" };
  if (!token) return { ok: false, reason: "missing_token" };

  const body = new FormData();
  body.append("secret", secret);
  body.append("response", token);
  if (ip) body.append("remoteip", ip);

  let res;
  try {
    res = await fetch(
      "https://challenges.cloudflare.com/turnstile/v0/siteverify",
      { method: "POST", body }
    );
  } catch (e) {
    // Fail closed: if we cannot verify, we do not accept the message.
    return { ok: false, reason: "verify_unavailable" };
  }

  const data = await res.json().catch(() => ({}));
  return data && data.success === true
    ? { ok: true }
    : { ok: false, reason: (data["error-codes"] || ["rejected"]).join(",") };
}

/** Deliberately permissive: we only need to catch obvious junk, not judge validity. */
function looksLikeEmail(v) {
  return typeof v === "string" && /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v);
}

function json(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "no-store",
      "x-content-type-options": "nosniff",
    },
  });
}

export async function onRequestPost(context) {
  const { request, env, waitUntil } = context;

  let fields;
  try {
    const ctype = request.headers.get("content-type") || "";
    fields = ctype.includes("application/json")
      ? await request.json()
      : Object.fromEntries(await request.formData());
  } catch (e) {
    return json({ ok: false, error: "bad_request" }, 400);
  }

  // Honeypot: a field real users never see. If it is filled, it is a bot, and we
  // answer as if it worked so it learns nothing.
  if (String(fields.company || "").length > 0) {
    return json({ ok: true, queued: false, note: "accepted" });
  }

  const verdict = await verifyTurnstile(
    fields["cf-turnstile-response"],
    env.TURNSTILE_SECRET,
    request.headers.get("cf-connecting-ip")
  );
  if (!verdict.ok) {
    return json({ ok: false, error: "turnstile_failed", detail: verdict.reason }, 403);
  }

  const name = String(fields.name || "").trim();
  const email = String(fields.email || "").trim();
  const message = String(fields.message || "").trim();
  const topic = String(fields.topic || "General").trim().slice(0, 40);

  const problems = [];
  if (name.length < 2) problems.push("name");
  if (!looksLikeEmail(email)) problems.push("email");
  if (message.length < 10) problems.push("message");
  if (name.length > LIMITS.name || email.length > LIMITS.email || message.length > LIMITS.message) {
    problems.push("too_long");
  }
  if (problems.length) {
    return json({ ok: false, error: "invalid_fields", fields: problems }, 422);
  }

  // ── Sending ───────────────────────────────────────────────────────────────
  // Requires the send_email binding AND an onboarded sending domain, both of
  // which need the domain on Cloudflare DNS. Until then this block is skipped
  // and we say so plainly.
  if (!env.EMAIL || typeof EmailMessage === "undefined") {
    return json(
      {
        ok: false,
        error: "not_configured",
        message:
          "Email delivery is not enabled on this deployment yet. Use one of the channels listed on the page.",
      },
      503
    );
  }

  const to = env.INBOX_ADDRESS;
  const from = env.FROM_ADDRESS;

  try {
    waitUntil(
      env.EMAIL.send(
        new EmailMessage({
          to,
          from,
          replyTo: email,
          subject: `Website enquiry (${topic}) — ${name}`,
          textBody:
            `${name} <${email}> wrote:\n\n${message}\n\n` +
            `Topic: ${topic}\n` +
            `Submitted: ${new Date().toISOString()}\n` +
            `Via: ${new URL(request.url).hostname}`,
        })
      )
    );
  } catch (e) {
    return json({ ok: false, error: "send_failed" }, 502);
  }

  return json({ ok: true });
}

export function onRequestGet() {
  // The form is the only intended caller. A GET tells you the state honestly.
  return json({ ok: false, error: "use_post", endpoints: ["POST /api/contact"] }, 405);
}

export function onRequestOther() {
  return json({ ok: false, error: "method_not_allowed" }, 405);
}
