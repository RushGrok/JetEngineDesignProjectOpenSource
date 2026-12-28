(function () {
  var canvas = document.getElementById("flow");
  var stage = canvas && canvas.parentElement;
  if (!canvas || !stage) return;
  var ctx = canvas.getContext("2d");
  var particles = [];
  var colors = { air: "#3eb6ff", fuel: "#ffd15a", fire: "#ff6a2c", exh: "#ff5d73" };

  function fit() {
    var dpr = window.devicePixelRatio || 1;
    var w = stage.clientWidth;
    var h = stage.clientHeight;
    if (!w || !h) return false;
    if (canvas.width !== Math.floor(w * dpr) || canvas.height !== Math.floor(h * dpr)) {
      canvas.width = Math.floor(w * dpr);
      canvas.height = Math.floor(h * dpr);
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return true;
  }

  function frame() {
    if (fit()) {
      var w = stage.clientWidth;
      var h = stage.clientHeight;
      ctx.clearRect(0, 0, w, h);
      var speed = w * 0.0038;
      var cy = h * 0.52;
      var half = h * 0.10;
      var burnerX = w * 0.58;
      var nozzleX = w * 0.90;
      if (particles.length < 110) {
        particles.push({ x: w * 0.16, lane: (Math.random() - 0.5) * 1.2, kind: "air" });
        if (Math.random() < 0.28) {
          particles.push({ x: burnerX - 8, lane: -0.85, kind: "fuel" });
          particles.push({ x: burnerX - 8, lane: 0.85, kind: "fuel" });
        }
      }
      particles = particles.filter(function (p) {
        p.x += speed * (p.kind === "fuel" ? 0.45 : 1);
        if (p.x > nozzleX) return false;
        if (p.kind === "fuel" && p.x > burnerX + w * 0.03) p.kind = "fire";
        if ((p.kind === "air" || p.kind === "fire") && p.x > w * 0.72) p.kind = "exh";
        ctx.fillStyle = colors[p.kind];
        ctx.beginPath();
        ctx.arc(p.x, cy + p.lane * half, Math.max(1.6, w * 0.0016), 0, Math.PI * 2);
        ctx.fill();
        return true;
      });
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();
