/* ── உழவன் AI — Main App JS ──────────────────────────────────────────────── */

const API_BASE = "http://127.0.0.1:5000";

// ── Scroll & Nav ──────────────────────────────────────────────────────────────
window.addEventListener("scroll", () => {
  document.querySelector(".nav").classList.toggle("scrolled", window.scrollY > 20);
});

// ── Reveal on scroll ──────────────────────────────────────────────────────────
const observer = new IntersectionObserver(
  (entries) => entries.forEach(e => { if (e.isIntersecting) e.target.classList.add("visible"); }),
  { threshold: 0.12 }
);
document.querySelectorAll(".reveal").forEach(el => observer.observe(el));

// ── Range sliders live display ─────────────────────────────────────────────────
document.querySelectorAll(".form-range").forEach(range => {
  const display = range.nextElementSibling;
  if (display && display.classList.contains("range-val")) {
    display.textContent = range.value;
    range.addEventListener("input", () => {
      display.textContent = range.value;
      const input = document.getElementById(range.dataset.target);
      if (input) input.value = range.value;
    });
  }
});

// ── Sync number inputs → sliders ──────────────────────────────────────────────
document.querySelectorAll(".form-input[type=number]").forEach(inp => {
  const slider = document.querySelector(`.form-range[data-target="${inp.id}"]`);
  if (slider) {
    inp.addEventListener("input", () => {
      slider.value = inp.value;
      const display = slider.nextElementSibling;
      if (display) display.textContent = inp.value;
    });
  }
});

// ── Toast ─────────────────────────────────────────────────────────────────────
function showToast(msg, isError = false) {
  const t = document.getElementById("toast");
  t.textContent = msg;
  t.classList.toggle("error", isError);
  t.classList.add("show");
  setTimeout(() => t.classList.remove("show"), 3500);
}

// ── Profit colour ─────────────────────────────────────────────────────────────
function profitColour(score) {
  if (score >= 75) return "#7AB648";
  if (score >= 50) return "#E8A020";
  return "#C84B2A";
}

// ── Animate number ────────────────────────────────────────────────────────────
function animateVal(el, to, suffix = "", duration = 900) {
  const start = performance.now();
  (function step(now) {
    const p = Math.min((now - start) / duration, 1);
    el.textContent = Math.round(p * to) + suffix;
    if (p < 1) requestAnimationFrame(step);
  })(start);
}

// ── Render Results ────────────────────────────────────────────────────────────
function renderResults(data) {
  const panel = document.getElementById("resultsPanel");
  const best  = data.top_3[0];
  const conf  = Math.round(best.probability * 100);
  const pct   = conf + "%";

  panel.innerHTML = `
    <div class="result-top-crop">
      <div class="result-label">🏆 Top Recommendation</div>
      <div class="result-header">
        <div class="result-emoji">${best.icon}</div>
        <div>
          <div class="result-crop-en">${best.crop.charAt(0).toUpperCase() + best.crop.slice(1)}</div>
          <div class="result-crop-ta tamil">${best.tamil}</div>
        </div>
      </div>

      <div class="result-meta">
        <div class="result-meta-item">
          <div class="meta-key">Category</div>
          <div class="meta-val">${best.category || "—"}</div>
        </div>
        <div class="result-meta-item">
          <div class="meta-key">Duration</div>
          <div class="meta-val">${best.duration}</div>
        </div>
        <div class="result-meta-item">
          <div class="meta-key">Season</div>
          <div class="meta-val">${best.season || "—"}</div>
        </div>
      </div>

      <div class="result-confidence">
        <span class="conf-label">ML Confidence</span>
        <div class="conf-bar"><div class="conf-fill" id="confFill" style="width:0%"></div></div>
        <span class="conf-pct" id="confPct">0%</span>
      </div>

      <div class="profit-bar-wrap">
        <div class="profit-label-row">
          <span class="profit-label">Profitability Score</span>
          <span class="profit-val" id="profitVal">0/100</span>
        </div>
        <div class="profit-track">
          <div class="profit-fill" id="profitFill" style="width:0%; background: ${profitColour(best.profit_score)}"></div>
        </div>
      </div>
    </div>

    <div class="top3-grid">
      ${data.top_3.map((c, i) => `
        <div class="top3-card ${i === 0 ? "rank-1" : ""}">
          <div class="top3-rank">#${i + 1}</div>
          <div class="top3-icon">${c.icon}</div>
          <div class="top3-name">${c.crop.charAt(0).toUpperCase() + c.crop.slice(1)}</div>
          <div class="top3-tamil tamil">${c.tamil}</div>
          <div class="top3-prob">${Math.round(c.probability * 100)}%</div>
        </div>
      `).join("")}
    </div>

    ${data.advisory && data.advisory.length ? `
      <div class="advisory-list">
        ${data.advisory.map(a => `<div class="advisory-item">${a}</div>`).join("")}
      </div>
    ` : ""}

    <div class="insight-box">
      <div class="insight-text">"${data.insight}"</div>
    </div>
  `;

  // Animate bars
  requestAnimationFrame(() => {
    setTimeout(() => {
      const fill = document.getElementById("confFill");
      if (fill) fill.style.width = pct;
      const pctEl = document.getElementById("confPct");
      if (pctEl) animateVal(pctEl, conf, "%");
      const pFill = document.getElementById("profitFill");
      if (pFill) pFill.style.width = best.profit_score + "%";
      const pVal = document.getElementById("profitVal");
      if (pVal) animateVal(pVal, best.profit_score, "/100");
    }, 50);
  });

  panel.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

// ── Predict ───────────────────────────────────────────────────────────────────
async function predict() {
  const btn = document.getElementById("predictBtn");
  const fields = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"];
  const payload = {};

  for (const f of fields) {
    const el = document.getElementById(f);
    if (!el || el.value === "") {
      showToast(`Please fill in: ${f}`, true);
      el?.focus();
      return;
    }
    payload[f] = parseFloat(el.value);
  }

  btn.disabled = true;
  btn.innerHTML = `<div class="spinner"></div> Analyzing…`;

  try {
    const res  = await fetch(`${API_BASE}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Prediction failed");
    renderResults(data);
    showToast("✅ Analysis complete!");
  } catch (err) {
    const panel = document.getElementById("resultsPanel");
    panel.innerHTML = `
      <div class="result-placeholder">
        <div class="result-placeholder-icon">⚠️</div>
        <div class="result-placeholder-text">${err.message}</div>
        <div style="font-size:0.78rem;opacity:0.5;margin-top:8px">Make sure the backend is running on port 5000</div>
      </div>`;
    showToast(err.message, true);
  } finally {
    btn.disabled = false;
    btn.innerHTML = `🔍 Analyze & Recommend`;
  }
}

// ── Reset Form ─────────────────────────────────────────────────────────────────
function resetForm() {
  document.querySelectorAll(".form-input").forEach(i => i.value = "");
  document.getElementById("resultsPanel").innerHTML = `
    <div class="result-placeholder">
      <div class="result-placeholder-icon">🌾</div>
      <div class="result-placeholder-text">Fill in your soil & climate data,<br>then click Analyze</div>
    </div>`;
  showToast("Form cleared");
}

// ── Sample data fill ──────────────────────────────────────────────────────────
function fillSample() {
  const samples = [
    { N:90, P:42, K:43, temperature:20.8, humidity:82, ph:6.5, rainfall:202.9 },
    { N:85, P:58, K:41, temperature:21,   humidity:80, ph:7.0, rainfall:227   },
    { N:20, P:67, K:20, temperature:23,   humidity:82, ph:5.8, rainfall:110   },
    { N:80, P:40, K:40, temperature:30,   humidity:90, ph:6.0, rainfall:280   },
  ];
  const s = samples[Math.floor(Math.random() * samples.length)];
  Object.entries(s).forEach(([k, v]) => {
    const el = document.getElementById(k);
    if (el) {
      el.value = v;
      // sync slider
      const slider = document.querySelector(`.form-range[data-target="${k}"]`);
      if (slider) {
        slider.value = v;
        const disp = slider.nextElementSibling;
        if (disp) disp.textContent = v;
      }
    }
  });
  showToast("📊 Sample data loaded!");
}

// ── Smooth scroll nav ─────────────────────────────────────────────────────────
document.querySelectorAll('a[href^="#"]').forEach(a => {
  a.addEventListener("click", e => {
    const target = document.querySelector(a.getAttribute("href"));
    if (target) { e.preventDefault(); target.scrollIntoView({ behavior: "smooth" }); }
  });
});

// ── Health check on load ──────────────────────────────────────────────────────
window.addEventListener("DOMContentLoaded", async () => {
  try {
    const r = await fetch(`${API_BASE}/health`);
    if (r.ok) {
      const d = await r.json();
      const badge = document.getElementById("apiBadge");
      if (badge) {
        badge.textContent = `✅ ML API Online · ${d.crops} crops · ${d.accuracy}`;
        badge.style.color = "#7AB648";
      }
    }
  } catch {
    const badge = document.getElementById("apiBadge");
    if (badge) {
      badge.textContent = "⚠️ API Offline — run: python backend/app.py";
      badge.style.color = "#C84B2A";
    }
  }
});
