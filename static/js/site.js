// Interactions du site BIFANIKE SARL (sans dépendance) :
// thème jour/nuit, menu mobile, diaporamas, logo animé,
// visionneuse d'album (page album et service choisi dans Réalisations), curseur personnalisé
// et formulaire de contact.
;(function () {
  "use strict"

  var reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches

  function writePref(key, value) {
    try {
      localStorage.setItem(key, value)
    } catch (e) {
      // Préférence non mémorisée (navigation privée), sans conséquence
    }
  }

  // Rejoue une animation CSS (équivalent du « key » React qui recréait l'élément)
  function replay(el) {
    if (!el) return
    el.style.animation = "none"
    void el.offsetWidth
    el.style.animation = ""
  }

  /* ---------- Thème jour / nuit ---------- */
  var toggle = document.querySelector("[data-theme-toggle]")
  function applyTheme(theme) {
    document.documentElement.dataset.theme = theme
    document.documentElement.style.colorScheme = theme
    if (!toggle) return
    var label = toggle.querySelector("[data-theme-label]")
    if (label) label.textContent = toggle.dataset["label" + (theme === "light" ? "Light" : "Dark")]
    var aria = toggle.dataset["aria" + (theme === "light" ? "Light" : "Dark")]
    toggle.setAttribute("aria-label", aria)
    toggle.setAttribute("title", aria)
  }
  applyTheme(document.documentElement.dataset.theme === "dark" ? "dark" : "light")
  if (toggle) {
    toggle.addEventListener("click", function () {
      var next = document.documentElement.dataset.theme === "dark" ? "light" : "dark"
      applyTheme(next)
      writePref("bifanike-theme", next)
    })
  }

  /* ---------- Menu mobile ---------- */
  var menuBtn = document.querySelector("[data-menu-toggle]")
  var nav = document.getElementById("main-nav")
  if (menuBtn && nav) {
    menuBtn.addEventListener("click", function () {
      var open = !nav.classList.contains("nav-open")
      nav.classList.toggle("nav-open", open)
      menuBtn.setAttribute("aria-expanded", String(open))
    })
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) {
        nav.classList.remove("nav-open")
        menuBtn.setAttribute("aria-expanded", "false")
      }
    })
  }

  /* ---------- Diaporamas (accueil, en-têtes de page, photos des services) ---------- */
  function setupSlider(root) {
    var slides = root.querySelectorAll("[data-slide]")
    var count = slides.length
    if (count < 2) return
    var delay = parseInt(root.dataset.delay || "5000", 10)
    var dots = root.querySelectorAll("[data-dot]")
    var pauseBtn = root.querySelector("[data-pause]")
    var line = root.querySelector("[data-replay]")
    var captionsEl = root.querySelector("[data-captions]")
    var captions = captionsEl ? JSON.parse(captionsEl.textContent) : null
    var caption = root.querySelector("[data-caption]")
    var index = 0
    var timer = null
    var paused = false // pause demandée par le bouton
    var hovered = false // survol / focus (photos des services)
    var chosen = false // photo choisie à la main : arrêt définitif (photos des services)

    function show(i) {
      index = (i + count) % count
      slides.forEach(function (s, n) {
        s.classList.toggle("is-active", n === index)
      })
      dots.forEach(function (d, n) {
        d.classList.toggle("active", n === index)
        if (n === index) replay(d.querySelector("i"))
      })
      if (captions && caption) {
        caption.querySelector("[data-caption-number]").textContent = captions[index].n
        caption.querySelector("[data-caption-text]").textContent = captions[index].c
        replay(caption)
      }
      replay(line)
      schedule()
    }

    function schedule() {
      window.clearTimeout(timer)
      if (paused || hovered || chosen || reducedMotion) return
      timer = window.setTimeout(function () {
        show(index + 1)
      }, delay)
    }

    dots.forEach(function (d) {
      d.addEventListener("click", function () {
        if (root.hasAttribute("data-detail")) chosen = true
        show(parseInt(d.dataset.dot, 10))
      })
    })
    var prev = root.querySelector("[data-prev]")
    var next = root.querySelector("[data-next]")
    if (prev) prev.addEventListener("click", function () { show(index - 1) })
    if (next) next.addEventListener("click", function () { show(index + 1) })
    if (pauseBtn) {
      pauseBtn.addEventListener("click", function () {
        paused = !paused
        pauseBtn.classList.toggle("is-paused", paused)
        pauseBtn.setAttribute("aria-label", pauseBtn.dataset[paused ? "labelPlay" : "labelPause"])
        schedule()
      })
    }
    if (root.hasAttribute("data-detail")) {
      var enter = function () { hovered = true; schedule() }
      var leave = function () { hovered = false; schedule() }
      root.addEventListener("pointerenter", enter)
      root.addEventListener("pointerleave", leave)
      root.addEventListener("focusin", enter)
      root.addEventListener("focusout", leave)
    }
    schedule()
  }
  document.querySelectorAll("[data-slider]").forEach(setupSlider)

  /* ---------- Cartes des pôles : toute la carte est cliquable ---------- */
  document.querySelectorAll(".service-card[data-href]").forEach(function (card) {
    card.addEventListener("click", function (e) {
      if (e.target.closest("a")) return
      window.location.href = card.dataset.href
    })
  })

  /* ---------- Logo animé de l'accueil ---------- */
  var introLogo = document.querySelector("[data-intro-logo]")
  if (introLogo) {
    // L'animation d'apparition (logo, coins, trait jaune ≈ 2 s) se rejoue toutes les 4 secondes,
    // uniquement quand le bloc est à l'écran et l'onglet affiché (et jamais si les animations sont réduites).
    var LOGO_REPLAY_MS = 4000
    var logoTimer = null
    var logoOnScreen = false

    function playIntroLogo() {
      introLogo.classList.remove("is-visible")
      void introLogo.offsetWidth // force le navigateur à repartir du début
      introLogo.classList.add("is-visible")
    }
    function updateLogoLoop() {
      window.clearInterval(logoTimer)
      logoTimer = null
      if (logoOnScreen && !document.hidden && !reducedMotion) {
        logoTimer = window.setInterval(playIntroLogo, LOGO_REPLAY_MS)
      }
    }

    if ("IntersectionObserver" in window) {
      new IntersectionObserver(
        function (entries) {
          var visible = entries[0].isIntersecting
          if (visible && !logoOnScreen) playIntroLogo()
          logoOnScreen = visible
          updateLogoLoop()
        },
        { threshold: 0.35 },
      ).observe(introLogo)
      document.addEventListener("visibilitychange", updateLogoLoop)
    } else {
      introLogo.classList.add("is-visible")
    }
    // Inclinaison 3D qui suit le pointeur
    introLogo.addEventListener("pointermove", function (e) {
      var r = introLogo.getBoundingClientRect()
      var x = (e.clientX - r.left) / r.width - 0.5
      var y = (e.clientY - r.top) / r.height - 0.5
      introLogo.style.setProperty("--rx", (-y * 10).toFixed(2) + "deg")
      introLogo.style.setProperty("--ry", (x * 12).toFixed(2) + "deg")
    })
    introLogo.addEventListener("pointerleave", function () {
      introLogo.style.setProperty("--rx", "0deg")
      introLogo.style.setProperty("--ry", "0deg")
    })
  }

  /* ---------- Visionneuse d'album ---------- */
  document.querySelectorAll("[data-album]").forEach(function (root) {
    var viewer = root.querySelector("[data-viewer]")
    if (!viewer) return
    var tiles = root.querySelectorAll("[data-open]")
    var photos = Array.prototype.map.call(tiles, function (t) { return t.dataset.src })
    var count = photos.length
    var img = viewer.querySelector("[data-viewer-img]")
    var counter = viewer.querySelector("[data-viewer-count]")
    var line = viewer.querySelector("[data-replay]")
    var thumbs = viewer.querySelectorAll("[data-thumb]")
    var title = root.dataset.title
    var index = 0
    var lastFocus = null
    var overflow = ""

    function show(i) {
      index = (i + count) % count
      img.src = photos[index]
      img.alt = title + " — photo " + (index + 1)
      replay(img)
      replay(line)
      counter.textContent = index + 1 + " / " + count
      thumbs.forEach(function (t, n) { t.classList.toggle("active", n === index) })
    }
    function open(i) {
      lastFocus = document.activeElement
      viewer.hidden = false
      // Bloque le défilement de la page tant que l'album est ouvert
      overflow = document.body.style.overflow
      document.body.style.overflow = "hidden"
      show(i)
      viewer.querySelector("[data-viewer-close]").focus()
    }
    function close() {
      viewer.hidden = true
      document.body.style.overflow = overflow
      if (lastFocus) lastFocus.focus()
    }

    tiles.forEach(function (t) {
      t.addEventListener("click", function () { open(parseInt(t.dataset.open, 10)) })
    })
    thumbs.forEach(function (t) {
      t.addEventListener("click", function () { show(parseInt(t.dataset.thumb, 10)) })
    })
    var prev = viewer.querySelector("[data-viewer-prev]")
    var next = viewer.querySelector("[data-viewer-next]")
    if (prev) prev.addEventListener("click", function () { show(index - 1) })
    if (next) next.addEventListener("click", function () { show(index + 1) })
    viewer.querySelector("[data-viewer-close]").addEventListener("click", close)
    viewer.addEventListener("click", function (e) {
      if (e.target === viewer) close()
    })
    document.addEventListener("keydown", function (e) {
      if (viewer.hidden) return
      if (e.key === "Escape") close()
      if (e.key === "ArrowLeft") show(index - 1)
      if (e.key === "ArrowRight") show(index + 1)
    })
  })

  /* ---------- Documents de candidature : taille vérifiée avant l'envoi ---------- */
  document.querySelectorAll("input[type=file][data-max-size]").forEach(function (input) {
    input.addEventListener("change", function () {
      var max = parseInt(input.dataset.maxSize, 10)
      var file = input.files && input.files[0]
      var tooBig = file && file.size > max
      var fr = document.documentElement.lang === "fr"
      input.setCustomValidity(
        tooBig ? (fr ? "Ce fichier dépasse 5 Mo." : "This file is larger than 5 MB.") : "",
      )
      if (tooBig) input.reportValidity()
    })
  })

  /* ---------- Formulaires : bouton « Envoi... » pendant l'envoi ---------- */
  document.querySelectorAll("[data-contact-form]").forEach(function (form) {
    form.addEventListener("submit", function () {
      var btn = form.querySelector("button[type=submit]")
      if (!btn) return
      btn.disabled = true
      var label = btn.querySelector("[data-submit-label]")
      if (label) label.textContent = btn.dataset.labelSending
    })
  })

  /* ---------- Curseur personnalisé : anneau qui suit la souris + point central ---------- */
  // Uniquement avec une souris (pas sur écran tactile) ; le curseur natif reste visible
  // dans les champs de saisie et revient si la souris quitte la fenêtre.
  if (window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
    var ring = document.createElement("div")
    var dot = document.createElement("div")
    ring.className = "cursor-ring"
    dot.className = "cursor-dot"
    ring.setAttribute("aria-hidden", "true")
    dot.setAttribute("aria-hidden", "true")
    document.body.appendChild(ring)
    document.body.appendChild(dot)
    document.documentElement.classList.add("has-custom-cursor")

    var mouseX = -100, mouseY = -100, ringX = -100, ringY = -100, frame = null
    var hoverTargets = "a, button, [role=button], label, select, summary, .service-card, .album-tile, .project-card"
    var textTargets = "input:not([type=checkbox]):not([type=radio]):not([type=file]), textarea, [contenteditable]"

    function move() {
      // L'anneau rattrape la souris en douceur (immédiat si l'utilisateur limite les animations)
      var ease = reducedMotion ? 1 : 0.18
      ringX += (mouseX - ringX) * ease
      ringY += (mouseY - ringY) * ease
      ring.style.transform = "translate3d(" + ringX + "px," + ringY + "px,0)"
      frame = Math.abs(mouseX - ringX) > 0.1 || Math.abs(mouseY - ringY) > 0.1 ? window.requestAnimationFrame(move) : null
    }

    document.addEventListener("mousemove", function (e) {
      mouseX = e.clientX
      mouseY = e.clientY
      dot.style.transform = "translate3d(" + mouseX + "px," + mouseY + "px,0)"
      document.documentElement.classList.add("cursor-visible")
      var target = e.target instanceof Element ? e.target : null
      document.documentElement.classList.toggle("cursor-hover", !!(target && target.closest(hoverTargets)))
      document.documentElement.classList.toggle("cursor-text", !!(target && target.closest(textTargets)))
      if (!frame) frame = window.requestAnimationFrame(move)
      checkBackground()
    })

    // Fond bleu, sombre ou photo sous la souris : l'anneau passe au blanc pour rester visible.
    // On examine tous les éléments empilés sous la souris (photos et voiles posés à côté du texte compris).
    var bgCheckPending = false
    function colorTone(r, g, b) {
      var luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
      var isBlue = b > 110 && b > r + 40 && b > g + 25
      return luminance < 0.5 || isBlue
    }
    function readColors(text) {
      // Toutes les couleurs rgb()/rgba() d'une valeur CSS calculée
      var out = []
      var re = /rgba?\(([^)]+)\)/g, m
      while ((m = re.exec(text))) {
        var p = m[1].split(/[\s,\/]+/).filter(Boolean).map(parseFloat)
        out.push({ r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 })
      }
      return out
    }
    function surfaceIsDark(x, y) {
      var stack = document.elementsFromPoint(x, y)
      for (var i = 0; i < stack.length; i++) {
        var el = stack[i]
        if (el === ring || el === dot) continue
        if (el.tagName === "IMG" || el.tagName === "VIDEO" || el.tagName === "CANVAS" || el.tagName === "IFRAME") return true
        var style = window.getComputedStyle(el)
        var bgImage = style.backgroundImage || "none"
        if (bgImage.indexOf("url(") !== -1) return true
        if (bgImage.indexOf("gradient") !== -1) {
          // Voile en dégradé : on retient sa teinte moyenne s'il est assez couvrant
          var cols = readColors(bgImage), sa = 0, sr = 0, sg = 0, sb = 0
          cols.forEach(function (c) { sa += c.a; sr += c.r * c.a; sg += c.g * c.a; sb += c.b * c.a })
          if (cols.length && sa / cols.length >= 0.35) return colorTone(sr / sa, sg / sa, sb / sa)
        }
        var bg = readColors(style.backgroundColor)[0]
        if (bg && bg.a >= 0.5) return colorTone(bg.r, bg.g, bg.b)
      }
      return document.documentElement.dataset.theme === "dark"
    }
    function checkBackground() {
      if (bgCheckPending) return
      bgCheckPending = true
      window.requestAnimationFrame(function () {
        bgCheckPending = false
        document.documentElement.classList.toggle("cursor-on-dark", surfaceIsDark(mouseX, mouseY))
      })
    }
    // Les diaporamas changent de photo sans que la souris bouge : on revérifie régulièrement
    window.setInterval(function () {
      if (document.documentElement.classList.contains("cursor-visible")) checkBackground()
    }, 700)
    window.addEventListener("scroll", checkBackground, { passive: true })

    document.addEventListener("mousedown", function () { document.documentElement.classList.add("cursor-down") })
    document.addEventListener("mouseup", function () { document.documentElement.classList.remove("cursor-down") })
    document.documentElement.addEventListener("mouseleave", function () {
      document.documentElement.classList.remove("cursor-visible")
    })
  }

  /* ---------- Ancre dans l'adresse : défilement doux jusqu'à la section ---------- */
  if (window.location.hash) {
    var target = document.getElementById(decodeURIComponent(window.location.hash.slice(1)))
    if (target) {
      window.requestAnimationFrame(function () {
        target.scrollIntoView({ behavior: reducedMotion ? "auto" : "smooth", block: "start" })
      })
    }
  }
})()
