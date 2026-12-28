/**
 * Interactive Moon Landing Simulator (2D planar physics synced to live 3D Vikram lander!)
 * Uses real lunar gravity (1.62 m/s²) and ISRO LPSC engine throttle band (360–800 N per engine).
 * Auto-switches between 2-engine hover mode (720–1600 N) and 4-engine braking mode (1440–3200 N)
 * so students experience why Chandrayaan-3 shuts off two engines for final touchdown!
 */
export class MoonLandingSim {
  constructor(canvas, els, getStrings, onUpdate3D) {
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d');
    this.els = els;
    this.getStrings = getStrings;
    this.onUpdate3D = onUpdate3D;

    this.G = 1.62;
    this.G0 = 9.80665;
    this.ISP = 315.0; // Estimated storable bipropellant Isp (s)
    this.DRY_MASS = 710.0; // kg (simplified dry mass slice for approach)
    this.FUEL_CAP = 120.0; // kg (terminal approach propellant reserve)
    this.PAD_X = 0;
    this.PAD_HALF = 16; // meters

    this.keys = { burn: false, left: false, right: false };
    this.active = false;
    this.running = false;
    this.outcome = 'ready'; // ready | flying | win | crash
    this.reset();
    this._bindEvents();
  }

  reset() {
    this.x = -38;
    this.y = 120; // altitude (m)
    this.vx = 6.5;
    this.vy = -8.5;
    this.tilt = 0; // degrees (+ = tilted right, thrust pushes +x)
    this.fuel = this.FUEL_CAP;
    this.thrust = 0;
    this.activeEngines = 0;
    this.outcome = 'ready';
    this.running = false;
    this.trail = [];
    this.updateUI();
    this.draw();
    this._emit3D();
  }

  start() {
    this.reset();
    this.running = true;
    this.outcome = 'flying';
    this.updateUI();
  }

  setActive(flag) {
    this.active = flag;
    if (!flag) {
      this.running = false;
      this.keys = { burn: false, left: false, right: false };
      [this.els.btnBurn, this.els.btnTiltL, this.els.btnTiltR].forEach((el) => el?.classList?.remove?.('pressed'));
    } else {
      this.draw();
      this._emit3D();
    }
  }

  _bindEvents() {
    const clearSel = () => {
      try { window.getSelection?.()?.removeAllRanges?.(); } catch {}
    };
    const guardStatic = (el) => {
      if (!el) return;
      el.addEventListener('contextmenu', (e) => { e.preventDefault(); return false; });
      el.addEventListener('selectstart', (e) => { e.preventDefault(); return false; });
      el.addEventListener('dragstart', (e) => { e.preventDefault(); return false; });
    };
    const hold = (el, key) => {
      if (!el) return;
      guardStatic(el);
      const activeIds = new Set();
      const sync = () => {
        const down = activeIds.size > 0;
        this.keys[key] = down;
        el.classList.toggle('pressed', down);
      };
      const on = (e) => {
        e.preventDefault();
        clearSel();
        if (e.pointerId !== undefined) {
          activeIds.add(e.pointerId);
          try { el.setPointerCapture(e.pointerId); } catch {}
        } else {
          activeIds.add(-1);
        }
        sync();
      };
      const off = (e) => {
        if (e.pointerId !== undefined) activeIds.delete(e.pointerId);
        else activeIds.clear();
        sync();
      };
      el.addEventListener('pointerdown', on);
      el.addEventListener('pointerup', off);
      el.addEventListener('pointercancel', off);
      el.addEventListener('lostpointercapture', off);
      el.addEventListener('touchstart', (e) => { e.preventDefault(); clearSel(); }, { passive: false });
      el.addEventListener('touchmove', (e) => { e.preventDefault(); }, { passive: false });
    };
    hold(this.els.btnBurn, 'burn');
    hold(this.els.btnTiltL, 'left');
    hold(this.els.btnTiltR, 'right');

    guardStatic(this.els.btnStart);
    this.els.btnStart.addEventListener('touchstart', clearSel, { passive: true });
    this.els.throttle.addEventListener('input', () => {
      this.els.thrLbl.textContent = `${this.els.throttle.value}%`;
    });
    this.els.throttle.addEventListener('pointerup', () => this.els.throttle.blur?.());
    this.els.throttle.addEventListener('change', () => this.els.throttle.blur?.());
    this.els.btnStart.addEventListener('click', () => this.start());

    window.addEventListener('keydown', (e) => {
      if (!this.active) return;
      const ae = document.activeElement;
      const isTextEntry = ae && (ae.tagName === 'TEXTAREA' || (ae.tagName === 'INPUT' && !['range', 'button', 'checkbox', 'radio'].includes((ae.type || '').toLowerCase())));
      if (isTextEntry) return;
      if (['ArrowUp', 'ArrowLeft', 'ArrowRight', ' ', 'Space'].includes(e.key)) {
        e.preventDefault();
      }
      if (e.key === 'w' || e.key === 'W' || e.key === 'ArrowUp' || e.key === ' ') this.keys.burn = true;
      if (e.key === 'a' || e.key === 'A' || e.key === 'ArrowLeft') this.keys.left = true;
      if (e.key === 'd' || e.key === 'D' || e.key === 'ArrowRight') this.keys.right = true;
    });
    window.addEventListener('keyup', (e) => {
      if (e.key === 'w' || e.key === 'W' || e.key === 'ArrowUp' || e.key === ' ') this.keys.burn = false;
      if (e.key === 'a' || e.key === 'A' || e.key === 'ArrowLeft') this.keys.left = false;
      if (e.key === 'd' || e.key === 'D' || e.key === 'ArrowRight') this.keys.right = false;
    });
  }

  _computeThrust() {
    const raw = Number(this.els.throttle.value);
    const pct = Number.isFinite(raw) ? Math.max(0, Math.min(100, raw)) : 0;
    if (!this.keys.burn || this.fuel <= 0 || pct <= 0) {
      return { F: 0, eng: 0 };
    }
    if (pct <= 50) {
      // 2-engine hover mode: 2 × (360..800 N) = 720..1600 N
      const frac = pct / 50;
      return { F: 2 * (360 + frac * 440), eng: 2 };
    }
    // 4-engine braking mode: 4 × (360..800 N) = 1440..3200 N
    const frac = (pct - 50) / 50;
    return { F: 4 * (360 + frac * 440), eng: 4 };
  }

  step(dt) {
    if (!this.active) return;
    const h = Math.max(0, Math.min(Number.isFinite(dt) ? dt : 0, 0.05));
    if (this.running && this.outcome === 'flying') {
      // RCS Tilt (deg/s)
      if (this.keys.left) this.tilt = Math.max(-35, this.tilt - 38 * h);
      if (this.keys.right) this.tilt = Math.min(35, this.tilt + 38 * h);

      const { F, eng } = this._computeThrust();
      this.thrust = F;
      this.activeEngines = eng;

      const mass = this.DRY_MASS + this.fuel;
      const rad = (this.tilt * Math.PI) / 180;
      const ax = (F * Math.sin(rad)) / mass;
      const ay = (F * Math.cos(rad)) / mass - this.G;

      this.vx += ax * h;
      this.vy += ay * h;
      this.x += this.vx * h;
      this.y += this.vy * h;

      if (F > 0) {
        const mdot = F / (this.ISP * this.G0);
        this.fuel = Math.max(0, this.fuel - mdot * h);
        if (this.fuel === 0) {
          this.thrust = 0;
          this.activeEngines = 0;
        }
      }

      if (this.trail.length === 0 || Math.hypot(this.x - this.trail[this.trail.length - 1][0], this.y - this.trail[this.trail.length - 1][1]) > 2.2) {
        this.trail.push([this.x, this.y]);
        if (this.trail.length > 90) this.trail.shift();
      }

      if (this.y <= 0) {
        this.y = 0;
        this.running = false;
        const speed = Math.hypot(this.vx, this.vy);
        const onPad = Math.abs(this.x - this.PAD_X) <= this.PAD_HALF;
        const soft = Math.abs(this.vy) < 3.0 && Math.abs(this.vx) < 1.5 && Math.abs(this.tilt) < 10.5;
        this.outcome = (soft && onPad) ? 'win' : (soft ? 'win_offpad' : 'crash');
        this._lastSpeed = speed;
        this.thrust = 0;
        this.activeEngines = 0;
      }
      this.updateUI();
      this._emit3D();
    }
    this.draw();
  }

  _emit3D() {
    if (this.onUpdate3D) {
      this.onUpdate3D({
        x: this.x, y: this.y, tilt: this.tilt,
        thrustFrac: this.thrust / 3200,
        activeEngines: this.activeEngines,
      });
    }
  }

  updateUI() {
    const S = this.getStrings();
    this.els.alt.textContent = `${this.y.toFixed(1)} m`;
    this.els.vy.textContent = `${this.vy.toFixed(1)} m/s`;
    this.els.vx.textContent = `${this.vx.toFixed(1)} m/s`;
    this.els.fuel.textContent = `${Math.round((this.fuel / this.FUEL_CAP) * 100)}%`;
    this.els.tilt.textContent = `${this.tilt.toFixed(0)}°`;
    this.els.thrust.textContent = this.activeEngines > 0 ? `${Math.round(this.thrust)} N (${this.activeEngines}×)` : '0 N';

    this.els.status.className = 'sim-status';
    if (this.outcome === 'ready') {
      this.els.status.textContent = S.simReady;
    } else if (this.outcome === 'flying') {
      this.els.status.textContent = this.fuel <= 0 ? S.simOutOfFuel : `↓ ${Math.abs(this.vy).toFixed(1)} m/s · ${Math.abs(this.x) <= this.PAD_HALF ? 'OVER PAD ✓' : 'ALIGN PAD'}`;
    } else if (this.outcome === 'win' || this.outcome === 'win_offpad') {
      this.els.status.classList.add('win');
      const v = (this._lastSpeed || 0).toFixed(2);
      this.els.status.textContent = `${S.simWin}${v} m/s)${this.outcome === 'win_offpad' ? ' [off-pad]' : ''}`;
    } else {
      this.els.status.classList.add('crash');
      this.els.status.textContent = `${S.simCrash}${(this._lastSpeed || 0).toFixed(2)} m/s)`;
    }
  }

  draw() {
    const ctx = this.ctx;
    const W = this.canvas.width;
    const H = this.canvas.height;
    ctx.clearRect(0, 0, W, H);

    // Dark lunar sky gradient + stars
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#02060f');
    g.addColorStop(1, '#111827');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);

    ctx.fillStyle = 'rgba(255,255,255,0.65)';
    for (let i = 0; i < 28; i++) {
      ctx.fillRect((i * 73) % W, (i * 41) % (H - 34), (i % 3 === 0) ? 2 : 1, (i % 3 === 0) ? 2 : 1);
    }

    // World -> canvas mapping (X: -75..75 m, Y: 0..135 m)
    const groundY = H - 22;
    const toX = (wx) => W / 2 + wx * (W / 150);
    const toY = (wy) => groundY - wy * ((groundY - 14) / 135);

    // Cratered lunar regolith silhouette
    ctx.fillStyle = '#575e68';
    ctx.beginPath();
    ctx.moveTo(0, H);
    for (let px = 0; px <= W; px += 8) {
      const wx = ((px - W / 2) * 150) / W;
      const bump = Math.abs(wx) <= this.PAD_HALF ? 0 : Math.sin(wx * 0.23) * 4 + Math.cos(wx * 0.11) * 3;
      ctx.lineTo(px, groundY + bump);
    }
    ctx.lineTo(W, H);
    ctx.closePath();
    ctx.fill();

    // Green safe landing pad
    const p0 = toX(-this.PAD_HALF);
    const p1 = toX(this.PAD_HALF);
    ctx.fillStyle = '#10b981';
    ctx.fillRect(p0, groundY - 2, p1 - p0, 4);

    // Trajectory trail
    if (this.trail.length > 1) {
      ctx.strokeStyle = 'rgba(56, 189, 248, 0.55)';
      ctx.lineWidth = 1.5;
      ctx.setLineDash([3, 3]);
      ctx.beginPath();
      this.trail.forEach(([tx, ty], i) => {
        if (i === 0) ctx.moveTo(toX(tx), toY(ty));
        else ctx.lineTo(toX(tx), toY(ty));
      });
      ctx.stroke();
      ctx.setLineDash([]);
    }

    // Draw Vikram miniature icon
    const sx = toX(this.x);
    const sy = toY(this.y);
    ctx.save();
    ctx.translate(sx, sy);
    ctx.rotate((this.tilt * Math.PI) / 180);

    // Engine plume flame
    if (this.thrust > 0) {
      const flen = 8 + (this.thrust / 3200) * 20;
      const fg = ctx.createLinearGradient(0, 0, 0, flen);
      fg.addColorStop(0, '#ffffff');
      fg.addColorStop(0.4, '#38bdf8');
      fg.addColorStop(1, 'rgba(249,115,22,0)');
      ctx.fillStyle = fg;
      ctx.beginPath();
      ctx.moveTo(-6, -2);
      ctx.lineTo(6, -2);
      ctx.lineTo(0, flen);
      ctx.closePath();
      ctx.fill();
    }

    // Legs
    ctx.strokeStyle = '#cbd5e1';
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.moveTo(-6, -6); ctx.lineTo(-10, 0);
    ctx.moveTo(6, -6); ctx.lineTo(10, 0);
    ctx.stroke();
    // Body gold foil
    ctx.fillStyle = '#eab308';
    ctx.fillRect(-7, -16, 14, 10);
    ctx.strokeStyle = '#92400e';
    ctx.lineWidth = 1;
    ctx.strokeRect(-7, -16, 14, 10);
    // Dome
    ctx.fillStyle = '#facc15';
    ctx.beginPath();
    ctx.arc(0, -16, 3.5, Math.PI, 0);
    ctx.fill();
    ctx.restore();
  }
}
