(() => {
  const canvas = document.getElementById('scene');
  const ctx = canvas.getContext('2d');
  let W = canvas.width = innerWidth;
  let H = canvas.height = innerHeight;

  window.addEventListener('resize', () => {
    W = canvas.width = innerWidth;
    H = canvas.height = innerHeight;
  });

  // utility
  const rand = (a, b) => Math.random() * (b - a) + a;
  const TAU = Math.PI * 2;

  // Rangoli drawing
  function drawPetal(cx, cy, a, b, rot, color) {
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(rot);
    ctx.beginPath();
    ctx.moveTo(0, 0);
    for (let t = -Math.PI / 2; t <= Math.PI / 2; t += Math.PI / 24) {
      const x = a * Math.cos(t);
      const y = b * Math.sin(t);
      ctx.lineTo(x, y);
    }
    for (let t = Math.PI / 2; t >= -Math.PI / 2; t -= Math.PI / 24) {
      const x = -a * Math.cos(t) * 0.3;
      const y = b * Math.sin(t) * 0.8;
      ctx.lineTo(x, y);
    }
    ctx.closePath();
    ctx.fillStyle = color;
    ctx.fill();
    ctx.restore();
  }

  function drawRangoli(cx, cy, maxR, layers) {
    const palette = ['#FF6B6B', '#FF9F1C', '#FFD93D', '#6BCB77', '#4D96FF', '#845EC2', '#FF9671'];
    for (let i = 0; i < layers; i++) {
      const r = maxR * (i + 1) / layers;
      const petalCount = 8 + i * 2;
      const a = r * 0.7;
      const b = r * 0.25;
      const color = palette[i % palette.length];
      for (let p = 0; p < petalCount; p++) {
        const theta = TAU * p / petalCount;
        const px = cx + r * 0.35 * Math.cos(theta);
        const py = cy + r * 0.35 * Math.sin(theta);
        drawPetal(px, py, a / (1 + i * 0.12), b / (1 + i * 0.08), theta, color);
      }
      // decorative dots
      for (let p = 0; p < petalCount * 2; p++) {
        const theta = TAU * p / (petalCount * 2);
        const dx = cx + r * 0.9 * Math.cos(theta);
        const dy = cy + r * 0.9 * Math.sin(theta);
        ctx.beginPath();
        ctx.fillStyle = shadeColor(color, -10 - i * 4);
        ctx.arc(dx, dy, 4, 0, TAU);
        ctx.fill();
      }
    }
    // center glow
    const grads = [ [0, '#FFF4B2'], [0.5, '#FFD966'], [1, '#FFB84D'] ];
    for (let i = grads.length - 1; i >= 0; i--) {
      ctx.beginPath();
      ctx.fillStyle = grads[i][1];
      ctx.globalAlpha = 0.9 - i * 0.25;
      ctx.arc(cx, cy, 30 + i * 18, 0, TAU);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
  }

  // simple color shade helper
  function shadeColor(hex, percent) {
    const f = parseInt(hex.slice(1), 16),
      t = percent < 0 ? 0 : 255,
      p = Math.abs(percent) / 100,
      R = f >> 16,
      G = f >> 8 & 0x00FF,
      B = f & 0x0000FF;
    const newR = Math.round((t - R) * p) + R;
    const newG = Math.round((t - G) * p) + G;
    const newB = Math.round((t - B) * p) + B;
    return `rgb(${newR},${newG},${newB})`;
  }

  // Fireworks
  class Particle {
    constructor(x, y, vx, vy, color, life, size) {
      this.x = x; this.y = y; this.vx = vx; this.vy = vy; this.color = color; this.life = life; this.size = size; this.trail = [];
    }
    update() {
      this.vy += 0.12;
      this.x += this.vx; this.y += this.vy; this.life -= 1;
      this.trail.unshift([this.x, this.y]);
      if (this.trail.length > 6) this.trail.pop();
    }
    draw() {
      for (let i = 0; i < this.trail.length - 1; i++) {
        const a = 1 - i / this.trail.length;
        ctx.strokeStyle = this.color;
        ctx.globalAlpha = a * 0.6;
        ctx.lineWidth = (this.size * (1 - i / this.trail.length));
        ctx.beginPath();
        ctx.moveTo(this.trail[i][0], this.trail[i][1]);
        ctx.lineTo(this.trail[i+1][0], this.trail[i+1][1]);
        ctx.stroke();
      }
      ctx.globalAlpha = Math.max(0, this.life / 100);
      ctx.fillStyle = this.color;
      ctx.beginPath();
      ctx.arc(this.x, this.y, Math.max(1, this.size * (this.life/100)), 0, TAU);
      ctx.fill();
      ctx.globalAlpha = 1;
    }
  }

  class Rocket {
    constructor() {
      this.x = rand(60, W - 60);
      this.y = H + 20;
      this.vy = rand(-9, -6);
      this.vx = rand(-1, 1);
      this.color = ['#FFFFFF','#FFD700','#FFA500'][Math.floor(rand(0,3))];
      this.exploded = false;
    }
    update(system) {
      if (this.exploded) return false;
      this.vy += 0.06; this.x += this.vx; this.y += this.vy;
      // spark
      ctx.strokeStyle = '#FFA07A'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(this.x,this.y+2); ctx.lineTo(this.x,this.y+8); ctx.stroke();
      if (this.vy > -2 || this.y < H * 0.35) {
        this.exploded = true; system.explode(this.x, this.y);
        return false;
      }
      return true;
    }
  }

  class FireworkSystem {
    constructor() { this.rockets = []; this.particles = []; }
    launch() { this.rockets.push(new Rocket()); }
    explode(x,y) {
      const colors = ['#FF3E96', '#FFD700', '#FF6B6B', '#7CFC00', '#00BFFF', '#BA55D3', '#FFFFFF'];
      const count = Math.floor(rand(60,120));
      for (let i = 0; i < count; i++) {
        const angle = rand(0, TAU);
        const speed = rand(1.5,6.5);
        const vx = Math.cos(angle) * speed;
        const vy = Math.sin(angle) * speed;
        const color = colors[Math.floor(rand(0,colors.length))];
        const size = rand(1.5,3.5);
        const life = Math.floor(rand(40,110));
        this.particles.push(new Particle(x,y,vx,vy,color,life,size));
      }
    }
    update() {
      this.rockets = this.rockets.filter(r => r.update(this));
      for (let p of this.particles) p.update();
      this.particles = this.particles.filter(p => p.life > 0 && p.x >= 0 && p.x <= W && p.y >= 0 && p.y <= H);
    }
    draw() { for (let p of this.particles) p.draw(); }
  }

  const system = new FireworkSystem();
  let frame = 0;

  function loop() {
    frame++;
    ctx.clearRect(0,0,W,H);
    // draw sky faint gradient
    const g = ctx.createLinearGradient(0,0,0,H);
    g.addColorStop(0,'#020202'); g.addColorStop(1,'#000000');
    ctx.fillStyle = g; ctx.fillRect(0,0,W,H);

    // background stars
    for (let i = 0; i < 120; i++) {
      const sx = (i * 57) % W; const sy = (i * 97) % (H/2);
      ctx.fillStyle = `rgba(255,255,255,${0.15 * ((i%7)/7+0.2)})`;
      ctx.fillRect(sx, sy, 1, 1);
    }

    // rangoli
    drawRangoli(W/2, H/2 + 40, Math.min(360, Math.min(W,H)/3), 7);

    // center text (drawn by DOM element on top)

    // fireworks control
    if (frame % 18 === 0 && Math.random() < 0.9) system.launch();
    if (Math.random() < 0.02) system.explode(rand(100,W-100), rand(80,H/2));
    system.update();
    system.draw();

    requestAnimationFrame(loop);
  }

  loop();
})();
