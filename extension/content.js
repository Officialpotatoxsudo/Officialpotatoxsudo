(() => {
  if (window.__krimanXmasLoaded) return;
  window.__krimanXmasLoaded = true;

  const PREFS_KEY = "kriman-xmas-prefs";
  const DEFAULT_PREFS = { enabled: true, density: 190, blur: 20, physics: true };
  const readLegacyPrefs = () => {
    try {
      const raw = localStorage.getItem(PREFS_KEY);
      if (raw) return { ...DEFAULT_PREFS, ...JSON.parse(raw) };
    } catch {}
    return { ...DEFAULT_PREFS, enabled: localStorage.getItem("kriman-xmas-enabled") !== "0" };
  };
  let prefs = readLegacyPrefs();

  const isLocal = () => location.hostname === "127.0.0.1";
  const isTargetPage = () => isLocal() || /^\/Officialpotatoxsudo(\/|$)/i.test(location.pathname);

  const assetUrl = (file) =>
    typeof chrome !== "undefined" && chrome.runtime?.getURL ? chrome.runtime.getURL(`assets/${file}`) : `assets/${file}`;

  const CSS = `
    html.kriman-xmas {
      background: #030509 !important;
      --fgColor-accent: #7ec8dc;
      --color-accent-fg: #7ec8dc;
      --borderColor-accent-emphasis: rgba(230, 184, 77, 0.55);
      --contribution-default-bgColor-0: rgba(255, 255, 255, 0.05);
      --contribution-default-bgColor-1: #14394a;
      --contribution-default-bgColor-2: #1d667c;
      --contribution-default-bgColor-3: #3ea8bf;
      --contribution-default-bgColor-4: #e6b84d;
    }
    html.kriman-xmas body,
    html.kriman-xmas [data-turbo-body],
    html.kriman-xmas .application-main,
    html.kriman-xmas main,
    html.kriman-xmas .page-profile div[data-turbo-frame="user-profile-frame"] {
      background: transparent !important;
      border-bottom-color: transparent !important;
    }
    html.kriman-xmas .application-main,
    html.kriman-xmas main,
    html.kriman-xmas .footer {
      position: relative;
      z-index: 1;
    }
    html.kriman-xmas .js-header-wrapper,
    html.kriman-xmas .AppHeader {
      position: relative;
      z-index: 32;
      background: rgba(7, 11, 18, 0.62) !important;
      -webkit-backdrop-filter: blur(22px) saturate(170%);
      backdrop-filter: blur(22px) saturate(170%);
      border-bottom: 1px solid rgba(255, 255, 255, 0.12) !important;
    }

    #kriman-xmas-bg {
      position: fixed;
      inset: 0;
      width: 100vw;
      height: 100vh;
      object-fit: cover;
      pointer-events: none;
      z-index: -2;
    }
    .kriman-pblur {
      position: fixed;
      inset: 0;
      width: 100vw;
      height: 100vh;
      pointer-events: none;
      z-index: -1;
    }
    #kriman-xmas-pblur-soft {
      -webkit-backdrop-filter: blur(6px) brightness(0.9);
      backdrop-filter: blur(6px) brightness(0.9);
      -webkit-mask-image: linear-gradient(180deg, transparent 0%, rgba(0, 0, 0, 0.55) 28%, rgba(0, 0, 0, 0.92) 72%, #000 100%);
      mask-image: linear-gradient(180deg, transparent 0%, rgba(0, 0, 0, 0.55) 28%, rgba(0, 0, 0, 0.92) 72%, #000 100%);
    }
    #kriman-xmas-pblur-deep {
      -webkit-backdrop-filter: blur(20px) saturate(140%) brightness(0.68);
      backdrop-filter: blur(20px) saturate(140%) brightness(0.68);
      -webkit-mask-image: radial-gradient(ellipse 68% 78% at 50% 54%, #000 22%, rgba(0, 0, 0, 0.56) 58%, transparent 94%);
      mask-image: radial-gradient(ellipse 68% 78% at 50% 54%, #000 22%, rgba(0, 0, 0, 0.56) 58%, transparent 94%);
    }

    /* Compact floating Liquid Glass pill nav */
    html.kriman-xmas .page-profile .UnderlineNav:not(.user-profile-nav) {
      width: fit-content !important;
      margin: 10px auto 4px !important;
      padding: 4px 8px !important;
      background: linear-gradient(160deg, rgba(20, 31, 48, 0.56), rgba(9, 14, 24, 0.68)) !important;
      -webkit-backdrop-filter: blur(22px) saturate(175%);
      backdrop-filter: blur(22px) saturate(175%);
      border: 1px solid rgba(255, 255, 255, 0.14) !important;
      border-top-color: rgba(255, 255, 255, 0.26) !important;
      border-radius: 999px !important;
      box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.2), 0 12px 28px rgba(0, 0, 0, 0.42) !important;
    }
    html.kriman-xmas .page-profile .UnderlineNav-body {
      padding: 0 !important;
      gap: 4px;
    }
    html.kriman-xmas .page-profile .UnderlineNav-item {
      border-radius: 999px !important;
      border-bottom: none !important;
      padding: 6px 12px !important;
      font-size: 13px !important;
    }
    html.kriman-xmas .page-profile .UnderlineNav-item::after {
      display: none !important;
    }
    html.kriman-xmas .page-profile .UnderlineNav-item.selected {
      background: rgba(255, 255, 255, 0.1) !important;
      color: #f4f7fb !important;
      box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.22), inset 0 0 0 1px rgba(230, 184, 77, 0.44) !important;
    }

    /* Compact left-rail profile + right Bento workspace */
    html.kriman-xmas .page-profile .container-xl {
      max-width: 1080px !important;
      padding: 12px 18px 28px !important;
    }
    @media (min-width: 768px) {
      html.kriman-xmas .page-profile .container-xl > .Layout {
        display: grid !important;
        grid-template-columns: 268px minmax(0, 1fr) !important;
        gap: 20px !important;
        align-items: start !important;
      }
      html.kriman-xmas .page-profile .Layout-sidebar {
        width: 268px !important;
        max-width: 268px !important;
        margin: 0 !important;
      }
    }
    @media (min-width: 768px) and (min-height: 780px) {
      html.kriman-xmas .page-profile .Layout-sidebar {
        position: sticky !important;
        top: 18px !important;
      }
    }
    html.kriman-xmas .page-profile .Layout-main {
      width: 100% !important;
      max-width: 100% !important;
      margin: 0 !important;
    }

    /* Shared Liquid Glass card surface */
    html.kriman-xmas .page-profile .h-card,
    html.kriman-xmas .profile-readme,
    html.kriman-xmas .page-profile .Box:has(article.markdown-body),
    html.kriman-xmas .page-profile .border:has(article.markdown-body):not(:has(.Box)),
    html.kriman-xmas .pinned-item-list-item,
    html.kriman-xmas #user-repositories-list li,
    html.kriman-xmas #user-starred-repos .col-12.width-full.border-bottom,
    html.kriman-xmas .js-yearly-contributions .border,
    html.kriman-xmas .BorderGrid-cell,
    html.kriman-xmas #repo-content-pjax-container .Box:has(article.markdown-body),
    html.kriman-xmas #repo-content-pjax-container div:has(> table[aria-labelledby="folders-and-files"]),
    html.kriman-xmas.kriman-local body .markdown-body {
      background: linear-gradient(155deg, rgba(24, 38, 60, 0.42) 0%, rgba(10, 15, 25, 0.56) 52%, rgba(6, 10, 18, 0.62) 100%) !important;
      -webkit-backdrop-filter: blur(28px) saturate(190%) brightness(1.06) contrast(1.04) !important;
      backdrop-filter: blur(28px) saturate(190%) brightness(1.06) contrast(1.04) !important;
      border: 1px solid rgba(255, 255, 255, 0.18) !important;
      border-top-color: rgba(255, 255, 255, 0.42) !important;
      border-left-color: rgba(255, 255, 255, 0.24) !important;
      border-radius: 30px !important;
      overflow: hidden !important;
      box-shadow: inset 0 1.5px 1px rgba(255, 255, 255, 0.28), inset 0 -1px 1px rgba(255, 255, 255, 0.06), 0 24px 56px rgba(0, 0, 0, 0.52) !important;
    }

    /* Compact left profile card */
    html.kriman-xmas .page-profile .h-card {
      margin-top: 0 !important;
      padding: 18px !important;
    }
    html.kriman-xmas .page-profile .h-card .clearfix:has(.vcard-names) {
      display: block !important;
      margin-bottom: 10px !important;
    }
    html.kriman-xmas .page-profile .h-card .clearfix:has(.vcard-names) > .position-relative {
      width: 208px !important;
      margin: 4px auto 12px !important;
    }
    html.kriman-xmas .page-profile .h-card .clearfix:has(.vcard-names) .avatar-user {
      width: 208px !important;
      height: 208px !important;
      border-radius: 999px !important;
      box-shadow: 0 0 0 2.5px #070a10, 0 0 0 4px #e6b84d, 0 8px 20px rgba(0, 0, 0, 0.6) !important;
    }
    html.kriman-xmas .page-profile .h-card .user-profile-mini-avatar .avatar-user {
      border-radius: 999px !important;
    }
    html.kriman-xmas .page-profile .h-card .vcard-names-container {
      float: none !important;
      width: auto !important;
      padding: 0 !important;
    }
    html.kriman-xmas .page-profile .vcard-fullname {
      font-size: 21px !important;
      line-height: 1.2 !important;
      color: #f4f7fb !important;
    }
    html.kriman-xmas .page-profile .vcard-username {
      font-size: 13.5px !important;
      color: #8c9eb5 !important;
    }
    html.kriman-xmas .page-profile .h-card .border-top {
      border-top-color: #182130 !important;
      padding-top: 12px !important;
      margin-top: 12px !important;
    }

    /* Reorder right workspace: Pinned repos first -> README -> Contributions */
    html.kriman-xmas #user-profile-frame > .position-relative {
      display: flex !important;
      flex-direction: column !important;
      gap: 16px !important;
    }
    html.kriman-xmas #user-profile-frame > .position-relative > :has(.js-pinned-items-reorder-container) {
      order: 1 !important;
      margin: 0 !important;
    }
    html.kriman-xmas #user-profile-frame .profile-readme,
    html.kriman-xmas #user-profile-frame .Box:has(article.markdown-body),
    html.kriman-xmas #user-profile-frame .border:has(article.markdown-body):not(:has(.Box)) {
      order: 2 !important;
      margin: 0 !important;
      padding: 0 !important;
    }
    html.kriman-xmas #user-profile-frame .profile-readme > .Box-body,
    html.kriman-xmas #user-profile-frame .Box:has(article.markdown-body) > .Box-body,
    html.kriman-xmas .page-profile .Box:has(article.markdown-body) .markdown-body,
    html.kriman-xmas .page-profile .border:has(article.markdown-body) .markdown-body {
      background: transparent !important;
      border: none !important;
    }
    html.kriman-xmas #user-profile-frame .profile-readme > .Box-body,
    html.kriman-xmas #user-profile-frame .Box:has(article.markdown-body) > .Box-body {
      padding: 14px 16px !important;
    }
    html.kriman-xmas .page-profile :is(.Box, .profile-readme, .border):has(article.markdown-body) > .Box-body > .d-flex:first-child,
    html.kriman-xmas .page-profile :is(.Box, .profile-readme, .border):has(article.markdown-body) > .d-flex:first-child {
      display: none !important;
    }
    html.kriman-xmas #user-profile-frame .js-yearly-contributions {
      order: 3 !important;
    }
    html.kriman-xmas #user-profile-frame > .position-relative > :not(:has(.js-pinned-items-reorder-container)):not(.profile-readme):not(:has(article.markdown-body)):not(.js-yearly-contributions) {
      order: 4 !important;
    }
    html.kriman-xmas #user-profile-frame .js-pinned-items-reorder-container > ol {
      display: grid !important;
      grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
      gap: 12px !important;
      margin: 0 !important;
    }
    @media (max-width: 640px) {
      html.kriman-xmas #user-profile-frame .js-pinned-items-reorder-container > ol {
        grid-template-columns: 1fr !important;
      }
    }
    html.kriman-xmas #user-profile-frame .js-pinned-items-reorder-container > ol > li {
      width: 100% !important;
      max-width: 100% !important;
      padding: 0 !important;
      margin: 0 !important;
    }
    html.kriman-xmas .pinned-item-list-item,
    html.kriman-xmas #user-repositories-list li,
    html.kriman-xmas #user-starred-repos .col-12.width-full.border-bottom {
      border-radius: 24px !important;
      padding: 15px 18px !important;
      transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.2s ease !important;
    }
    html.kriman-xmas .pinned-item-list-item {
      height: 100% !important;
    }
    html.kriman-xmas #user-repositories-list > ul {
      display: flex !important;
      flex-direction: column !important;
      gap: 12px !important;
    }
    html.kriman-xmas #user-starred-repos .col-12.width-full.border-bottom {
      margin-bottom: 12px !important;
    }
    html.kriman-xmas .pinned-item-list-item:hover,
    html.kriman-xmas #user-repositories-list li:hover,
    html.kriman-xmas #user-starred-repos .col-12.width-full.border-bottom:hover {
      transform: translateY(-2px);
      border-color: rgba(230, 184, 77, 0.52) !important;
      border-top-color: rgba(255, 255, 255, 0.38) !important;
    }
    html.kriman-xmas #repo-content-pjax-container .Box:has(article.markdown-body) .markdown-body,
    html.kriman-xmas #repo-content-pjax-container .Box:has(article.markdown-body) > .Box-body {
      background: transparent !important;
      border: none !important;
    }
    html.kriman-xmas #repo-content-pjax-container table[aria-labelledby="folders-and-files"] {
      background: transparent !important;
    }

    /* Glacier teal + amber winter accent harmony */
    html.kriman-xmas .ContributionCalendar-day[data-level="0"],
    html.kriman-xmas #contribution-graph-legend-level-0 {
      background-color: rgba(255, 255, 255, 0.05) !important;
      border-radius: 3px !important;
    }
    html.kriman-xmas .ContributionCalendar-day[data-level="1"],
    html.kriman-xmas #contribution-graph-legend-level-1 {
      background-color: #14394a !important;
      border-radius: 3px !important;
    }
    html.kriman-xmas .ContributionCalendar-day[data-level="2"],
    html.kriman-xmas #contribution-graph-legend-level-2 {
      background-color: #1d667c !important;
      border-radius: 3px !important;
    }
    html.kriman-xmas .ContributionCalendar-day[data-level="3"],
    html.kriman-xmas #contribution-graph-legend-level-3 {
      background-color: #3ea8bf !important;
      border-radius: 3px !important;
    }
    html.kriman-xmas .ContributionCalendar-day[data-level="4"],
    html.kriman-xmas #contribution-graph-legend-level-4 {
      background-color: #e6b84d !important;
      border-radius: 3px !important;
    }
    html.kriman-xmas .js-highlight-blob {
      fill: rgba(62, 168, 191, 0.25) !important;
      stroke: #3ea8bf !important;
    }
    html.kriman-xmas .js-highlight-point {
      stroke: #e6b84d !important;
      fill: #0a0f18 !important;
    }
    html.kriman-xmas .Progress-item {
      background-color: #3ea8bf !important;
    }
    html.kriman-xmas .filter-item.selected,
    html.kriman-xmas .subnav-item.selected {
      background: rgba(62, 168, 191, 0.22) !important;
      border: 1px solid rgba(230, 184, 77, 0.48) !important;
      border-radius: 999px !important;
      color: #f4f7fb !important;
    }
    html.kriman-xmas .js-yearly-contributions .border {
      padding: 14px 16px !important;
    }
    html.kriman-xmas .markdown-body img {
      border-radius: 16px !important;
      border: 1px solid rgba(255, 255, 255, 0.09) !important;
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.36) !important;
    }
    html.kriman-xmas .btn,
    html.kriman-xmas .Button,
    html.kriman-xmas .form-control,
    html.kriman-xmas .form-select {
      border-radius: 999px !important;
    }

    /* Compact local preview (127.0.0.1:8765) Bento layout */
    html.kriman-xmas.kriman-local body {
      padding: 18px 16px !important;
    }
    html.kriman-xmas.kriman-local body .markdown-body {
      position: relative;
      z-index: 1;
      max-width: 860px !important;
      margin: 0 auto !important;
      padding: 16px !important;
      display: grid !important;
      grid-template-columns: 1.15fr 1fr;
      gap: 12px;
      align-items: start;
    }
    html.kriman-xmas.kriman-local body .markdown-body p {
      margin: 0 !important;
    }
    html.kriman-xmas.kriman-local body .markdown-body p:nth-child(1),
    html.kriman-xmas.kriman-local body .markdown-body p:nth-child(2) {
      grid-column: 1 / -1;
    }
    html.kriman-xmas.kriman-local body .markdown-body p:nth-child(3) {
      grid-column: 1;
      grid-row: 3 / span 3;
    }
    html.kriman-xmas.kriman-local body .markdown-body p:nth-child(4),
    html.kriman-xmas.kriman-local body .markdown-body p:nth-child(5),
    html.kriman-xmas.kriman-local body .markdown-body p:nth-child(6) {
      grid-column: 2;
    }
    html.kriman-xmas.kriman-local body .markdown-body p:last-child {
      grid-column: 1 / -1;
      padding: 9px 14px;
      border-radius: 999px;
      background: rgba(16, 24, 38, 0.56);
      border: 1px solid rgba(255, 255, 255, 0.14);
      box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.16);
      display: flex;
      justify-content: center;
      gap: 8px;
    }
    @media (max-width: 780px) {
      html.kriman-xmas.kriman-local body .markdown-body {
        grid-template-columns: 1fr !important;
      }
      html.kriman-xmas.kriman-local body .markdown-body p {
        grid-column: 1 !important;
        grid-row: auto !important;
      }
    }

    #kriman-xmas-canvas {
      position: fixed;
      inset: 0;
      width: 100vw;
      height: 100vh;
      pointer-events: none;
      z-index: 2147483000;
    }
  `;

  const style = document.createElement("style");
  style.textContent = CSS;
  document.head.appendChild(style);

  const bg = document.createElement("img");
  bg.id = "kriman-xmas-bg";
  bg.src = assetUrl("winter-bg.jpg");
  bg.alt = "";

  const pblurSoft = document.createElement("div");
  pblurSoft.id = "kriman-xmas-pblur-soft";
  pblurSoft.className = "kriman-pblur";

  const pblurDeep = document.createElement("div");
  pblurDeep.id = "kriman-xmas-pblur-deep";
  pblurDeep.className = "kriman-pblur";

  const canvas = document.createElement("canvas");
  canvas.id = "kriman-xmas-canvas";
  const ctx = canvas.getContext("2d");

  document.body.prepend(bg, pblurSoft, pblurDeep);
  document.body.append(canvas);

  const SELECTORS = [
    ".page-profile .UnderlineNav:not(.user-profile-nav)",
    ".h-card",
    ".profile-readme",
    ".page-profile .Box:has(article.markdown-body)",
    ".page-profile .border:has(article.markdown-body):not(:has(.Box))",
    ".pinned-item-list-item",
    "#user-repositories-list li",
    "#user-starred-repos .col-12.width-full.border-bottom",
    ".js-yearly-contributions .border",
    ".BorderGrid-cell",
    "#repo-content-pjax-container .Box:has(article.markdown-body)",
    "#repo-content-pjax-container div:has(> table[aria-labelledby='folders-and-files'])",
    ".footer, footer",
    "html.kriman-local body .markdown-body",
    "html.kriman-local body .markdown-body img",
  ].join(",");

  const BIN = 5;
  const MAX_PILE = 10.5;
  const pointer = { x: -999, y: -999, vx: 0, vy: 0, active: false };
  const pileMap = new WeakMap();

  let W = 0;
  let H = 0;
  let shelves = [];
  const clumps = [];
  let rafId = 0;
  let scanQueued = false;

  const flakes = Array.from({ length: 280 }, (_, i) => ({
    x: Math.random() * (window.innerWidth || 1280),
    y: Math.random() * (window.innerHeight || 800),
    vx: 0,
    vy: 0.58 + (i % 3) * 0.36 + Math.random() * 0.35,
    r: 1.5 + (i % 3) * 0.9,
    phase: Math.random() * Math.PI * 2,
    op: 0.44 + (i % 3) * 0.22,
  }));

  function resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = window.innerWidth;
    H = window.innerHeight;
    canvas.width = Math.floor(W * dpr);
    canvas.height = Math.floor(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    scanShelves();
  }

  function scanShelves() {
    scanQueued = false;
    const next = [];
    for (const el of document.querySelectorAll(SELECTORS)) {
      const r = el.getBoundingClientRect();
      if (r.width < 80 || r.height < 20) continue;
      const inset = el.matches(".UnderlineNav, .h-card, .profile-readme, .Box, .pinned-item-list-item, #user-repositories-list li, #user-starred-repos .col-12, .js-yearly-contributions .border, .BorderGrid-cell, .markdown-body, div:has(> table)") ? 24 : 12;
      const len = Math.max(4, Math.ceil((r.width - inset * 2) / BIN) + 2);
      let state = pileMap.get(el);
      if (!state || state.pile.length !== len) {
        state = { pile: new Float32Array(len), vel: new Float32Array(len), prevTop: r.top };
        pileMap.set(el, state);
      }
      next.push({ el, inset, left: r.left + inset, right: r.right - inset, top: r.top, state });
    }
    shelves = next;
  }

  function queueScan() {
    if (scanQueued || !prefs.enabled || !isTargetPage()) return;
    scanQueued = true;
    requestAnimationFrame(scanShelves);
  }

  function addSnow(pile, idx, amount, maxH) {
    const k = [0.28, 0.72, 1.0, 0.72, 0.28];
    for (let o = -2; o <= 2; o++) {
      const i = idx + o;
      if (i > 0 && i < pile.length - 1) {
        pile[i] = Math.min(maxH, pile[i] + amount * k[o + 2]);
      }
    }
  }

  function spawnClump(x, y, vx, vy, r = 1.6) {
    if (clumps.length < 180) clumps.push({ x, y, vx, vy, r });
  }

  function landOnShelf(x, y, prevY, amount) {
    for (const sh of shelves) {
      if (sh.top < -16 || sh.top > H + 16 || x < sh.left || x > sh.right) continue;
      const idx = Math.floor((x - sh.left) / BIN);
      const pile = sh.state.pile;
      const crest = idx >= 0 && idx < pile.length ? pile[idx] : 0;
      const hitY = sh.top - crest;
      if (y >= hitY - 1.5 && prevY <= sh.top + 5) {
        addSnow(pile, idx, amount, MAX_PILE);
        return { sh, crest };
      }
    }
    return null;
  }

  function stepShelfPhysics(sh, wind) {
    const { pile, vel } = sh.state;
    const n = pile.length;
    const r = sh.el.getBoundingClientRect();
    sh.left = r.left + sh.inset;
    sh.right = r.right - sh.inset;
    sh.top = r.top;

    const shelfVy = sh.state.prevTop === null ? 0 : sh.top - sh.state.prevTop;
    sh.state.prevTop = sh.top;
    if (sh.top < -30 || sh.top > H + 30) return;

    // Real-time scroll inertia: sudden drop/jolt detaches crests into airborne clumps
    const jolt = prefs.physics ? Math.abs(shelfVy) : 0;
    if (jolt > 3) {
      for (let i = 1; i < n - 1; i++) {
        if (pile[i] < 0.7) continue;
        vel[i] += Math.sin(i * 0.7 + sh.top * 0.05) * shelfVy * 0.04;
        if ((shelfVy > 4.5 || jolt > 12) && Math.random() < Math.min(0.26, jolt * 0.014)) {
          const shed = Math.min(pile[i] * 0.42, 1.5);
          pile[i] -= shed;
          spawnClump(
            sh.left + i * BIN + (Math.random() - 0.5) * 3,
            sh.top - pile[i] - 1,
            (Math.random() - 0.5) * 1.4,
            Math.max(-1.8, -shelfVy * 0.18) + Math.random() * 0.5,
            1.1 + shed * 0.6
          );
        }
      }
    }

    // Cursor snow plow & scatter on direct contact with accumulated snow
    if (prefs.physics && pointer.active && pointer.y >= sh.top - 16 && pointer.y <= sh.top + 10 && pointer.x >= sh.left - 8 && pointer.x <= sh.right + 8) {
      const hitIdx = Math.floor((pointer.x - sh.left) / BIN);
      const speed = Math.hypot(pointer.vx, pointer.vy);
      for (let o = -3; o <= 3; o++) {
        const i = hitIdx + o;
        if (i <= 0 || i >= n - 1 || pile[i] < 0.35) continue;
        const dir = o === 0 ? (pointer.vx >= 0 ? 1 : -1) : Math.sign(o);
        const scoop = Math.min(pile[i] * 0.45, 0.5 + speed * 0.08);
        pile[i] -= scoop;
        vel[i] += dir * (0.45 + speed * 0.04);
        if (Math.random() < 0.45) {
          spawnClump(sh.left + i * BIN, sh.top - pile[i] - 1, pointer.vx * 0.25 + dir * 1.2, -0.9 - Math.random() * 1.5, 1.4);
        }
      }
    }

    // Lateral slosh, sandpile angle-of-repose relaxation, and rounded corner drip-off
    for (let i = 1; i < n - 1; i++) {
      vel[i] = vel[i] * 0.86 + wind * 0.012;
      const move = Math.max(-0.5, Math.min(0.5, pile[i] * vel[i] * 0.08));
      const dst = move >= 0 ? i + 1 : i - 1;
      const mag = Math.min(pile[i], Math.abs(move));
      if (dst > 0 && dst < n - 1) {
        pile[i] -= mag;
        pile[dst] += mag;
      }
      const nextDiff = pile[i] - pile[i + 1];
      if (Math.abs(nextDiff) > 1.05 && i + 1 < n - 1) {
        const slide = (Math.abs(nextDiff) - 1.05) * 0.2;
        if (nextDiff > 0) {
          pile[i] -= slide;
          pile[i + 1] += slide;
        } else {
          pile[i + 1] -= slide;
          pile[i] += slide;
        }
      }
      pile[i] *= 0.99975;
    }

    // Spill excess snow smoothly off curved left/right corners
    for (const edge of [1, n - 2]) {
      if (pile[edge] > 1.8 && Math.random() < 0.14) {
        const drip = (pile[edge] - 1.8) * 0.25;
        pile[edge] -= drip;
        spawnClump(sh.left + edge * BIN, sh.top, (edge === 1 ? -1 : 1) * (0.6 + Math.random() * 0.7), 0.4, 1.3);
      }
    }
  }

  function drawCurvedPile(x0, baseY, pile) {
    const n = pile.length;
    if (n < 3) return;
    let active = false;
    for (let i = 0; i < n; i++) {
      if (pile[i] > 0.2) {
        active = true;
        break;
      }
    }
    if (!active) return;

    ctx.beginPath();
    ctx.moveTo(x0, baseY);
    let prevX = x0;
    let prevY = baseY - pile[0];
    ctx.lineTo(prevX, prevY);
    for (let i = 1; i < n; i++) {
      const x = x0 + i * BIN;
      const h = pile[i - 1] * 0.25 + pile[i] * 0.5 + pile[Math.min(n - 1, i + 1)] * 0.25;
      const y = baseY - h;
      ctx.quadraticCurveTo(prevX, prevY, (prevX + x) * 0.5, (prevY + y) * 0.5);
      prevX = x;
      prevY = y;
    }
    ctx.lineTo(x0 + (n - 1) * BIN, baseY);
    ctx.closePath();
    ctx.fill();
  }

  function resetFlake(f) {
    f.x = Math.random() * W;
    f.y = -8;
    f.vx = 0;
  }

  function tick(now) {
    if (!prefs.enabled || !isTargetPage()) return;
    ctx.clearRect(0, 0, W, H);
    shelves = shelves.filter((sh) => sh.el.isConnected);

    const wind = prefs.physics ? Math.sin(now * 0.0005) * 0.32 : 0.05;
    for (const sh of shelves) stepShelfPhysics(sh, wind);

    const activeCount = Math.min(flakes.length, prefs.density);
    for (let i = 0; i < activeCount; i++) {
      const f = flakes[i];
      f.phase += 0.02;
      if (prefs.physics && pointer.active) {
        const dx = f.x - pointer.x;
        const dy = f.y - pointer.y;
        const d2 = dx * dx + dy * dy;
        if (d2 > 1 && d2 < 4900) {
          const dist = Math.sqrt(d2);
          f.vx += (dx / dist) * (1 - dist / 70) * 0.62;
        }
      }
      f.vx *= 0.94;
      const prevY = f.y;
      f.x += wind + Math.sin(f.phase) * 0.42 + f.vx;
      f.y += f.vy;
      if (f.x < 0) f.x += W;
      if (f.x >= W) f.x -= W;

      const hit = landOnShelf(f.x, f.y, prevY, 1.35);
      if (hit) {
        if (f.r > 2.4) {
          spawnClump(f.x, hit.sh.top - hit.crest - 1, (Math.random() - 0.5) * 0.9, -0.6, 1.1);
        }
        resetFlake(f);
      } else if (f.y > H + 8) {
        resetFlake(f);
      }

      ctx.globalAlpha = f.op;
      ctx.fillStyle = f.r > 2.4 ? "#ffffff" : "#dbe9fa";
      ctx.beginPath();
      ctx.arc(f.x, f.y, f.r * 0.55, 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.fillStyle = "#ffffff";
    for (let i = clumps.length - 1; i >= 0; i--) {
      const c = clumps[i];
      const prevY = c.y;
      c.vx = c.vx * 0.985 + wind * 0.04;
      c.vy += 0.14;
      c.x += c.vx;
      c.y += c.vy;
      if (c.vy > 0 && landOnShelf(c.x, c.y, prevY, 0.7)) {
        clumps.splice(i, 1);
        continue;
      }
      if (c.y > H + 12) {
        clumps.splice(i, 1);
        continue;
      }
      ctx.globalAlpha = 0.85;
      ctx.beginPath();
      ctx.arc(c.x, c.y, c.r, 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.globalAlpha = 0.92;
    ctx.fillStyle = "#eef5fd";
    for (const sh of shelves) {
      if (sh.top < -16 || sh.top > H + 16) continue;
      drawCurvedPile(sh.left, sh.top + 1, sh.state.pile);
    }

    pointer.vx *= 0.8;
    pointer.vy *= 0.8;
    ctx.globalAlpha = 1;
    rafId = requestAnimationFrame(tick);
  }

  function applyBlur(on) {
    pblurSoft.style.display = on && prefs.blur > 0 ? "block" : "none";
    pblurDeep.style.display = on && prefs.blur > 0 ? "block" : "none";
    const blurCss = `blur(${prefs.blur}px) saturate(140%) brightness(${(0.92 - prefs.blur * 0.011).toFixed(2)})`;
    pblurDeep.style.backdropFilter = blurCss;
    pblurDeep.style.webkitBackdropFilter = blurCss;
  }

  function syncState() {
    const on = isTargetPage() && prefs.enabled;
    document.documentElement.classList.toggle("kriman-local", isLocal());
    document.documentElement.classList.toggle("kriman-xmas", on);
    bg.style.display = on ? "block" : "none";
    applyBlur(on);
    canvas.style.display = on ? "block" : "none";

    cancelAnimationFrame(rafId);
    if (on) {
      resize();
      rafId = requestAnimationFrame(tick);
    }
  }

  function clearSnow() {
    clumps.length = 0;
    for (const sh of shelves) {
      sh.state.pile.fill(0);
      sh.state.vel.fill(0);
    }
  }

  if (typeof chrome !== "undefined" && chrome.storage?.local) {
    chrome.storage.local.get("prefs", ({ prefs: stored }) => {
      if (stored) {
        prefs = { ...DEFAULT_PREFS, ...stored };
        syncState();
      } else {
        chrome.storage.local.set({ prefs });
      }
    });
    chrome.storage.onChanged.addListener((changes, area) => {
      if (area !== "local" || !changes.prefs?.newValue) return;
      const wasEnabled = prefs.enabled;
      prefs = { ...DEFAULT_PREFS, ...changes.prefs.newValue };
      if (prefs.enabled !== wasEnabled) syncState();
      else applyBlur(isTargetPage() && prefs.enabled);
    });
    chrome.runtime?.onMessage?.addListener((msg) => {
      if (msg?.type === "kriman-clear") clearSnow();
    });
  }

  window.addEventListener("mousemove", (e) => {
    pointer.vx = pointer.active ? e.clientX - pointer.x : 0;
    pointer.vy = pointer.active ? e.clientY - pointer.y : 0;
    pointer.x = e.clientX;
    pointer.y = e.clientY;
    pointer.active = true;
  }, { passive: true });
  window.addEventListener("mouseleave", () => { pointer.active = false; pointer.vx = 0; pointer.vy = 0; });
  window.addEventListener("resize", resize);
  document.addEventListener("turbo:load", syncState);
  document.addEventListener("turbo:frame-load", queueScan);
  document.addEventListener("turbo:render", queueScan);
  new MutationObserver(queueScan).observe(document.body, { childList: true, subtree: true });
  syncState();
})();
