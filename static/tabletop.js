/* ==========================================================================
   Hanita Portfolio — Tabletop Interactions, WebGL Swirl, Theme, SFX & Modals
   ========================================================================== */

(function () {
  "use strict";

  var prefersReducedMotion =
    window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var isTouchDevice =
    window.matchMedia && window.matchMedia("(hover: none)").matches;

  /* ------------------------------------------------------------------------
     1. 3-Way Catppuccin Theme Switcher (System / Latte / Mocha)
     ------------------------------------------------------------------------ */
  var THEME_KEY = "portfolio-theme";
  var themeButtons = Array.prototype.slice.call(
    document.querySelectorAll("[data-theme-choice]")
  );
  var mediaDark = window.matchMedia
    ? window.matchMedia("(prefers-color-scheme: dark)")
    : null;

  function resolveTheme(choice) {
    if (choice === "latte") return "latte";
    if (choice === "mocha") return "mocha";
    return mediaDark && !mediaDark.matches ? "latte" : "mocha";
  }

  function applyTheme(choice, persist) {
    var resolved = resolveTheme(choice);
    document.documentElement.setAttribute("data-theme", resolved);
    document.documentElement.setAttribute("data-theme-pref", choice);

    themeButtons.forEach(function (btn) {
      btn.setAttribute(
        "aria-pressed",
        btn.getAttribute("data-theme-choice") === choice ? "true" : "false"
      );
    });

    if (persist) {
      try {
        localStorage.setItem(THEME_KEY, choice);
      } catch (e) {}
    }

    if (typeof window.__updateSwirlPalette === "function") {
      window.__updateSwirlPalette(resolved);
    }
  }

  var initialChoice = "mocha";
  try {
    var savedTheme = localStorage.getItem(THEME_KEY);
    if (savedTheme === "system" || savedTheme === "latte" || savedTheme === "mocha") {
      initialChoice = savedTheme;
    } else if (savedTheme === "light") {
      initialChoice = "latte";
    } else if (savedTheme === "dark") {
      initialChoice = "mocha";
    }
  } catch (e) {}

  applyTheme(initialChoice, false);

  themeButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      var choice = btn.getAttribute("data-theme-choice");
      applyTheme(choice, true);
      playSfx("tick");
    });
  });

  if (mediaDark && mediaDark.addEventListener) {
    mediaDark.addEventListener("change", function () {
      if (document.documentElement.getAttribute("data-theme-pref") === "system") {
        applyTheme("system", false);
      }
    });
  }

  /* ------------------------------------------------------------------------
     2. Subtle Web Audio Tabletop SFX (Zero External Audio Files)
     ------------------------------------------------------------------------ */
  var SFX_KEY = "portfolio-sfx";
  var sfxBtn = document.getElementById("sfx-toggle");
  var sfxEnabled = true;
  var audioCtx = null;
  var lastSfxAt = 0;

  try {
    if (localStorage.getItem(SFX_KEY) === "off") {
      sfxEnabled = false;
    }
  } catch (e) {}

  function syncSfxButton() {
    if (!sfxBtn) return;
    sfxBtn.setAttribute("aria-pressed", sfxEnabled ? "true" : "false");
    sfxBtn.setAttribute(
      "aria-label",
      sfxEnabled ? "Mute tabletop sound effects" : "Enable tabletop sound effects"
    );
    var onIcon = sfxBtn.querySelector(".sfx-icon-on");
    var offIcon = sfxBtn.querySelector(".sfx-icon-off");
    if (onIcon) onIcon.style.display = sfxEnabled ? "block" : "none";
    if (offIcon) offIcon.style.display = sfxEnabled ? "none" : "block";
  }

  syncSfxButton();

  if (sfxBtn) {
    sfxBtn.addEventListener("click", function () {
      sfxEnabled = !sfxEnabled;
      try {
        localStorage.setItem(SFX_KEY, sfxEnabled ? "on" : "off");
      } catch (e) {}
      syncSfxButton();
      if (sfxEnabled) {
        playSfx("flip");
      }
    });
  }

  function ensureAudioContext() {
    if (!sfxEnabled || prefersReducedMotion) return null;
    if (!audioCtx) {
      var Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return null;
      try {
        audioCtx = new Ctx();
      } catch (e) {
        return null;
      }
    }
    if (audioCtx.state === "suspended") {
      audioCtx.resume().catch(function () {});
    }
    return audioCtx;
  }

  function playSfx(kind) {
    if (!sfxEnabled || prefersReducedMotion) return;
    var nowMs = Date.now();
    if (kind === "hover" && nowMs - lastSfxAt < 75) return;
    lastSfxAt = nowMs;

    var ctx = ensureAudioContext();
    if (!ctx) return;

    var now = ctx.currentTime;
    var osc = ctx.createOscillator();
    var gain = ctx.createGain();
    osc.connect(gain);
    gain.connect(ctx.destination);

    if (kind === "hover" || kind === "tick") {
      osc.type = "triangle";
      osc.frequency.setValueAtTime(kind === "tick" ? 540 : 420, now);
      osc.frequency.exponentialRampToValueAtTime(240, now + 0.035);
      gain.gain.setValueAtTime(0.035, now);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.04);
      osc.start(now);
      osc.stop(now + 0.045);
    } else if (kind === "deal") {
      osc.type = "sine";
      osc.frequency.setValueAtTime(280, now);
      osc.frequency.exponentialRampToValueAtTime(520, now + 0.075);
      gain.gain.setValueAtTime(0.045, now);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.085);
      osc.start(now);
      osc.stop(now + 0.09);
    } else if (kind === "flip") {
      osc.type = "triangle";
      osc.frequency.setValueAtTime(360, now);
      osc.frequency.exponentialRampToValueAtTime(660, now + 0.09);
      gain.gain.setValueAtTime(0.05, now);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.11);
      osc.start(now);
      osc.stop(now + 0.12);
    }
  }

  /* ------------------------------------------------------------------------
     3. Balatro-Style Swirling Tabletop WebGL Shader (.bg-swirl)
     ------------------------------------------------------------------------ */
  (function initSwirlCanvas() {
    var canvas = document.getElementById("bg-swirl");
    if (!canvas) return;
    var gl =
      canvas.getContext("webgl", { alpha: false, antialias: false, powerPreference: "low-power" }) ||
      canvas.getContext("experimental-webgl");
    if (!gl) return;

    var vertSrc =
      "attribute vec2 aPos; varying vec2 vUv; void main(){ vUv = aPos * 0.5 + 0.5; gl_Position = vec4(aPos, 0.0, 1.0); }";

    var fragSrc = [
      "precision mediump float;",
      "varying vec2 vUv;",
      "uniform vec2 uRes;",
      "uniform float uTime;",
      "uniform vec3 uColA;",
      "uniform vec3 uColB;",
      "uniform vec3 uColC;",
      "uniform vec3 uAccent;",
      "void main() {",
      "  vec2 uv = (gl_FragCoord.xy - 0.5 * uRes) / min(uRes.x, uRes.y);",
      "  float dist = length(uv);",
      "  float angle = atan(uv.y, uv.x);",
      "  float twist = angle + 0.95 / (dist + 0.55) + uTime * 0.12;",
      "  vec2 p = vec2(cos(twist), sin(twist)) * dist * 1.45;",
      "  for (int i = 0; i < 4; i++) {",
      "    p += 0.28 * sin(p.yx * 2.15 + vec2(uTime * 0.14, -uTime * 0.11));",
      "  }",
      "  float band1 = 0.5 + 0.5 * sin(p.x * 3.1 + p.y * 2.2 - uTime * 0.18);",
      "  float band2 = 0.5 + 0.5 * cos(p.y * 3.4 - p.x * 1.8 + uTime * 0.15);",
      "  vec3 col = mix(uColA, uColB, band1);",
      "  col = mix(col, uColC, band2 * 0.55);",
      "  float ribbon = smoothstep(0.68, 0.98, band1 * band2);",
      "  col = mix(col, uAccent, ribbon * 0.32);",
      "  float vig = smoothstep(1.38, 0.22, dist);",
      "  col *= mix(0.84, 1.04, vig);",
      "  gl_FragColor = vec4(col, 1.0);",
      "}",
    ].join("\n");

    function compile(type, src) {
      var s = gl.createShader(type);
      gl.shaderSource(s, src);
      gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) return null;
      return s;
    }

    var vs = compile(gl.VERTEX_SHADER, vertSrc);
    var fs = compile(gl.FRAGMENT_SHADER, fragSrc);
    if (!vs || !fs) return;

    var prog = gl.createProgram();
    gl.attachShader(prog, vs);
    gl.attachShader(prog, fs);
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return;
    gl.useProgram(prog);

    var buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(
      gl.ARRAY_BUFFER,
      new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]),
      gl.STATIC_DRAW
    );
    var locPos = gl.getAttribLocation(prog, "aPos");
    gl.enableVertexAttribArray(locPos);
    gl.vertexAttribPointer(locPos, 2, gl.FLOAT, false, 0, 0);

    var uRes = gl.getUniformLocation(prog, "uRes");
    var uTime = gl.getUniformLocation(prog, "uTime");
    var uColA = gl.getUniformLocation(prog, "uColA");
    var uColB = gl.getUniformLocation(prog, "uColB");
    var uColC = gl.getUniformLocation(prog, "uColC");
    var uAccent = gl.getUniformLocation(prog, "uAccent");

    var palettes = {
      mocha: {
        a: [0.063, 0.067, 0.086],
        b: [0.094, 0.102, 0.145],
        c: [0.125, 0.133, 0.192],
        accent: [0.22, 0.195, 0.31],
      },
      latte: {
        a: [0.894, 0.902, 0.918],
        b: [0.855, 0.867, 0.89],
        c: [0.812, 0.827, 0.859],
        accent: [0.773, 0.792, 0.831],
      },
    };

    var currentPal = palettes[document.documentElement.getAttribute("data-theme") === "latte" ? "latte" : "mocha"];

    function resize() {
      var dpr = Math.min(window.devicePixelRatio || 1, 1.5);
      canvas.width = Math.max(1, Math.floor(window.innerWidth * dpr));
      canvas.height = Math.max(1, Math.floor(window.innerHeight * dpr));
      gl.viewport(0, 0, canvas.width, canvas.height);
    }

    function renderFrame(seconds) {
      gl.uniform2f(uRes, canvas.width, canvas.height);
      gl.uniform1f(uTime, seconds);
      gl.uniform3fv(uColA, currentPal.a);
      gl.uniform3fv(uColB, currentPal.b);
      gl.uniform3fv(uColC, currentPal.c);
      gl.uniform3fv(uAccent, currentPal.accent);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    }

    window.__updateSwirlPalette = function (themeName) {
      currentPal = palettes[themeName === "latte" ? "latte" : "mocha"];
      if (prefersReducedMotion) renderFrame(42.0);
    };

    resize();
    window.addEventListener("resize", resize);

    if (prefersReducedMotion) {
      renderFrame(42.0);
      return;
    }

    var start = performance.now();
    function loop(now) {
      if (!document.hidden) {
        renderFrame((now - start) * 0.001 + 12.0);
      }
      requestAnimationFrame(loop);
    }
    requestAnimationFrame(loop);
  })();

  /* ------------------------------------------------------------------------
     4. 5-Deck Tabletop Switching & Live Card Search
     ------------------------------------------------------------------------ */
  var dockButtons = Array.prototype.slice.call(
    document.querySelectorAll(".deck-card[data-deck]")
  );
  var filterPills = Array.prototype.slice.call(
    document.querySelectorAll(".deck-pill[data-filter-deck]")
  );
  var aboutSection = document.getElementById("about-section");
  var scrabbleBanner = document.getElementById("scrabble-banner");
  var cardsSection = document.getElementById("cards-section");
  var commentsSection = document.getElementById("comments");
  var searchInput = document.getElementById("card-search");
  var emptySearchState = document.getElementById("empty-search-state");
  var tableCards = Array.prototype.slice.call(
    document.querySelectorAll("#card-grid .play-card")
  );

  var activeDeck = "all";

  function applyDeckView(deck, opts) {
    opts = opts || {};
    activeDeck = deck || "all";

    var query = searchInput ? searchInput.value.trim().toLowerCase() : "";

    dockButtons.forEach(function (btn) {
      var isThis = btn.getAttribute("data-deck") === activeDeck;
      btn.classList.toggle("is-active", isThis);
      btn.setAttribute("aria-pressed", isThis ? "true" : "false");
    });

    filterPills.forEach(function (pill) {
      var isThis = pill.getAttribute("data-filter-deck") === activeDeck;
      pill.classList.toggle("is-active", isThis);
      pill.setAttribute("aria-pressed", isThis ? "true" : "false");
    });

    // Show/hide major tabletop sections based on active deck + search query
    var searching = query.length > 0;
    if (aboutSection) {
      var showAbout = !searching && (activeDeck === "all" || activeDeck === "about");
      aboutSection.classList.toggle("is-hidden", !showAbout);
    }
    if (scrabbleBanner) {
      scrabbleBanner.classList.toggle("is-hidden", activeDeck !== "about");
    }
    if (cardsSection) {
      var showCards =
        searching ||
        activeDeck === "all" ||
        activeDeck === "projects" ||
        activeDeck === "skills" ||
        activeDeck === "links";
      cardsSection.classList.toggle("is-hidden", !showCards);
    }
    if (commentsSection) {
      var showComments = !searching && (activeDeck === "all" || activeDeck === "comments");
      commentsSection.classList.toggle("is-hidden", !showComments);
    }

    // Filter cards & trigger staggered deal animation
    var visibleCount = 0;
    tableCards.forEach(function (card) {
      var group = card.getAttribute("data-deck-group") || "";
      var haystack = (card.getAttribute("data-search") || "").toLowerCase();
      var matchesDeck =
        searching || activeDeck === "all" || group === activeDeck;
      var matchesSearch = !searching || haystack.indexOf(query) !== -1;
      var show = matchesDeck && matchesSearch;

      card.classList.toggle("is-hidden", !show);
      if (show) {
        if (opts.animate && !prefersReducedMotion) {
          card.classList.remove("is-dealing");
          void card.offsetWidth;
          card.style.setProperty("--deal-delay", Math.min(visibleCount * 38, 280) + "ms");
          card.classList.add("is-dealing");
        }
        visibleCount++;
      }
    });

    if (emptySearchState) {
      emptySearchState.classList.toggle("is-hidden", !(searching && visibleCount === 0));
    }

    if (opts.scrollToComments && commentsSection) {
      commentsSection.scrollIntoView({ behavior: prefersReducedMotion ? "auto" : "smooth", block: "start" });
    }
  }

  var isLoggedIn = document.body.getAttribute("data-logged-in") === "true";

  function promptLoginIfGuest(triggerEl) {
    if (isLoggedIn) return;
    if (typeof openModal === "function") {
      openModal("modal-login-required", triggerEl);
    }
  }

  dockButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      var deck = btn.getAttribute("data-deck");
      if (searchInput && searchInput.value) {
        searchInput.value = "";
      }
      var nextDeck = activeDeck === deck ? "all" : deck;
      playSfx("deal");
      applyDeckView(nextDeck, {
        animate: true,
        scrollToComments: nextDeck === "comments",
      });
      if (nextDeck === "comments") {
        promptLoginIfGuest(btn);
      }
    });
  });

  filterPills.forEach(function (pill) {
    pill.addEventListener("click", function () {
      var deck = pill.getAttribute("data-filter-deck");
      if (searchInput && searchInput.value) {
        searchInput.value = "";
      }
      playSfx("deal");
      applyDeckView(deck, {
        animate: true,
        scrollToComments: deck === "comments",
      });
      if (deck === "comments") {
        promptLoginIfGuest(pill);
      }
    });
  });

  Array.prototype.slice
    .call(document.querySelectorAll("a[data-filter-deck]"))
    .forEach(function (link) {
      link.addEventListener("click", function (e) {
        var deck = link.getAttribute("data-filter-deck");
        if (!deck) return;
        e.preventDefault();
        if (searchInput && searchInput.value) {
          searchInput.value = "";
        }
        playSfx("deal");
        applyDeckView(deck, {
          animate: true,
          scrollToComments: deck === "comments",
        });
        if (deck === "comments") {
          promptLoginIfGuest(link);
        }
      });
    });

  if (searchInput) {
    searchInput.addEventListener("input", function () {
      applyDeckView(activeDeck, { animate: false });
    });
  }

  // Respect URL hash on initial load (e.g. redirect to /#comments or /#projects)
  var initialHash = (window.location.hash || "").replace("#", "");
  if (initialHash === "projects") {
    applyDeckView("projects", { animate: false });
  } else if (initialHash === "skills") {
    applyDeckView("skills", { animate: false });
  } else if (initialHash === "links") {
    applyDeckView("links", { animate: false });
  } else if (initialHash === "about") {
    applyDeckView("about", { animate: false });
  } else if (initialHash === "comments") {
    applyDeckView("comments", { animate: false, scrollToComments: true });
  } else {
    applyDeckView("all", { animate: false });
  }

  /* ------------------------------------------------------------------------
     5. Desktop 3D Mouse Tilt + Satin Catch-Light Sheen on Playing Cards
     ------------------------------------------------------------------------ */
  if (!prefersReducedMotion && !isTouchDevice) {
    var tiltCards = Array.prototype.slice.call(document.querySelectorAll(".play-card"));
    tiltCards.forEach(function (card) {
      card.addEventListener("mouseenter", function () {
        playSfx("hover");
      });
      card.addEventListener("mousemove", function (e) {
        var rect = card.getBoundingClientRect();
        var px = (e.clientX - rect.left) / rect.width;
        var py = (e.clientY - rect.top) / rect.height;
        var ry = (px - 0.5) * 12;
        var rx = (0.5 - py) * 10;
        card.style.setProperty("--rx", rx.toFixed(2) + "deg");
        card.style.setProperty("--ry", ry.toFixed(2) + "deg");
        card.style.setProperty("--mx", (px * 100).toFixed(1) + "%");
        card.style.setProperty("--my", (py * 100).toFixed(1) + "%");
      });
      card.addEventListener("mouseleave", function () {
        card.style.setProperty("--rx", "0deg");
        card.style.setProperty("--ry", "0deg");
      });
    });
  }

  /* ------------------------------------------------------------------------
     6. 3D Flip-Card Detail Modal (#card-modal)
     ------------------------------------------------------------------------ */
  var modalBackdrop = document.getElementById("card-modal");
  var modalBodySlot = document.getElementById("modal-body-slot");
  var modalCloseBtn = document.getElementById("modal-close-btn");
  var lastTrigger = null;

  function openModal(templateId, triggerEl) {
    if (!modalBackdrop || !modalBodySlot) return;
    var tpl = document.getElementById(templateId);
    if (!tpl) return;

    lastTrigger = triggerEl || document.activeElement;
    modalBodySlot.innerHTML = "";
    modalBodySlot.appendChild(tpl.content.cloneNode(true));

    modalBackdrop.classList.add("is-open");
    modalBackdrop.setAttribute("aria-hidden", "false");
    document.body.style.overflow = "hidden";
    playSfx("flip");

    if (modalCloseBtn) {
      modalCloseBtn.focus();
    }
  }

  function closeModal() {
    if (!modalBackdrop || !modalBackdrop.classList.contains("is-open")) return;
    modalBackdrop.classList.remove("is-open");
    modalBackdrop.setAttribute("aria-hidden", "true");
    document.body.style.overflow = "";
    playSfx("tick");
    if (lastTrigger && typeof lastTrigger.focus === "function") {
      lastTrigger.focus();
    }
  }

  document.addEventListener("click", function (e) {
    var trigger = e.target.closest("[data-modal-id]");
    if (trigger) {
      e.preventDefault();
      openModal(trigger.getAttribute("data-modal-id"), trigger);
    }
  });

  if (modalCloseBtn) {
    modalCloseBtn.addEventListener("click", closeModal);
  }

  if (modalBackdrop) {
    modalBackdrop.addEventListener("click", function (e) {
      if (e.target === modalBackdrop) {
        closeModal();
      }
    });
  }

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      closeModal();
    }
  });
})();
