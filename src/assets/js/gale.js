/* The gale: wind arcs turning around a still centre. No dependencies. */
(function () {
  "use strict";
  var canvas = document.getElementById("gale");
  if (!canvas || !canvas.getContext) return;
  var ctx = canvas.getContext("2d");
  var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var PAPER = "243,239,230";
  var GALE = "142,197,232";
  var arcs = [];
  var size = 0;
  var dpr = 1;
  var raf = 0;
  var last = 0;
  var visible = true;

  // Deterministic pseudo-random numbers, so the still frame always looks the same.
  var seed = 7;
  function rnd() {
    seed = (seed * 16807) % 2147483647;
    return (seed - 1) / 2147483646;
  }

  function make() {
    arcs = [];
    seed = 7;
    for (var i = 0; i < 110; i++) {
      var t = Math.pow(rnd(), 1.35);            // more arcs near the eye wall
      arcs.push({
        r: 0.2 + t * 0.8,                       // radius, as a share of the half size
        a: rnd() * Math.PI * 2,                 // angle
        len: 0.25 + rnd() * 1.1,                // arc length in radians
        w: rnd() < 0.18 ? 1.6 : 1,              // line width
        blue: rnd() < 0.14,
        o: 0.25 + rnd() * 0.75                  // base opacity
      });
    }
  }

  function resize() {
    var box = canvas.getBoundingClientRect();
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    size = box.width;
    canvas.width = Math.round(size * dpr);
    canvas.height = Math.round(size * dpr);
    draw(0);
  }

  function draw(dt) {
    var half = size / 2;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, size, size);
    ctx.lineCap = "round";
    for (var i = 0; i < arcs.length; i++) {
      var p = arcs[i];
      // Faster near the centre, slower at the edge, like a real vortex.
      p.a -= dt * 0.00011 / Math.pow(p.r, 1.5);
      var fade = Math.pow(1 - (p.r - 0.2) / 0.8, 1.6);
      var alpha = (0.08 + 0.62 * fade) * p.o;
      ctx.beginPath();
      ctx.arc(half, half, p.r * half, p.a, p.a + p.len * (0.35 + 0.65 * fade));
      ctx.strokeStyle = "rgba(" + (p.blue ? GALE : PAPER) + "," + alpha.toFixed(3) + ")";
      ctx.lineWidth = p.w;
      ctx.stroke();
    }
  }

  function frame(now) {
    var dt = Math.min(now - (last || now), 50);
    last = now;
    draw(dt);
    raf = visible ? requestAnimationFrame(frame) : 0;
  }

  function start() {
    if (still || raf) return;
    last = 0;
    raf = requestAnimationFrame(frame);
  }

  make();
  resize();
  window.addEventListener("resize", resize);
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (entries) {
      visible = entries[0].isIntersecting && !document.hidden;
      if (visible) start();
    }).observe(canvas);
  }
  document.addEventListener("visibilitychange", function () {
    visible = !document.hidden;
    if (visible) start();
  });
  start();
})();
