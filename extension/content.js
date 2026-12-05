(() => {
  if (window.__krimanXmasLoaded) return;
  window.__krimanXmasLoaded = true;

  const PREFS_KEY = "kriman-xmas-prefs";
  const DEFAULT_PREFS = { enabled: true, density: 190, blur: 20, physics: true, threeD: true };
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
      transform-origin: center center;
      will-change: transform;
      z-index: -2;
    }
    .kriman-pblur {
      position: fixed;
      inset: -48px;
      width: calc(100vw + 96px);
      height: calc(100vh + 96px);
      pointer-events: none;
      will-change: transform;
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

    /* Shared Liquid Glass card surface + dynamic 3D specular glare */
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
      background-color: transparent !important;
      background-image:
        radial-gradient(460px circle at var(--k-gx, 50%) var(--k-gy, 10%), rgba(255, 255, 255, 0.13), transparent 62%),
        linear-gradient(155deg, rgba(24, 38, 60, 0.44) 0%, rgba(10, 15, 25, 0.58) 52%, rgba(6, 10, 18, 0.64) 100%) !important;
      -webkit-backdrop-filter: blur(28px) saturate(190%) brightness(1.06) contrast(1.04) !important;
      backdrop-filter: blur(28px) saturate(190%) brightness(1.06) contrast(1.04) !important;
      border: 1px solid rgba(255, 255, 255, 0.18) !important;
      border-top-color: rgba(255, 255, 255, 0.42) !important;
      border-left-color: rgba(255, 255, 255, 0.24) !important;
      border-radius: 30px !important;
      overflow: hidden !important;
      box-shadow: inset 0 1.5px 1px rgba(255, 255, 255, 0.28), inset 0 -1px 1px rgba(255, 255, 255, 0.06), 0 24px 56px rgba(0, 0, 0, 0.52) !important;
    }

    /* 3D Spatial Scroll + Interactive Tilt Surfaces */
    html.kriman-xmas.kriman-3d .page-profile .UnderlineNav:not(.user-profile-nav),
    html.kriman-xmas.kriman-3d .page-profile .h-card,
    html.kriman-xmas.kriman-3d .profile-readme,
    html.kriman-xmas.kriman-3d .page-profile .Box:has(article.markdown-body),
    html.kriman-xmas.kriman-3d .page-profile .border:has(article.markdown-body):not(:has(.Box)),
    html.kriman-xmas.kriman-3d .page-profile .markdown-body > p,
    html.kriman-xmas.kriman-3d.kriman-local body .markdown-body > p,
    html.kriman-xmas.kriman-3d .pinned-item-list-item,
    html.kriman-xmas.kriman-3d #user-repositories-list li,
    html.kriman-xmas.kriman-3d #user-starred-repos .col-12.width-full.border-bottom,
    html.kriman-xmas.kriman-3d .js-yearly-contributions .border,
    html.kriman-xmas.kriman-3d .BorderGrid-cell,
    html.kriman-xmas.kriman-3d #repo-content-pjax-container .Box:has(article.markdown-body),
    html.kriman-xmas.kriman-3d #repo-content-pjax-container div:has(> table[aria-labelledby="folders-and-files"]),
    html.kriman-xmas.kriman-local.kriman-3d body .markdown-body {
      transform: perspective(760px) translate3d(0, var(--k-y, 0px), var(--k-z, 0px)) rotateX(var(--k-rx, 0deg)) rotateY(var(--k-ry, 0deg)) scale(var(--k-s, 1)) !important;
      transform-origin: center center !important;
      will-change: transform;
      transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
    }
    html.kriman-xmas.kriman-3d .page-profile .h-card .clearfix:has(.vcard-names) .avatar-user {
      transform: translate3d(var(--k-ax, 0px), var(--k-ay, 0px), 0) !important;
      will-change: transform;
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
      padding: 16px 20px !important;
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
    html.kriman-xmas:not(.kriman-3d) .pinned-item-list-item:hover,
    html.kriman-xmas:not(.kriman-3d) #user-repositories-list li:hover,
    html.kriman-xmas:not(.kriman-3d) #user-starred-repos .col-12.width-full.border-bottom:hover {
      transform: translateY(-2px);
    }
    html.kriman-xmas .pinned-item-list-item:hover,
    html.kriman-xmas #user-repositories-list li:hover,
    html.kriman-xmas #user-starred-repos .col-12.width-full.border-bottom:hover {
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

  const CARD_3D_SELECTOR = [
    ".page-profile .UnderlineNav:not(.user-profile-nav)",
    ".page-profile .h-card",
    ".profile-readme",
    ".page-profile .Box:has(article.markdown-body)",
    ".page-profile .border:has(article.markdown-body):not(:has(.Box))",
    ".page-profile .markdown-body > p",
    "html.kriman-local body .markdown-body > p",
    ".pinned-item-list-item",
    "#user-repositories-list li",
    "#user-starred-repos .col-12.width-full.border-bottom",
    ".js-yearly-contributions .border",
    ".BorderGrid-cell",
    "#repo-content-pjax-container .Box:has(article.markdown-body)",
    "#repo-content-pjax-container div:has(> table[aria-labelledby='folders-and-files'])",
    "html.kriman-local body .markdown-body",
  ].join(",");

  const BIN = 5;
  const MAX_PILE = 10.5;
  const pointer = { x: -999, y: -999, vx: 0, vy: 0, active: false };
  const pileMap = new WeakMap();
  const cardStates = new WeakMap();
  const cam = { x: 0, y: 0, rx: 0, ry: 0, scrollVel: 0, lastScrollY: window.scrollY };

  let W = 0;
  let H = 0;
  let shelves = [];
  let cards3D = [];
  const clumps = [];
  let rafId = 0;
  let scanQueued = false;

  const flakes = Array.from({ length: 280 }, (_, i) => {
    const z = i < 84 ? 0.2 + Math.random() * 0.22 : i < 224 ? 0.44 + Math.random() * 0.36 : 0.82 + Math.random() * 0.18;
    return {
      z,
      x: Math.random() * (window.innerWidth || 1280),
      y: Math.random() * (window.innerHeight || 800),
      vx: 0,
      vy: 0.42 + z * 0.98 + Math.random() * 0.28,
      r: 0.8 + z * 2.55,
      phase: Math.random() * Math.PI * 2,
      op: 0.22 + z * 0.56,
    };
  });

  const clamp = (v, lo, hi) => (v < lo ? lo : v > hi ? hi : v);
  const lerp = (a, b, t) => a + (b - a) * t;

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
    cards3D = Array.from(document.querySelectorAll(CARD_3D_SELECTOR));
  }

  function resetCards3D() {
    bg.style.transform = "";
    pblurDeep.style.transform = "";
    for (const el of cards3D) {
      el.style.removeProperty("--k-y");
      el.style.removeProperty("--k-z");
      el.style.removeProperty("--k-rx");
      el.style.removeProperty("--k-ry");
      el.style.removeProperty("--k-s");
      el.style.removeProperty("--k-gx");
      el.style.removeProperty("--k-gy");
    }
    const avatar = document.querySelector(".page-profile .h-card .clearfix:has(.vcard-names) .avatar-user");
    if (avatar) {
      avatar.style.removeProperty("--k-ax");
      avatar.style.removeProperty("--k-ay");
    }
  }

  function step3D(scrollDy) {
    if (!prefs.threeD) return;
    cam.scrollVel = lerp(cam.scrollVel, clamp(scrollDy, -75, 75), 0.2);
    if (Math.abs(cam.scrollVel) < 0.02) cam.scrollVel = 0;

    const maxScroll = Math.max(1, document.documentElement.scrollHeight - H);
    const scrollRatio = clamp(window.scrollY / maxScroll, 0, 1);
    const px = pointer.active ? clamp(pointer.x / Math.max(1, W) - 0.5, -0.5, 0.5) : 0;
    const py = pointer.active ? clamp(pointer.y / Math.max(1, H) - 0.5, -0.5, 0.5) : 0;

    cam.x = lerp(cam.x, -px * 74, 0.08);
    cam.y = lerp(cam.y, -py * 42 + (0.5 - scrollRatio) * 114 - clamp(cam.scrollVel * 0.45, -24, 24), 0.08);
    cam.rx = lerp(cam.rx, py * 5.6, 0.08);
    cam.ry = lerp(cam.ry, -px * 6.8, 0.08);

    const bgScale = (1.28 + scrollRatio * 0.04).toFixed(4);
    bg.style.transform = `perspective(900px) translate3d(${cam.x.toFixed(1)}px, ${cam.y.toFixed(1)}px, 0) rotateX(${cam.rx.toFixed(2)}deg) rotateY(${cam.ry.toFixed(2)}deg) scale(${bgScale})`;
    pblurDeep.style.transform = `translate3d(${(px * 36).toFixed(1)}px, ${(py * 24).toFixed(1)}px, 0)`;

    const avatar = document.querySelector(".page-profile .h-card .clearfix:has(.vcard-names) .avatar-user");
    if (avatar) {
      avatar.style.setProperty("--k-ax", `${(px * 15).toFixed(1)}px`);
      avatar.style.setProperty("--k-ay", `${(py * 15 - clamp(cam.scrollVel * 0.2, -8, 8)).toFixed(1)}px`);
    }

    cards3D = cards3D.filter((el) => el.isConnected);
    for (const el of cards3D) {
      let st = cardStates.get(el);
      if (!st) {
        st = { rx: 0, ry: 0, s: 1, y: 0, z: 0, gx: 50, gy: 12 };
        cardStates.set(el, st);
      }
      const r = el.getBoundingClientRect();
      if (r.width < 40 || r.height < 20 || r.bottom < -180 || r.top > H + 180) continue;

      const isPlate = el.matches("p");
      const isLeftRail = el.matches(".h-card");
      const isBigBox = !isPlate && r.height > 540;

      const restCenter = (r.top - st.y) + r.height * 0.5;
      const distNorm = clamp((restCenter - H * 0.5) / (H * 0.58), -1.4, 1.4);
      const hScale = isBigBox ? 0.28 : clamp(380 / Math.max(160, r.height), 0.45, 1.0);
      const wScale = clamp(340 / Math.max(200, r.width), 0.38, 1.0);

      const drumRx = isLeftRail ? 0 : -distNorm * (isPlate ? 14.5 : 13.0) * hScale;
      const velRx = clamp(cam.scrollVel * (isLeftRail ? -0.22 : 0.42), -12, 12) * hScale;

      const isOver = pointer.active && pointer.x >= r.left && pointer.x <= r.right && pointer.y >= r.top && pointer.y <= r.bottom;
      let tRx = drumRx + velRx + -py * 4.5 * hScale;
      let tRy = px * (isLeftRail ? 6.5 : 4.8) * wScale;
      let tZ = isLeftRail ? 10 : isBigBox ? 0 : clamp(18 - Math.abs(distNorm) * 86, -78, 18) * hScale;
      let tS = isBigBox ? 1 : 1 - Math.abs(distNorm) * 0.025 * hScale;
      let tY = isLeftRail ? clamp(cam.scrollVel * 0.45, -18, 18) : clamp(-cam.scrollVel * 0.34 * hScale, -18, 18);
      let tGx = 50 - cam.ry * 4.5;
      let tGy = 14 + cam.rx * 4.5;

      if (isOver) {
        const nx = clamp((pointer.x - (r.left + r.width * 0.5)) / (r.width * 0.5), -1, 1);
        const ny = clamp((pointer.y - (r.top + r.height * 0.5)) / (r.height * 0.5), -1, 1);
        tRx = drumRx * 0.3 + velRx * 0.35 + -ny * (isPlate ? 8.5 : 9.5) * hScale;
        tRy = nx * (isLeftRail ? 9.5 : 7.5) * wScale;
        tZ = isBigBox ? 0 : (isPlate ? 18 : 26) * hScale;
        tS = isBigBox ? 1 : isPlate ? 1.005 : 1 + 0.014 * hScale;
        tY = isBigBox ? tY : -3 * hScale;
        tGx = nx * 50 + 50;
        tGy = ny * 50 + 50;
      }

      st.rx = lerp(st.rx, tRx, 0.14);
      st.ry = lerp(st.ry, tRy, 0.14);
      st.z = lerp(st.z, tZ, 0.14);
      st.s = lerp(st.s, tS, 0.14);
      st.y = lerp(st.y, tY, 0.14);
      st.gx = lerp(st.gx, tGx, 0.16);
      st.gy = lerp(st.gy, tGy, 0.16);

      el.style.setProperty("--k-rx", `${st.rx.toFixed(2)}deg`);
      el.style.setProperty("--k-ry", `${st.ry.toFixed(2)}deg`);
      el.style.setProperty("--k-z", `${st.z.toFixed(1)}px`);
      el.style.setProperty("--k-s", st.s.toFixed(4));
      el.style.setProperty("--k-y", `${st.y.toFixed(2)}px`);
      el.style.setProperty("--k-gx", `${st.gx.toFixed(1)}%`);
      el.style.setProperty("--k-gy", `${st.gy.toFixed(1)}%`);
    }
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

    const scrollDy = window.scrollY - cam.lastScrollY;
    cam.lastScrollY = window.scrollY;
    step3D(scrollDy);

    const wind = prefs.physics ? Math.sin(now * 0.0005) * 0.32 : 0.05;
    for (const sh of shelves) stepShelfPhysics(sh, wind);

    const activeCount = Math.min(flakes.length, prefs.density);
    for (let i = 0; i < activeCount; i++) {
      const f = flakes[i];
      f.phase += 0.02 + f.z * 0.01;
      if (prefs.physics && pointer.active) {
        const dx = f.x - pointer.x;
        const dy = f.y - pointer.y;
        const d2 = dx * dx + dy * dy;
        const hitR = 4200 + f.z * 2800;
        if (d2 > 1 && d2 < hitR) {
          const dist = Math.sqrt(d2);
          f.vx += (dx / dist) * (1 - dist / Math.sqrt(hitR)) * (0.42 + f.z * 0.45);
        }
      }
      f.vx *= 0.94;
      const prevY = f.y;
      const scrollParallax = prefs.threeD ? scrollDy * f.z * 1.45 : 0;
      f.x += (wind * (0.4 + f.z * 1.1)) + Math.sin(f.phase) * (0.25 + f.z * 0.4) + f.vx;
      f.y += f.vy - scrollParallax;
      if (f.x < 0) f.x += W;
      if (f.x >= W) f.x -= W;
      if (scrollParallax > 0 && f.y < -14) f.y += H + 24;
      if (scrollParallax < 0 && f.y > H + 14) f.y -= H + 24;

      const canLand = !prefs.threeD || f.z >= 0.44;
      const hit = canLand ? landOnShelf(f.x, f.y, prevY, 1.0 + f.z * 0.55) : null;
      if (hit) {
        if (f.z > 0.72) {
          spawnClump(f.x, hit.sh.top - hit.crest - 1, (Math.random() - 0.5) * 0.9, -0.6, 1.1);
        }
        resetFlake(f);
      } else if (f.y > H + 14) {
        resetFlake(f);
      }

      if (f.z > 0.82 && prefs.threeD) {
        ctx.globalAlpha = f.op * 0.24;
        ctx.fillStyle = "#b9dcff";
        ctx.beginPath();
        ctx.arc(f.x, f.y, f.r * 1.45, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.globalAlpha = f.op;
      ctx.fillStyle = f.z > 0.7 ? "#ffffff" : f.z > 0.42 ? "#dbe9fa" : "#9dc2e6";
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
    const is3D = on && prefs.threeD;
    document.documentElement.classList.toggle("kriman-local", isLocal());
    document.documentElement.classList.toggle("kriman-xmas", on);
    document.documentElement.classList.toggle("kriman-3d", is3D);
    bg.style.display = on ? "block" : "none";
    applyBlur(on);
    canvas.style.display = on ? "block" : "none";
    if (!is3D) resetCards3D();

    cancelAnimationFrame(rafId);
    if (on) {
      cam.lastScrollY = window.scrollY;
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
      const was3D = prefs.threeD;
      prefs = { ...DEFAULT_PREFS, ...changes.prefs.newValue };
      if (prefs.enabled !== wasEnabled || prefs.threeD !== was3D) syncState();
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
