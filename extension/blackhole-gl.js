(() => {
  if (window.KrimanBlackHole) return;

  const VERT_SRC = `
    attribute vec2 aPos;
    varying vec2 vUv;
    void main() {
      vUv = aPos * 0.5 + 0.5;
      gl_Position = vec4(aPos, 0.0, 1.0);
    }
  `;

  // Full-viewport real-time WebGL monochrome deep-space Schwarzschild black hole:
  //   - Exact null-geodesic light bending around the event horizon
  //   - Gravitationally lensed stars + spiral galaxies + domain-warped dust nebula
  //     sampled directly on the deflected sky sphere so light bends genuinely
  //   - Organic sheared accretion plasma with balanced Doppler beaming
  //   - Razor-thin n->inf photon ring strictly behind the foreground slab
  //   - Scroll-linked approach & smooth mouse orbital parallax
  //   - Horizon aperture startup flare (uBoot: 0 -> 1) + analog silver-halide grain
  const FRAG_SRC = `
    precision highp float;

    varying vec2 vUv;
    uniform vec2 uRes;
    uniform float uTime;
    uniform vec2 uMouse;
    uniform float uScroll;
    uniform float uBoot;

    float hash(vec2 p) {
      p = fract(p * vec2(123.34, 456.21));
      p += dot(p, p + 45.32);
      return fract(p.x * p.y);
    }

    float noise(vec2 p) {
      vec2 i = floor(p);
      vec2 f = fract(p);
      vec2 u = f * f * (3.0 - 2.0 * f);
      return mix(
        mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x),
        mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x),
        u.y
      );
    }

    float fbm2(vec2 p) {
      float v = 0.0;
      float a = 0.52;
      mat2 rot = mat2(0.80, 0.60, -0.60, 0.80);
      for (int i = 0; i < 4; i++) {
        v += a * noise(p);
        p = rot * p * 2.06 + vec2(1.9, -1.2);
        a *= 0.49;
      }
      return v;
    }

    float fbmCirc(float logR, float ang, float fr, float fa) {
      float ca = cos(ang) * fa;
      float sa = sin(ang) * fa;
      float n1 = noise(vec2(logR * fr + ca, sa + logR * fr * 0.19));
      float n2 = noise(vec2(logR * fr * 2.12 - sa * 1.65, ca * 1.65 + logR * fr * 0.34));
      float n3 = noise(vec2(logR * fr * 4.35 + ca * 2.55, -sa * 2.55 + logR * fr * 0.62));
      return n1 * 0.54 + n2 * 0.30 + n3 * 0.16;
    }

    float plasmaTex(float r, float phi, float t) {
      const float rIn = 2.30;
      float logR = log(max(r, 0.5));
      float spiral = 4.6 / pow(max(r / rIn, 0.6), 0.72);
      float adv = t * (0.26 / pow(max(r / rIn, 0.65), 0.85));
      float baseAng = phi + spiral + adv;

      float warpA = (fbmCirc(logR, baseAng, 3.2, 1.4) - 0.5) * 1.15;
      float warpR = (fbmCirc(logR, baseAng + 1.1, 2.5, 1.1) - 0.5) * 0.32;
      float rw = logR + warpR;
      float aw = baseAng + warpA;

      float cloud = fbmCirc(rw, aw, 2.7, 1.35);
      float wispA = fbmCirc(rw, aw + rw * 2.2, 7.6, 1.85);
      float ridges = pow(clamp(1.0 - abs(wispA * 2.0 - 1.0), 0.0, 1.0), 2.1);
      float broad = pow(clamp(cloud * 1.18 - 0.14, 0.0, 1.0), 1.25);
      return clamp((broad * 0.52 + ridges * 0.64) * 1.05, 0.0, 2.2);
    }

    float spiralGalaxy(vec2 sky, vec2 c, float rad, float tilt, float squash, float bright) {
      vec2 d = sky - c;
      float ct = cos(tilt), st = sin(tilt);
      vec2 g = vec2(d.x * ct - d.y * st, (d.x * st + d.y * ct) / squash);
      float rr = length(g) / rad;
      if (rr > 1.8) return 0.0;
      float ang = atan(g.y, g.x);
      float sp = cos(ang * 2.0 - log(max(rr, 0.04)) * 4.2);
      float arms = pow(clamp(0.5 + 0.5 * sp, 0.0, 1.0), 2.3);
      float core = exp(-rr * rr * 22.0) * 1.35 + exp(-rr * 5.2) * 0.42;
      float disk = arms * exp(-rr * 2.5) * (1.0 - exp(-rr * 9.0)) * 0.62;
      float fade = 1.0 - smoothstep(0.68, 1.45, rr);
      return (core + disk) * fade * bright;
    }

    float edgeGalaxy(vec2 sky, vec2 c, vec2 rr, float tilt, float bright) {
      vec2 d = sky - c;
      float ct = cos(tilt), st = sin(tilt);
      vec2 g = vec2((d.x * ct - d.y * st) / rr.x, (d.x * st + d.y * ct) / rr.y);
      float d2 = dot(g, g);
      if (d2 > 3.2) return 0.0;
      float core = exp(-d2 * 16.0) * 1.25;
      float halo = exp(-(abs(g.x) * 2.2 + abs(g.y) * 4.2)) * 0.45;
      float lane = 1.0 - 0.52 * exp(-pow(g.y * 5.0, 2.0)) * smoothstep(0.1, 0.45, abs(g.x));
      return (core + halo) * lane * bright * (1.0 - smoothstep(0.85, 1.65, sqrt(d2)));
    }

    float starLayer(vec2 uv, vec2 cells, float thresh, float gain, float sharp, float cosLat, float t) {
      vec2 g = uv * cells;
      vec2 id = floor(g);
      vec2 f = fract(g) - 0.5;
      float h = hash(id);
      if (h <= thresh) return 0.0;
      vec2 off = (vec2(hash(id + 11.7), hash(id + 29.3)) - 0.5) * 0.66;
      vec2 d = vec2((f.x - off.x) * cosLat, f.y - off.y);
      float mag = clamp((h - thresh) / max(1e-4, 1.0 - thresh), 0.0, 1.0);
      float tw = 0.72 + 0.28 * sin(t * (0.75 + mag * 1.1) + h * 90.0);
      return exp(-dot(d, d) / (sharp * (0.55 + 0.9 * mag))) * (0.28 + 1.15 * pow(mag, 1.3)) * gain * tw;
    }

    mat2 rot2(float a) {
      float c = cos(a), s = sin(a);
      return mat2(c, -s, s, c);
    }

    float acesFilm(float x) {
      return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0);
    }

    void main() {
      vec2 g = (gl_FragCoord.xy - 0.5 * uRes) / min(uRes.x, uRes.y);
      // Frame the monumental black hole slightly toward the upper-left horizon so it breathes dramatically around centered GitHub content
      vec2 p = rot2(0.105) * g;
      p.y += 0.06 - uScroll * 0.14;

      float boot = clamp(uBoot, 0.0, 1.0);
      float bootEase = 1.0 - pow(1.0 - boot, 3.0);

      // Gentle camera dolly on scroll + silky mouse orbital parallax
      float camDist = mix(29.0, 22.8, bootEase) - clamp(uScroll, 0.0, 1.0) * 6.8;
      float elev = 0.118 + uMouse.y * 0.08 - uScroll * 0.05;
      vec3 ro = vec3(0.0, camDist * sin(elev), camDist * cos(elev));
      ro.xz = rot2(uMouse.x * 0.22 + sin(uTime * 0.045) * 0.05) * ro.xz;

      vec3 fwd = normalize(-ro);
      vec3 right = normalize(cross(fwd, vec3(0.0, 1.0, 0.0)));
      vec3 up = cross(right, fwd);
      vec3 vel = normalize(fwd + 0.58 * (p.x * right + p.y * up));

      vec3 pos = ro;
      vec3 hVec = cross(pos, vel);
      float h2 = dot(hVec, hVec);
      float b = sqrt(h2);

      const float rs = 1.0;
      const float rIn = 2.30;
      const float rOut = 12.60;
      float coeff = -1.5 * rs * h2;

      float acc = 0.0;
      float trans = 1.0;
      bool swallowed = false;
      int crossings = 0;

      for (int i = 0; i < 64; i++) {
        float r2 = dot(pos, pos);
        float r = sqrt(max(r2, 1e-5));
        if (r <= rs * 1.01) {
          swallowed = true;
          break;
        }
        if (r > 36.0 && dot(pos, vel) > 0.0) break;

        float dt = min(clamp((r - 0.88) * 0.10, 0.042, 1.15), clamp(abs(pos.y) * 0.32 + 0.038, 0.038, 1.15));
        float invR5 = 1.0 / max(r2 * r2 * r, 1e-4);
        vec3 a = coeff * pos * invR5;

        vec3 pm = pos + 0.5 * vel * dt;
        vec3 vm = vel + 0.5 * a * dt;
        float rm2 = dot(pm, pm);
        float rm = sqrt(max(rm2, 1e-5));
        vec3 am = coeff * pm / max(rm2 * rm2 * rm, 1e-4);

        vec3 nextPos = pos + vm * dt;
        vec3 nextVel = vel + am * dt;

        if ((pos.y > 0.0 && nextPos.y <= 0.0) || (pos.y < 0.0 && nextPos.y >= 0.0)) {
          float frac = abs(pos.y) / max(abs(pos.y - nextPos.y), 1e-6);
          vec3 hit = mix(pos, nextPos, frac);
          float crad = length(hit.xz);
          if (crad >= rIn * 0.90 && crad <= rOut) {
            float phi = atan(hit.z, hit.x);
            float tex = plasmaTex(crad, phi, uTime);
            float edgeIn = smoothstep(rIn * 0.90, rIn + 0.22, crad);
            float edgeOut = pow(1.0 - smoothstep(rOut * 0.22, rOut * 0.95, crad), 1.35);
            float radialTemp = exp(-max(crad - rIn, 0.0) * 0.38);
            float innerRim = exp(-pow((crad - (rIn + 0.14)) / 0.22, 2.0)) * 1.40;

            float beta = clamp(0.56 / sqrt(max(crad / rIn, 1.0)), 0.0, 0.56);
            vec2 vt = vec2(hit.z, -hit.x) / max(crad, 1e-4);
            float cosAng = -(vt.x * nextVel.x + vt.y * nextVel.z);
            float dopRaw = sqrt(max(1.0 - beta * beta, 0.1)) / max(1.0 - beta * cosAng, 0.22);
            float dop = pow(clamp(dopRaw, 0.44, 1.80), 2.10);
            float grav = sqrt(clamp(1.0 - rs / max(crad, rs * 1.05), 0.15, 1.0));

            float orderGain = crossings == 0 ? 1.0 : (crossings == 1 ? 0.80 : 0.54);
            float lum = edgeIn * edgeOut * (0.18 + 1.30 * radialTemp + innerRim) * (0.10 + 1.15 * tex) * dop * grav * orderGain;
            float alpha = clamp(edgeIn * edgeOut * (0.20 + 0.72 * radialTemp) * (0.30 + 0.70 * tex), 0.0, 0.95);

            acc += trans * lum;
            trans *= (1.0 - alpha * 0.76);
            crossings += 1;
          }
        }

        pos = nextPos;
        vel = nextVel;
      }

      // Gravitationally lensed celestial sky: Milky-Way monochrome nebula, spiral/edge galaxies, stars!
      const float bCrit = 2.598076;
      if (!swallowed) {
        vec3 dv = normalize(vel);
        vec2 su = vec2(atan(dv.z, dv.x) * 0.1591549 + 0.5, asin(clamp(dv.y, -1.0, 1.0)) * 0.3183099 + 0.5);
        vec2 sky = vec2(atan(dv.x, -dv.z), asin(clamp(dv.y, -1.0, 1.0)));

        // Subtle tilted monochrome nebula dust band
        vec2 nb = rot2(0.38) * sky;
        float w1 = fbm2(nb * 5.2 + vec2(uTime * 0.004, 0.0));
        float neb = fbm2(nb * 6.8 + vec2(w1 - 0.5) * 1.5);
        float rift = smoothstep(0.36, 0.66, fbm2(nb * 8.6 + 2.0));
        float band = exp(-pow(nb.y / 0.18, 2.0));
        float nebGlow = pow(clamp(neb * 1.24 - 0.28, 0.0, 1.0), 1.6) * (0.26 + 0.74 * band) * (1.0 - 0.55 * rift) * 0.26;

        // Distant galaxies orbiting gracefully inside the deep margins
        float gals =
          spiralGalaxy(sky, vec2(-0.34, 0.14), 0.048, 0.38, 0.45, 0.75) +
          edgeGalaxy(sky, vec2(0.35, 0.12), vec2(0.052, 0.011), -0.32, 0.68) +
          spiralGalaxy(sky, vec2(0.28, -0.18), 0.036, -0.52, 0.55, 0.58) +
          edgeGalaxy(sky, vec2(-0.29, -0.19), vec2(0.038, 0.009), 0.28, 0.50);

        float cosLat = max(cos(sky.y), 0.25);
        float st =
          starLayer(su, vec2(170.0, 85.0), 0.968, 1.15, 0.0022, cosLat, uTime) +
          starLayer(su, vec2(340.0, 170.0), 0.964, 0.68, 0.0028, cosLat, uTime * 0.8);

        float einsteinAmp = 1.0 + 1.05 * exp(-pow(max(b - bCrit, 0.0) / 0.55, 2.0));
        float skyMask = smoothstep(bCrit + 0.04, bCrit + 0.36, b);
        acc += trans * skyMask * (nebGlow + gals + st * einsteinAmp);

        // Razor-thin photon edge strictly behind foreground disk
        float ringDop = clamp(0.80 - 0.46 * (p.x / max(length(p), 0.04)), 0.28, 1.32);
        float phRazor = exp(-pow((b - (bCrit + 0.006)) / 0.022, 2.0)) * ringDop * 1.05;
        acc += trans * phRazor;
      }

      // Startup horizon flash flare
      float flashLine = exp(-abs(g.y) * mix(220.0, 24.0, bootEase)) * (1.0 - smoothstep(0.28, 0.82, boot));
      float flashMask = smoothstep(0.0, 0.35, boot) * (1.0 - smoothstep(0.45, 0.95, abs(g.x) / max(0.05, bootEase * 1.45)));
      acc += flashLine * flashMask * 1.6;

      float vig = 1.0 - smoothstep(0.60, 1.40, length(g * vec2(0.80, 1.0)));
      float col = acesFilm(acc * 0.78 * mix(0.10, 1.0, vig) * smoothstep(0.02, 0.46, boot));
      col = pow(clamp(col, 0.0, 1.0), 1.04);
      float grain = (hash(gl_FragCoord.xy + fract(uTime * 11.3) * 100.0) - 0.5) * 0.018;
      col = clamp(col + grain, 0.0, 1.0);

      gl_FragColor = vec4(vec3(col), 1.0);
    }
  `;

  function compileShader(gl, type, src) {
    const sh = gl.createShader(type);
    gl.shaderSource(sh, src);
    gl.compileShader(sh);
    if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) {
      gl.deleteShader(sh);
      return null;
    }
    return sh;
  }

  function createFallback2D(canvas) {
    const ctx = canvas.getContext("2d");
    if (!ctx) return null;
    return {
      render({ width, height, boot }) {
        if (canvas.width !== width || canvas.height !== height) {
          canvas.width = width;
          canvas.height = height;
        }
        ctx.fillStyle = "#000000";
        ctx.fillRect(0, 0, width, height);
        const r = Math.min(width, height) * 0.16 * (0.4 + 0.6 * boot);
        ctx.save();
        ctx.translate(width * 0.5, height * 0.48);
        ctx.rotate(-0.105);
        const g = ctx.createRadialGradient(0, 0, r * 0.9, 0, 0, r * 3.0);
        g.addColorStop(0, "rgba(255,255,255,0.42)");
        g.addColorStop(0.26, "rgba(180,180,180,0.12)");
        g.addColorStop(1, "rgba(0,0,0,0)");
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.ellipse(0, 0, r * 3.0, r * 0.72, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = "#000000";
        ctx.beginPath();
        ctx.arc(0, 0, r, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = "rgba(255,255,255,0.78)";
        ctx.lineWidth = 1.2;
        ctx.stroke();
        ctx.restore();
      },
      destroy() {},
    };
  }

  function mount(canvas) {
    const gl = canvas.getContext("webgl", { alpha: false, antialias: false, depth: false, powerPreference: "low-power" });
    if (!gl) return createFallback2D(canvas);

    const vs = compileShader(gl, gl.VERTEX_SHADER, VERT_SRC);
    const fs = compileShader(gl, gl.FRAGMENT_SHADER, FRAG_SRC);
    if (!vs || !fs) return createFallback2D(canvas);

    const prog = gl.createProgram();
    gl.attachShader(prog, vs);
    gl.attachShader(prog, fs);
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return createFallback2D(canvas);

    const buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);

    const aPos = gl.getAttribLocation(prog, "aPos");
    gl.enableVertexAttribArray(aPos);
    gl.vertexAttribPointer(aPos, 2, gl.FLOAT, false, 0, 0);

    const uRes = gl.getUniformLocation(prog, "uRes");
    const uTime = gl.getUniformLocation(prog, "uTime");
    const uMouse = gl.getUniformLocation(prog, "uMouse");
    const uScroll = gl.getUniformLocation(prog, "uScroll");
    const uBoot = gl.getUniformLocation(prog, "uBoot");

    return {
      render({ width, height, time, mouse, scroll, boot }) {
        if (canvas.width !== width || canvas.height !== height) {
          canvas.width = width;
          canvas.height = height;
          gl.viewport(0, 0, width, height);
        }
        gl.useProgram(prog);
        gl.uniform2f(uRes, width, height);
        gl.uniform1f(uTime, time);
        gl.uniform2f(uMouse, mouse.x, mouse.y);
        gl.uniform1f(uScroll, scroll);
        gl.uniform1f(uBoot, boot);
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      },
      destroy() {
        gl.deleteBuffer(buf);
        gl.deleteProgram(prog);
        gl.deleteShader(vs);
        gl.deleteShader(fs);
      },
    };
  }

  window.KrimanBlackHole = { mount };
})();
