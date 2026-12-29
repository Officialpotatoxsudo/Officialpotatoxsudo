(() => {
  if (window.__krimanSpaceLoaded) return;
  window.__krimanSpaceLoaded = true;

  const PREFS_KEY = "kriman-space-prefs-v3";
  const BOOT_KEY = "kriman-space-booted-v3";
  const DEFAULT_PREFS = {
    enabled: true,
    density: 170,
    blur: 18,
    scale: 0.7,
    zeroG: true,
    gravity: true,
    voidBlend: true,
  };
  const reducedMotion = window.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches ?? false;

  const readPrefs = () => {
    try {
      const raw = localStorage.getItem(PREFS_KEY);
      if (raw) return { ...DEFAULT_PREFS, ...JSON.parse(raw) };
    } catch {}
    return { ...DEFAULT_PREFS };
  };
  let prefs = readPrefs();

  const isLocal = () => location.hostname === "127.0.0.1" || location.hostname === "localhost";
  const isTargetPage = () => isLocal() || /^\/Officialpotatoxsudo(\/|$)/i.test(location.pathname);

  const CSS = `
    html.kriman-space {
      background: #000000 !important;
      color-scheme: dark !important;
      --k-blur: 18px;
      --fgColor-accent: #ffffff;
      --color-accent-fg: #f0f0f0;
      --borderColor-accent-emphasis: rgba(255, 255, 255, 0.42);
      --bgColor-default: transparent;
      --bgColor-muted: rgba(255, 255, 255, 0.03);
      --contribution-default-bgColor-0: rgba(255, 255, 255, 0.04);
      --contribution-default-bgColor-1: #3a3a3a;
      --contribution-default-bgColor-2: #767676;
      --contribution-default-bgColor-3: #bebebe;
      --contribution-default-bgColor-4: #ffffff;
    }

    html.kriman-space body,
    html.kriman-space [data-turbo-body],
    html.kriman-space .application-main,
    html.kriman-space main,
    html.kriman-space .page-profile div[data-turbo-frame="user-profile-frame"],
    html.kriman-space .footer,
    html.kriman-space footer {
      background: transparent !important;
      border-color: transparent !important;
    }

    /* No z-index stacking isolation here so mix-blend-mode: screen blends SVGs straight against the live WebGL black hole! */
    html.kriman-space .application-main,
    html.kriman-space main,
    html.kriman-space .footer {
      position: relative;
    }

    /* Fullscreen real-time WebGL GLSL Black Hole + Galaxies + Nebula */
    #kriman-space-gl {
      position: fixed;
      inset: 0;
      width: 100vw;
      height: 100vh;
      pointer-events: none;
      z-index: -2;
      display: block;
    }

    /* Subtle dark atmospheric depth vignette so foreground UI always stays crisp */
    #kriman-space-vignette {
      position: fixed;
      inset: 0;
      pointer-events: none;
      z-index: -1;
      background:
        radial-gradient(ellipse 72% 76% at 50% 48%, rgba(0, 0, 0, 0.14) 0%, rgba(0, 0, 0, 0.42) 68%, rgba(0, 0, 0, 0.78) 100%);
    }

    /* Fullscreen multi-depth starfield + gravity-well particle trails + scroll warp streaks */
    #kriman-space-particles {
      position: fixed;
      inset: 0;
      width: 100vw;
      height: 100vh;
      pointer-events: none;
      z-index: 2147482999;
      display: block;
    }

    /* Startup horizon-aperture curtain (runs once per session or on Replay) */
    #kriman-space-boot {
      position: fixed;
      inset: 0;
      background: #000000;
      z-index: 2147483640;
      display: flex;
      align-items: center;
      justify-content: center;
      pointer-events: none;
      opacity: 0;
      transition: opacity 0.75s cubic-bezier(0.22, 1, 0.36, 1);
    }
    #kriman-space-boot.is-active { opacity: 1; }
    #kriman-space-boot .k-horizon-line {
      width: 0%;
      height: 1px;
      background: linear-gradient(90deg, transparent, #ffffff 30%, #ffffff 70%, transparent);
      box-shadow: 0 0 22px rgba(255, 255, 255, 0.78);
      opacity: 0;
      transition: width 0.58s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.45s ease;
    }
    #kriman-space-boot.is-line .k-horizon-line { width: 88%; opacity: 1; }
    #kriman-space-boot.is-fade .k-horizon-line { width: 100%; opacity: 0; }

    /* Minimal floating glass top bar */
    html.kriman-space .js-header-wrapper,
    html.kriman-space .AppHeader {
      position: relative;
      z-index: 32;
      background: rgba(0, 0, 0, 0.34) !important;
      -webkit-backdrop-filter: blur(var(--k-blur)) saturate(0%) !important;
      backdrop-filter: blur(var(--k-blur)) saturate(0%) !important;
      border-bottom: 1px solid rgba(255, 255, 255, 0.08) !important;
    }

    /* =========================================================================
       ZERO-GRAVITY FLOATING SPACE LAYOUT
       Weightless floating identity capsule + suspended glass nav + cosmos cards
       ========================================================================= */
    html.kriman-space .page-profile .container-xl {
      max-width: 1000px !important;
      padding: 20px 22px 72px !important;
    }
    @media (min-width: 768px) {
      html.kriman-space .page-profile .container-xl > .Layout {
        display: flex !important;
        flex-direction: column !important;
        gap: 24px !important;
      }
      html.kriman-space .page-profile .Layout-sidebar {
        position: static !important;
        width: 100% !important;
        max-width: 100% !important;
        margin: 0 !important;
      }
      html.kriman-space .page-profile .h-card {
        display: flex !important;
        flex-direction: row !important;
        align-items: center !important;
        justify-content: space-between !important;
        flex-wrap: wrap !important;
        gap: 18px 28px !important;
        padding: 22px 26px !important;
      }
      html.kriman-space .page-profile .h-card .clearfix:has(.vcard-names) {
        display: flex !important;
        align-items: center !important;
        gap: 18px !important;
        margin: 0 !important;
      }
      html.kriman-space .page-profile .h-card .clearfix:has(.vcard-names) > .position-relative {
        width: 76px !important;
        margin: 0 !important;
        flex-shrink: 0 !important;
      }
      html.kriman-space .page-profile .h-card .clearfix:has(.vcard-names) .avatar-user {
        width: 76px !important;
        height: 76px !important;
      }
    }
    html.kriman-space .page-profile .Layout-main {
      width: 100% !important;
      max-width: 100% !important;
      margin: 0 !important;
    }

    /* Floating glass pill navigation */
    html.kriman-space .page-profile .UnderlineNav:not(.user-profile-nav),
    html.kriman-space .k-float-nav {
      width: fit-content !important;
      margin: 18px auto 6px !important;
      padding: 5px 7px !important;
      background: rgba(6, 6, 6, 0.42) !important;
      -webkit-backdrop-filter: blur(var(--k-blur)) saturate(0%) !important;
      backdrop-filter: blur(var(--k-blur)) saturate(0%) !important;
      border: 1px solid rgba(255, 255, 255, 0.11) !important;
      border-top-color: rgba(255, 255, 255, 0.24) !important;
      border-radius: 999px !important;
      box-shadow: 0 22px 60px rgba(0, 0, 0, 0.72), inset 0 1px 0 rgba(255, 255, 255, 0.10) !important;
    }
    html.kriman-space .page-profile .UnderlineNav-body {
      padding: 0 !important;
      gap: 4px;
    }
    html.kriman-space .page-profile .UnderlineNav-item {
      border-radius: 999px !important;
      border-bottom: none !important;
      padding: 6px 14px !important;
      font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, monospace !important;
      font-size: 11px !important;
      letter-spacing: 0.14em !important;
      text-transform: uppercase !important;
      color: rgba(255, 255, 255, 0.56) !important;
    }
    html.kriman-space .page-profile .UnderlineNav-item::after { display: none !important; }
    html.kriman-space .page-profile .UnderlineNav-item.selected {
      background: rgba(255, 255, 255, 0.10) !important;
      color: #ffffff !important;
      box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.26) !important;
    }

    /* Weightless translucent smoked-glass surface + cursor-tracking specular rim glow */
    html.kriman-space .page-profile .h-card,
    html.kriman-space .profile-readme,
    html.kriman-space .page-profile .Box:has(article.markdown-body),
    html.kriman-space .page-profile .border:has(article.markdown-body):not(:has(.Box)),
    html.kriman-space .pinned-item-list-item,
    html.kriman-space #user-repositories-list li,
    html.kriman-space #user-starred-repos .col-12.width-full.border-bottom,
    html.kriman-space .js-yearly-contributions .border,
    html.kriman-space .BorderGrid-cell,
    html.kriman-space #repo-content-pjax-container .Box:has(article.markdown-body),
    html.kriman-space #repo-content-pjax-container div:has(> table[aria-labelledby="folders-and-files"]),
    html.kriman-space .k-glass {
      position: relative !important;
      background:
        radial-gradient(
          420px circle at var(--k-mx, 50%) var(--k-my, 0%),
          rgba(255, 255, 255, var(--k-glow, 0.04)),
          transparent 55%
        ),
        linear-gradient(165deg, rgba(16, 16, 16, 0.38) 0%, rgba(4, 4, 4, 0.48) 100%) !important;
      -webkit-backdrop-filter: blur(var(--k-blur)) saturate(0%) !important;
      backdrop-filter: blur(var(--k-blur)) saturate(0%) !important;
      border: 1px solid rgba(255, 255, 255, 0.10) !important;
      border-top-color: rgba(255, 255, 255, 0.22) !important;
      border-radius: 16px !important;
      box-shadow:
        inset 0 1px 0 rgba(255, 255, 255, 0.10),
        0 30px 90px rgba(0, 0, 0, 0.78) !important;
      transition: border-color 0.25s ease, box-shadow 0.25s ease !important;
    }

    html.kriman-space .pinned-item-list-item:hover,
    html.kriman-space .k-glass:hover {
      border-color: rgba(255, 255, 255, 0.28) !important;
      box-shadow:
        inset 0 1px 0 rgba(255, 255, 255, 0.18),
        0 36px 100px rgba(0, 0, 0, 0.86),
        0 0 40px rgba(255, 255, 255, 0.05) !important;
    }

    /* Void Blend mode: melt pure #000000 backgrounds of SVG plates directly into open cosmos! */
    html.kriman-space.kriman-void .profile-readme,
    html.kriman-space.kriman-void .page-profile .Box:has(article.markdown-body),
    html.kriman-space.kriman-void .page-profile .border:has(article.markdown-body):not(:has(.Box)),
    html.kriman-space.kriman-void .k-monolith,
    html.kriman-space.kriman-void .shell {
      background: transparent !important;
      border-color: transparent !important;
      box-shadow: none !important;
      -webkit-backdrop-filter: none !important;
      backdrop-filter: none !important;
      z-index: auto !important;
      isolation: auto !important;
    }
    html.kriman-space.kriman-void .profile-readme img,
    html.kriman-space.kriman-void .markdown-body img,
    html.kriman-space.kriman-void .k-monolith img {
      mix-blend-mode: screen !important;
      background: transparent !important;
      border-radius: 0 !important;
      opacity: 0.96;
    }
    /* Keep space.svg cleanly opaque so the live WebGL black hole never double-exposes */
    html.kriman-space.kriman-void img[src*="space.svg"] {
      mix-blend-mode: normal !important;
      background: rgba(0, 0, 0, 0.72) !important;
      border-radius: 16px !important;
      border: 1px solid rgba(255, 255, 255, 0.10) !important;
      box-shadow: 0 36px 100px rgba(0, 0, 0, 0.90) !important;
      margin-bottom: 18px !important;
    }

    /* Subtle breathing monochrome photon halo around GitHub avatar */
    html.kriman-space .page-profile .h-card .avatar-user,
    html.kriman-space .k-avatar {
      border-radius: 999px !important;
      filter: grayscale(100%) contrast(1.08);
      box-shadow:
        0 0 0 2px #000000,
        0 0 0 3px rgba(255, 255, 255, 0.80),
        0 0 28px rgba(255, 255, 255, 0.18) !important;
      animation: kriman-halo 7.5s ease-in-out infinite;
    }
    @keyframes kriman-halo {
      0%, 100% { box-shadow: 0 0 0 2px #000000, 0 0 0 3px rgba(255, 255, 255, 0.72), 0 0 22px rgba(255, 255, 255, 0.14); }
      50% { box-shadow: 0 0 0 2px #000000, 0 0 0 3px rgba(255, 255, 255, 0.96), 0 0 38px rgba(255, 255, 255, 0.28); }
    }

    /* Floating typography polish */
    html.kriman-space .page-profile .vcard-fullname {
      font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Helvetica Neue", sans-serif !important;
      font-size: 22px !important;
      font-weight: 300 !important;
      letter-spacing: 0.18em !important;
      text-transform: uppercase !important;
      color: #ffffff !important;
    }
    html.kriman-space .page-profile .vcard-username {
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace !important;
      font-size: 11.5px !important;
      letter-spacing: 0.12em !important;
      color: rgba(255, 255, 255, 0.48) !important;
    }

    /* Workspace ordering: README floating monolith FIRST -> Pinned -> Contributions */
    html.kriman-space #user-profile-frame > .position-relative {
      display: flex !important;
      flex-direction: column !important;
      gap: 28px !important;
    }
    html.kriman-space #user-profile-frame .profile-readme,
    html.kriman-space #user-profile-frame .Box:has(article.markdown-body),
    html.kriman-space #user-profile-frame .border:has(article.markdown-body):not(:has(.Box)) {
      order: 1 !important;
      margin: 0 !important;
    }
    html.kriman-space #user-profile-frame > .position-relative > :has(.js-pinned-items-reorder-container) {
      order: 2 !important;
      margin: 0 !important;
    }
    html.kriman-space #user-profile-frame .js-yearly-contributions {
      order: 3 !important;
      margin: 0 !important;
    }

    /* Smooth GPU-composited Zero-G Float + 3D spatial scroll + magnetic cursor tilt */
    html.kriman-space [data-k-float] {
      transform: perspective(1080px)
        translate3d(var(--k-x, 0px), var(--k-y, 0px), var(--k-z, 0px))
        rotateX(var(--k-rx, 0deg))
        rotateY(var(--k-ry, 0deg))
        rotateZ(var(--k-rz, 0deg))
        scale(var(--k-s, 1)) !important;
      transform-origin: center center !important;
      will-change: transform;
    }

    /* Boot staggered entrance */
    html.kriman-space.kriman-booting [data-k-float] {
      opacity: 0 !important;
      transition: opacity 0.85s cubic-bezier(0.22, 1, 0.36, 1) !important;
    }
    html.kriman-space [data-k-float] {
      transition: opacity 0.85s cubic-bezier(0.22, 1, 0.36, 1);
    }

    /* Monochrome polish for GitHub markdown & links */
    html.kriman-space a:not(.btn):not(.UnderlineNav-item) {
      color: rgba(255, 255, 255, 0.86) !important;
    }
    html.kriman-space a:not(.btn):not(.UnderlineNav-item):hover {
      color: #ffffff !important;
    }
  `;

  const style = document.createElement("style");
  style.textContent = CSS;
  document.head.appendChild(style);

  const glCanvas = document.createElement("canvas");
  glCanvas.id = "kriman-space-gl";

  const vignetteEl = document.createElement("div");
  vignetteEl.id = "kriman-space-vignette";

  const pCanvas = document.createElement("canvas");
  pCanvas.id = "kriman-space-particles";
  const pCtx = pCanvas.getContext("2d");

  const bootEl = document.createElement("div");
  bootEl.id = "kriman-space-boot";
  bootEl.innerHTML = '<div class="k-horizon-line"></div>';

  document.body.prepend(glCanvas, vignetteEl);
  document.body.append(pCanvas, bootEl);

  const FLOAT_SELECTOR = [
    ".page-profile .UnderlineNav:not(.user-profile-nav)",
    ".page-profile .h-card",
    ".profile-readme img",
    ".page-profile .markdown-body img",
    ".pinned-item-list-item",
    ".js-yearly-contributions .border",
    ".k-float-nav",
    ".k-glass",
    ".k-monolith img",
  ].join(",");

  let renderer = null;
  let rafId = 0;
  let startMs = performance.now();
  let bootStartMs = performance.now();
  let bootProgress = 1.0;
  let bootActive = false;
  let bootTimers = [];

  const mouse = { x: 0, y: 0, tx: 0, ty: 0, px: -999, py: -999, active: false };
  let scrollNorm = 0;
  let lastScrollY = window.scrollY;
  let scrollVel = 0;

  let W = 0;
  let H = 0;
  const particles = [];
  const floatStates = new WeakMap();
  let floatEls = [];

  function scanFloatTargets() {
    floatEls = Array.from(document.querySelectorAll(FLOAT_SELECTOR));
    floatEls.forEach((el, idx) => {
      if (!el.hasAttribute("data-k-float")) {
        el.setAttribute("data-k-float", "1");
      }
      if (!floatStates.has(el)) {
        floatStates.set(el, {
          phase: idx * 1.17 + Math.random() * 0.6,
          speed: 0.42 + (idx % 5) * 0.08,
          ampY: el.matches("img") ? 2.6 : 4.2,
          ampZ: el.matches("img") ? 0.22 : 0.45,
          y: 0, z: 0, rx: 0, ry: 0, rz: 0, s: 1,
        });
      }
    });
  }

  function makeParticle(randomY = false) {
    const z = 0.2 + Math.random() * 0.8;
    return {
      x: Math.random() * (W || window.innerWidth),
      y: randomY ? Math.random() * (H || window.innerHeight) : -10,
      vx: (Math.random() - 0.5) * 0.16 * z,
      vy: (0.04 + Math.random() * 0.18) * z,
      z,
      r: 0.55 + z * 1.45,
      op: 0.12 + z * 0.48,
      tw: Math.random() * Math.PI * 2,
    };
  }

  function initParticles() {
    particles.length = 0;
    for (let i = 0; i < 280; i++) particles.push(makeParticle(true));
  }

  function resize() {
    W = window.innerWidth;
    H = window.innerHeight;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    pCanvas.width = Math.max(1, Math.floor(W * dpr));
    pCanvas.height = Math.max(1, Math.floor(H * dpr));
    pCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  function clearBootTimers() {
    bootTimers.forEach((id) => clearTimeout(id));
    bootTimers = [];
  }

  function triggerBootSequence(force = false) {
    clearBootTimers();
    if (reducedMotion || !isTargetPage() || !prefs.enabled) {
      bootProgress = 1.0;
      document.documentElement.classList.remove("kriman-booting");
      bootEl.className = "";
      return;
    }
    try {
      if (!force && sessionStorage.getItem(BOOT_KEY) === "1") {
        bootProgress = 1.0;
        return;
      }
      sessionStorage.setItem(BOOT_KEY, "1");
    } catch {}

    bootProgress = 0.0;
    bootStartMs = performance.now();
    bootActive = true;
    document.documentElement.classList.add("kriman-booting");
    bootEl.className = "is-active";

    bootTimers.push(setTimeout(() => bootEl.classList.add("is-line"), 55));
    bootTimers.push(setTimeout(() => {
      bootEl.classList.add("is-fade");
      bootEl.classList.remove("is-active");
      document.documentElement.classList.remove("kriman-booting");
    }, 680));
    bootTimers.push(setTimeout(() => {
      bootEl.className = "";
    }, 1520));
  }

  function stepZeroG(elapsed, dy) {
    scrollVel = scrollVel * 0.85 + Math.max(-70, Math.min(70, dy)) * 0.15;
    if (!floatEls.length) return;
    const vh = Math.max(1, window.innerHeight);

    for (let i = 0; i < floatEls.length; i++) {
      const el = floatEls[i];
      if (!el.isConnected) continue;
      const st = floatStates.get(el);
      if (!st) continue;

      if (!prefs.zeroG || reducedMotion) {
        el.style.removeProperty("--k-y");
        el.style.removeProperty("--k-z");
        el.style.removeProperty("--k-rx");
        el.style.removeProperty("--k-ry");
        el.style.removeProperty("--k-rz");
        el.style.removeProperty("--k-s");
        continue;
      }

      const rect = el.getBoundingClientRect();
      if (rect.bottom < -180 || rect.top > vh + 180) continue;

      // Gentle independent Zero-G orbital buoyancy
      const bobY = Math.sin(elapsed * st.speed + st.phase) * st.ampY;
      const bobRz = Math.cos(elapsed * st.speed * 0.62 + st.phase) * st.ampZ * 0.55;
      const offset = (rect.top + rect.height * 0.5 - vh * 0.5) / vh;

      let tY = bobY - offset * 14;
      let tZ = -Math.abs(offset) * 18;
      let tRx = Math.max(-4.5, Math.min(4.5, -offset * 3.4 + scrollVel * 0.08));
      let tRy = mouse.x * 1.1;
      let tS = 1 - Math.abs(offset) * 0.012;
      let glow = 0.04;

      // Magnetic hover tilt + specular cursor rim highlight
      if (mouse.active && mouse.px >= rect.left && mouse.px <= rect.right && mouse.py >= rect.top && mouse.py <= rect.bottom) {
        const lx = (mouse.px - rect.left) / Math.max(1, rect.width);
        const ly = (mouse.py - rect.top) / Math.max(1, rect.height);
        tRx += (0.5 - ly) * 4.0;
        tRy = (lx - 0.5) * 4.4;
        tZ += 12;
        tS = 1.008;
        glow = 0.11;
        el.style.setProperty("--k-mx", `${(lx * 100).toFixed(1)}%`);
        el.style.setProperty("--k-my", `${(ly * 100).toFixed(1)}%`);
      }
      el.style.setProperty("--k-glow", glow.toFixed(3));

      st.y += (tY - st.y) * 0.09;
      st.z += (tZ - st.z) * 0.09;
      st.rx += (tRx - st.rx) * 0.10;
      st.ry += (tRy - st.ry) * 0.10;
      st.rz += (bobRz - st.rz) * 0.08;
      st.s += (tS - st.s) * 0.10;

      el.style.setProperty("--k-y", `${st.y.toFixed(2)}px`);
      el.style.setProperty("--k-z", `${st.z.toFixed(1)}px`);
      el.style.setProperty("--k-rx", `${st.rx.toFixed(2)}deg`);
      el.style.setProperty("--k-ry", `${st.ry.toFixed(2)}deg`);
      el.style.setProperty("--k-rz", `${st.rz.toFixed(2)}deg`);
      el.style.setProperty("--k-s", st.s.toFixed(3));
    }
  }

  function renderFrame(now) {
    if (!prefs.enabled || !isTargetPage()) return;
    const elapsed = (now - startMs) * 0.001;
    if (bootActive) {
      bootProgress = Math.min(1.0, (now - bootStartMs) / 1950);
      if (bootProgress >= 1.0) bootActive = false;
    }

    mouse.x += (mouse.tx - mouse.x) * 0.04;
    mouse.y += (mouse.ty - mouse.y) * 0.04;
    const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
    const targetScroll = window.scrollY / maxScroll;
    scrollNorm += (targetScroll - scrollNorm) * 0.075;
    const dy = window.scrollY - lastScrollY;
    lastScrollY = window.scrollY;

    // 1. Live WebGL monochrome black hole + galaxies + nebula pass
    if (renderer) {
      const s = Math.max(0.45, Math.min(1.0, Number(prefs.scale) || 0.7));
      renderer.render({
        width: Math.max(160, Math.floor(W * s)),
        height: Math.max(120, Math.floor(H * s)),
        time: reducedMotion ? 8.0 : elapsed,
        mouse,
        scroll: scrollNorm,
        boot: bootProgress,
      });
    }

    // 2. Multi-layer parallax star dust + cursor gravity well + scroll warp streaks
    pCtx.clearRect(0, 0, W, H);
    const activeCount = reducedMotion ? 0 : Math.min(particles.length, prefs.density);
    const warpFactor = Math.min(28, Math.abs(scrollVel) * 0.65);

    for (let i = 0; i < activeCount; i++) {
      const p = particles[i];
      p.tw += 0.016;
      if (prefs.gravity && mouse.active) {
        const dx = mouse.px - p.x;
        const dyM = mouse.py - p.y;
        const d2 = dx * dx + dyM * dyM + 260;
        if (d2 < 64000) {
          const dist = Math.sqrt(d2);
          const pull = (1 - dist / 253) * 0.075 * p.z;
          // Orbital slingshot around cursor gravity well
          p.vx += ((dx / dist) * pull * 0.42) - ((dyM / dist) * pull * 0.82);
          p.vy += ((dyM / dist) * pull * 0.42) + ((dx / dist) * pull * 0.82);
        }
      }
      p.vx *= 0.962;
      p.vy = p.vy * 0.962 + (0.042 * p.z) * 0.036;
      const px0 = p.x;
      const py0 = p.y;
      p.x += p.vx - mouse.x * 0.12 * p.z;
      p.y += p.vy - (dy * p.z * 0.42);

      if (p.x < -14) p.x += W + 28;
      if (p.x > W + 14) p.x -= W + 28;
      if (p.y < -14) p.y += H + 28;
      if (p.y > H + 14) p.y -= H + 28;

      const alpha = p.op * (0.62 + 0.38 * Math.sin(p.tw));
      const dxMove = p.x - px0;
      const dyMove = p.y - py0;
      const spd = Math.hypot(dxMove, dyMove);

      // Draw crisp streak during gravity slingshot OR fast scroll warp
      if (spd > 1.6 || warpFactor > 2.2) {
        const trailX = px0 - dxMove * 0.5;
        const trailY = py0 - (warpFactor > 2.2 ? Math.sign(scrollVel || 1) * warpFactor * p.z : dyMove * 0.5);
        pCtx.strokeStyle = `rgba(255,255,255,${(alpha * 0.52).toFixed(3)})`;
        pCtx.lineWidth = Math.max(0.55, p.r * 0.58);
        pCtx.beginPath();
        pCtx.moveTo(trailX, trailY);
        pCtx.lineTo(p.x, p.y);
        pCtx.stroke();
      }
      pCtx.fillStyle = `rgba(255,255,255,${alpha.toFixed(3)})`;
      pCtx.beginPath();
      pCtx.arc(p.x, p.y, p.r * 0.64, 0, Math.PI * 2);
      pCtx.fill();
    }

    stepZeroG(elapsed, dy);
    if (!reducedMotion) {
      rafId = requestAnimationFrame(renderFrame);
    }
  }

  function syncState(firstRun = false) {
    const on = isTargetPage() && prefs.enabled;
    const root = document.documentElement;
    root.classList.toggle("kriman-local", isLocal());
    root.classList.toggle("kriman-space", on);
    root.classList.toggle("kriman-void", on && prefs.voidBlend);
    root.style.setProperty("--k-blur", `${Number(prefs.blur) || 18}px`);

    glCanvas.style.display = on ? "block" : "none";
    vignetteEl.style.display = on ? "block" : "none";
    pCanvas.style.display = on ? "block" : "none";

    cancelAnimationFrame(rafId);
    if (on) {
      resize();
      scanFloatTargets();
      if (!particles.length) initParticles();
      if (!renderer && window.KrimanBlackHole) {
        renderer = window.KrimanBlackHole.mount(glCanvas);
      }
      if (firstRun) triggerBootSequence(false);
      lastScrollY = window.scrollY;
      rafId = requestAnimationFrame(renderFrame);
    } else {
      floatEls.forEach((el) => {
        el.style.removeProperty("--k-y");
        el.style.removeProperty("--k-z");
        el.style.removeProperty("--k-rx");
        el.style.removeProperty("--k-ry");
        el.style.removeProperty("--k-rz");
        el.style.removeProperty("--k-s");
      });
    }
  }

  if (typeof chrome !== "undefined" && chrome.storage?.local) {
    chrome.storage.local.get("spacePrefs", ({ spacePrefs: stored }) => {
      if (stored) {
        prefs = { ...DEFAULT_PREFS, ...stored };
        syncState(false);
      } else {
        chrome.storage.local.set({ spacePrefs: prefs });
      }
    });
    chrome.storage.onChanged.addListener((changes, area) => {
      if (area !== "local" || !changes.spacePrefs?.newValue) return;
      prefs = { ...DEFAULT_PREFS, ...changes.spacePrefs.newValue };
      syncState(false);
    });
    chrome.runtime?.onMessage?.addListener((msg) => {
      if (msg?.type === "kriman-space-replay") triggerBootSequence(true);
    });
  }

  window.addEventListener("mousemove", (e) => {
    mouse.px = e.clientX;
    mouse.py = e.clientY;
    mouse.tx = (e.clientX / Math.max(1, window.innerWidth) - 0.5) * 2.0;
    mouse.ty = (e.clientY / Math.max(1, window.innerHeight) - 0.5) * 2.0;
    mouse.active = true;
  }, { passive: true });
  window.addEventListener("mouseleave", () => {
    mouse.active = false;
    mouse.tx = 0;
    mouse.ty = 0;
  });
  window.addEventListener("resize", resize);
  document.addEventListener("turbo:load", () => {
    scanFloatTargets();
    syncState(false);
  });
  syncState(true);
})();
