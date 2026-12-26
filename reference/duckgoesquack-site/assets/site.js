/* DuckGoesQuack — progressive enhancement only.
   Every page is fully usable with JavaScript disabled. */
(function () {
  "use strict";

  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* --- Entrance choreography. The `.js` class is set by an inline script in
         each page's <head>, before first paint, so there is no flash. --- */
  function boot() { document.documentElement.classList.add("booted"); }
  if (document.readyState === "complete") boot();
  else window.addEventListener("load", boot, { once: true });
  window.setTimeout(boot, 1200);   // never let the entrance hold content hostage

  /* --- Scroll progress rule under the header. --- */
  var bar = document.querySelector(".progress");
  if (bar) {
    var tick = false;
    var paint = function () {
      tick = false;
      var de = document.documentElement;
      var max = de.scrollHeight - window.innerHeight;
      var p = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
      bar.style.transform = "scaleX(" + p.toFixed(4) + ")";
    };
    window.addEventListener("scroll", function () {
      if (!tick) { tick = true; window.requestAnimationFrame(paint); }
    }, { passive: true });
    window.addEventListener("resize", paint, { passive: true });
    paint();
  }

  /* --- The duck blinks. Only while on screen, at random intervals, and
         never under reduced motion. Clicking it gets a reaction. --- */
  var stage = document.querySelector(".mark-stage");
  if (stage && !reduceMotion) {
    var timer = null, visible = true;

    var blink = function () {
      stage.classList.remove("blinking");
      void stage.offsetWidth;                 // restart the animation
      stage.classList.add("blinking");
      window.setTimeout(function () { stage.classList.remove("blinking"); }, 340);
    };

    var schedule = function () {
      window.clearTimeout(timer);
      timer = window.setTimeout(function () {
        if (visible && !document.hidden) blink();
        schedule();
      }, 3200 + Math.random() * 5200);
    };

    if ("IntersectionObserver" in window) {
      visible = false;
      new IntersectionObserver(function (entries) {
        visible = entries[0].isIntersecting;
        if (visible) schedule(); else window.clearTimeout(timer);
      }, { threshold: 0.35 }).observe(stage);
    } else {
      schedule();
    }

    // Pure decoration, so the mark stays out of the tab order; a click is a
    // bonus for whoever is already looking at it.
    stage.addEventListener("click", function () {
      window.clearTimeout(timer);
      blink();
      schedule();
    });
  }

  /* --- Reveal on scroll: arm only what is below the fold, then watch it.
         Anything already in view is never hidden, so a stalled observer
         can never leave content invisible. --- */
  var revealables = document.querySelectorAll(".reveal");
  if (!reduceMotion && "IntersectionObserver" in window) {
    var vh = window.innerHeight || document.documentElement.clientHeight;
    var armed = [];
    revealables.forEach(function (el) {
      if (el.getBoundingClientRect().top > vh * 0.9) {
        el.classList.add("is-armed");
        armed.push(el);
      }
    });

    if (armed.length) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          var el = entry.target;
          // Stagger siblings slightly so a grid reveals as one gesture.
          var i = Array.prototype.indexOf.call(el.parentNode.children, el);
          el.style.transitionDelay = Math.min(i, 4) * 60 + "ms";
          el.classList.add("is-in");
          io.unobserve(el);
        });
      }, { rootMargin: "0px 0px -8% 0px", threshold: 0.05 });
      armed.forEach(function (el) { io.observe(el); });
    }
  }

  /* --- Contact form: posts to our own Pages Function at /api/contact.
         The endpoint verifies Turnstile and reports honestly if it cannot send.
         Nothing here composes a mailto: there is deliberately no address in the
         page for it to use. --- */
  var form = document.querySelector("[data-contact-form]");
  if (form) {
    var status = document.querySelector("[data-form-status]");

    function say(message, state) {
      if (!status) return;
      status.hidden = false;
      status.setAttribute("data-state", state || "info");
      status.textContent = message;
      status.focus();
    }

    /* Turnstile is the one third-party script on the site, so it is not fetched
       until the visitor actually engages with the form. Someone who reads the
       page and leaves makes no request to Cloudflare at all. */
    var turnstileLoading = false;
    function loadTurnstile() {
      if (turnstileLoading || window.turnstile) return;
      turnstileLoading = true;
      var s = document.createElement("script");
      s.src = "https://challenges.cloudflare.com/turnstile/v0/api.js";
      s.async = true;
      s.defer = true;
      document.head.appendChild(s);
    }
    form.addEventListener("pointerdown", loadTurnstile, { once: true });
    form.addEventListener("focusin", loadTurnstile, { once: true });

    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var btn = form.querySelector('button[type="submit"]');
      var payload = {};
      new FormData(form).forEach(function (value, key) { payload[key] = value; });

      if (btn) btn.disabled = true;
      say("Sending…", "info");

      fetch(form.getAttribute("action"), {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify(payload)
      })
        .then(function (res) {
          return res.json().then(
            function (json) { return { ok: res.ok, json: json }; },
            function () { return { ok: false, json: {} }; }
          );
        })
        .then(function (res) {
          var j = res.json || {};
          if (j.ok) {
            say("Sent. If it needs a reply, one is coming within two working days.", "ok");
            form.reset();
          } else if (j.error === "not_configured") {
            say(j.message || "This form cannot deliver mail yet. Please use a channel above.", "warn");
          } else if (j.error === "invalid_fields") {
            say("Please check: " + (j.fields || []).join(", ") + ".", "bad");
          } else if (j.error === "turnstile_failed") {
            say("The bot check did not complete. Please try again.", "bad");
          } else {
            say("That did not go through. Please use a channel above.", "bad");
          }
        })
        .catch(function () {
          say("Could not reach the server. Please use a channel above.", "bad");
        })
        .then(function () {
          if (btn) btn.disabled = false;
          if (window.turnstile) window.turnstile.reset();
        });
    });
  }

  /* --- Footer year. --- */
  var year = document.querySelector("[data-year]");
  if (year) year.textContent = String(new Date().getFullYear());
})();
