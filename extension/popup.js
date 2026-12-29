(() => {
  const DEFAULTS = { enabled: true, density: 170, blur: 18, scale: 0.7, zeroG: true, gravity: true, voidBlend: true };
  let prefs = { ...DEFAULTS };

  const powerBtn = document.getElementById("power");
  const powerLabel = document.getElementById("power-label");
  const floatBtn = document.getElementById("float");
  const gravityBtn = document.getElementById("gravity");
  const voidBtn = document.getElementById("void");
  const replayBtn = document.getElementById("replay");
  const densityIn = document.getElementById("density");
  const blurIn = document.getElementById("blur");
  const scaleIn = document.getElementById("scale");
  const densityVal = document.getElementById("density-val");
  const blurVal = document.getElementById("blur-val");
  const scaleVal = document.getElementById("scale-val");

  function render() {
    powerBtn.classList.toggle("is-on", prefs.enabled);
    powerLabel.textContent = prefs.enabled ? "On" : "Off";
    floatBtn.classList.toggle("is-on", prefs.zeroG);
    gravityBtn.classList.toggle("is-on", prefs.gravity);
    voidBtn.classList.toggle("is-on", prefs.voidBlend);
    densityIn.value = String(prefs.density);
    densityVal.textContent = String(prefs.density);
    blurIn.value = String(prefs.blur);
    blurVal.textContent = `${prefs.blur}px`;
    scaleIn.value = String(prefs.scale);
    scaleVal.textContent = `${Number(prefs.scale).toFixed(2)}×`;
  }

  function save() {
    chrome.storage.local.set({ spacePrefs: prefs });
  }

  chrome.storage.local.get("spacePrefs", ({ spacePrefs: stored }) => {
    prefs = { ...DEFAULTS, ...(stored || {}) };
    render();
  });

  powerBtn.addEventListener("click", () => { prefs.enabled = !prefs.enabled; render(); save(); });
  floatBtn.addEventListener("click", () => { prefs.zeroG = !prefs.zeroG; render(); save(); });
  gravityBtn.addEventListener("click", () => { prefs.gravity = !prefs.gravity; render(); save(); });
  voidBtn.addEventListener("click", () => { prefs.voidBlend = !prefs.voidBlend; render(); save(); });
  densityIn.addEventListener("input", () => {
    prefs.density = Number(densityIn.value);
    densityVal.textContent = String(prefs.density);
    save();
  });
  blurIn.addEventListener("input", () => {
    prefs.blur = Number(blurIn.value);
    blurVal.textContent = `${prefs.blur}px`;
    save();
  });
  scaleIn.addEventListener("input", () => {
    prefs.scale = Number(scaleIn.value);
    scaleVal.textContent = `${Number(scaleIn.value).toFixed(2)}×`;
    save();
  });
  replayBtn.addEventListener("click", () => {
    chrome.tabs.query({ active: true, currentWindow: true }, ([tab]) => {
      if (tab?.id) chrome.tabs.sendMessage(tab.id, { type: "kriman-space-replay" }).catch(() => {});
    });
  });
})();
