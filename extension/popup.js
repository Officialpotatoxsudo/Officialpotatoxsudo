(() => {
  const DEFAULTS = { enabled: true, density: 190, blur: 20, physics: true, threeD: true };
  let prefs = { ...DEFAULTS };

  const powerBtn = document.getElementById("power");
  const powerLabel = document.getElementById("power-label");
  const physicsBtn = document.getElementById("physics");
  const threeDBtn = document.getElementById("three-d");
  const clearBtn = document.getElementById("clear");
  const densityIn = document.getElementById("density");
  const blurIn = document.getElementById("blur");
  const densityVal = document.getElementById("density-val");
  const blurVal = document.getElementById("blur-val");

  function render() {
    powerBtn.classList.toggle("is-on", prefs.enabled);
    powerLabel.textContent = prefs.enabled ? "Winter" : "Off";
    physicsBtn.textContent = `Physics: ${prefs.physics ? "On" : "Off"}`;
    physicsBtn.classList.toggle("is-on", prefs.physics);
    threeDBtn.textContent = `3D: ${prefs.threeD ? "On" : "Off"}`;
    threeDBtn.classList.toggle("is-on", prefs.threeD);
    densityIn.value = String(prefs.density);
    densityVal.textContent = String(prefs.density);
    blurIn.value = String(prefs.blur);
    blurVal.textContent = `${prefs.blur}px`;
  }

  function save() {
    chrome.storage.local.set({ prefs });
  }

  chrome.storage.local.get("prefs", ({ prefs: stored }) => {
    prefs = { ...DEFAULTS, ...(stored || {}) };
    render();
  });

  powerBtn.addEventListener("click", () => {
    prefs.enabled = !prefs.enabled;
    render();
    save();
  });
  physicsBtn.addEventListener("click", () => {
    prefs.physics = !prefs.physics;
    render();
    save();
  });
  threeDBtn.addEventListener("click", () => {
    prefs.threeD = !prefs.threeD;
    render();
    save();
  });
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
  clearBtn.addEventListener("click", () => {
    chrome.tabs.query({ active: true, currentWindow: true }, ([tab]) => {
      if (tab?.id) chrome.tabs.sendMessage(tab.id, { type: "kriman-clear" }).catch(() => {});
    });
  });
})();
