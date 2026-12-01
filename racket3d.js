/* Rackets Academy – 3D-Ansicht für Schläger. Ohne Fremdbibliothek, lädt erst auf Klick.
   Racket3D.mount(el, {mesh:'…json', tex:'…webp'}) -> Promise */
(function () {
  'use strict';
  var VS = 'attribute vec3 aP;attribute vec4 aN;attribute vec2 aU;uniform mat4 uM;uniform mat4 uPV;varying vec3 vN;varying vec3 vW;varying vec2 vU;varying float vS;' +
    'void main(){vec4 w=uM*vec4(aP,1.);vW=w.xyz;vN=mat3(uM)*aN.xyz;vU=aU;vS=aN.w;gl_Position=uPV*w;}';
  var FS = 'precision mediump float;uniform sampler2D uT;uniform vec3 uEye;varying vec3 vN;varying vec3 vW;varying vec2 vU;varying float vS;' +
    'void main(){vec3 N=normalize(vN);vec3 V=normalize(uEye-vW);vec3 c=texture2D(uT,vU).rgb*vS;' +
    'vec3 L1=normalize(vec3(.45,.7,.9));vec3 L2=normalize(vec3(-.7,.15,.6));' +
    'float d=.5+.5*max(dot(N,L1),0.)+.22*max(dot(N,L2),0.);' +
    'float e=1.-vS;float sp=pow(max(dot(N,normalize(L1+V)),0.),48.)*(.1+e*2.2)+pow(max(dot(N,normalize(L2+V)),0.),24.)*e*.9;' +
    'float rim=pow(1.-max(dot(N,V),0.),3.)*.12;' +
    'gl_FragColor=vec4(c*d+vec3(sp+rim),1.);}';

  function b64(s, T) {
    var bin = atob(s), n = bin.length, buf = new Uint8Array(n);
    for (var i = 0; i < n; i++) buf[i] = bin.charCodeAt(i);
    return new T(buf.buffer);
  }
  function mul(a, b) { var o = new Float32Array(16); for (var c = 0; c < 4; c++) for (var r = 0; r < 4; r++) { var s = 0; for (var k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k]; o[c * 4 + r] = s; } return o; }
  function persp(fov, asp, n, f) { var t = 1 / Math.tan(fov / 2), o = new Float32Array(16); o[0] = t / asp; o[5] = t; o[10] = (f + n) / (n - f); o[11] = -1; o[14] = 2 * f * n / (n - f); return o; }
  function rot(yaw, pitch) {
    var cy = Math.cos(yaw), sy = Math.sin(yaw), cx = Math.cos(pitch), sx = Math.sin(pitch);
    // Rx(pitch) * Ry(yaw), spaltenweise
    return new Float32Array([cy, sx * sy, -cx * sy, 0, 0, cx, sx, 0, sy, -sx * cy, cx * cy, 0, 0, 0, 0, 1]);
  }
  function loadImg(src) { return new Promise(function (ok, no) { var i = new Image(); i.onload = function () { ok(i); }; i.onerror = no; i.src = src; }); }

  function mount(el, opt) {
    var cv = el.querySelector('canvas') || el.appendChild(document.createElement('canvas'));
    var gl = cv.getContext('webgl', { antialias: true, alpha: true, premultipliedAlpha: false });
    if (!gl) return Promise.reject(new Error('no webgl'));
    return Promise.all([fetch(opt.mesh).then(function (r) { return r.json(); }), loadImg(opt.tex)]).then(function (res) {
      var m = res[0], img = res[1];
      function sh(t, s) { var o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; }
      var pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); gl.useProgram(pr);
      function attr(name, data, size, type, norm) {
        var b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
        var l = gl.getAttribLocation(pr, name); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, size, type, norm, 0, 0);
      }
      attr('aP', b64(m.p, Int16Array), 3, gl.SHORT, true);
      attr('aN', b64(m.q, Int8Array), 4, gl.BYTE, true);
      attr('aU', b64(m.u, Uint16Array), 2, gl.UNSIGNED_SHORT, true);
      var ib = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, b64(m.i, Uint16Array), gl.STATIC_DRAW);
      var tx = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tx);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img); gl.generateMipmap(gl.TEXTURE_2D);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
      var an = gl.getExtension('EXT_texture_filter_anisotropic'); if (an) gl.texParameterf(gl.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT, 8);
      gl.enable(gl.DEPTH_TEST); gl.enable(gl.CULL_FACE); gl.clearColor(0, 0, 0, 0);
      var uM = gl.getUniformLocation(pr, 'uM'), uPV = gl.getUniformLocation(pr, 'uPV'), uEye = gl.getUniformLocation(pr, 'uEye');

      var st = { yaw: -0.6, pitch: 0.08, vy: 0, zoom: 1, zt: 1, auto: !(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches), raf: 0, t0: 0 };
      function size() {
        var r = cv.getBoundingClientRect(), d = Math.min(window.devicePixelRatio || 1, 2), w = Math.max(2, Math.round(r.width * d)), h = Math.max(2, Math.round(r.height * d));
        if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
        gl.viewport(0, 0, w, h); return w / h;
      }
      function draw() {
        var asp = size(), dist = 4.9 / st.zoom, fov = 0.42;
        if (asp < 1) dist /= asp;                                  // schmale Fläche: nichts abschneiden
        var pv = persp(fov, asp, 0.5, 30); pv[14] += 0; var view = new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, -dist, 1]);
        gl.uniformMatrix4fv(uPV, false, mul(pv, view)); gl.uniformMatrix4fv(uM, false, rot(st.yaw, st.pitch)); gl.uniform3f(uEye, 0, 0, dist);
        gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.drawElements(gl.TRIANGLES, m.t * 3, gl.UNSIGNED_SHORT, 0);
      }
      function tick(t) {
        st.raf = 0; var dt = Math.min(50, t - (st.t0 || t)); st.t0 = t; var go = false;
        if (st.auto) { st.yaw += dt * 0.0006; go = true; }
        else if (!drag && Math.abs(st.vy) > 0.00005) { st.yaw += st.vy * dt; st.vy *= Math.pow(0.994, dt); go = true; }
        if (Math.abs(st.zt - st.zoom) > 0.002) { st.zoom += (st.zt - st.zoom) * Math.min(1, dt * 0.012); go = true; }
        draw(); if (go) kick();
      }
      function kick() { if (!st.raf && !el.hidden) st.raf = requestAnimationFrame(tick); }

      var drag = null, pts = {}, pinch = 0;
      cv.addEventListener('pointerdown', function (e) {
        pts[e.pointerId] = e; st.auto = false; el.classList.add('r3d-used');
        var ids = Object.keys(pts);
        if (ids.length === 2) { pinch = Math.hypot(pts[ids[0]].clientX - pts[ids[1]].clientX, pts[ids[0]].clientY - pts[ids[1]].clientY) / st.zt; drag = null; }
        else { drag = { x: e.clientX, y: e.clientY, t: e.timeStamp }; st.vy = 0; }
        try { cv.setPointerCapture(e.pointerId); } catch (x) {}
      });
      cv.addEventListener('pointermove', function (e) {
        if (!pts[e.pointerId]) return; pts[e.pointerId] = e; var ids = Object.keys(pts);
        if (ids.length === 2 && pinch) { st.zt = Math.max(1, Math.min(2.4, Math.hypot(pts[ids[0]].clientX - pts[ids[1]].clientX, pts[ids[0]].clientY - pts[ids[1]].clientY) / pinch)); kick(); return; }
        if (!drag) return;
        var w = cv.clientWidth || 300, dx = (e.clientX - drag.x) / w * 4.2, dy = (e.clientY - drag.y) / w * 2.2, dt = Math.max(1, e.timeStamp - drag.t);
        st.yaw += dx; st.pitch = Math.max(-0.55, Math.min(0.55, st.pitch + dy)); st.vy = st.vy * 0.5 + (dx / dt) * 0.5;
        drag = { x: e.clientX, y: e.clientY, t: e.timeStamp }; st.t0 = 0; kick();
      });
      function up(e) { delete pts[e.pointerId]; pinch = 0; drag = null; st.t0 = 0; kick(); }
      cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
      cv.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { st.auto = false; st.yaw += e.key === 'ArrowLeft' ? -0.25 : 0.25; kick(); e.preventDefault(); }
      });
      window.addEventListener('resize', kick);
      var api = {
        show: function () { st.t0 = 0; kick(); },
        zoom: function () { st.auto = false; st.zt = st.zt > 1.3 ? 1 : 1.9; kick(); return st.zt > 1.3; },
        set: function (yaw, pitch, zoom) { st.auto = false; st.vy = 0; st.yaw = yaw; st.pitch = pitch || 0; if (zoom) st.zoom = st.zt = zoom; draw(); }
      };
      kick(); return api;
    });
  }
  window.Racket3D = { mount: mount };
})();
