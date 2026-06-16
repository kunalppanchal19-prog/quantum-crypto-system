import { useState, useCallback, useEffect } from "react";
import axios from "axios";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Cell,
  ResponsiveContainer,
  Tooltip,
} from "recharts";
import BlochSphere from "./BlochSphere";
import CountUp from "./CountUp";
import QuantumLoader from "./QuantumLoader";
import "./App.css";

/* Shared dark-theme palette for recharts (kept in sync with index.css tokens). */
const CHART_PURPLE = "#a855f7";
const CHART_CYAN = "#22d3ee";
const CHART_AXIS = "#8089ad";
// Dark tooltip styling reused by every recharts chart.
const TOOLTIP_STYLE = {
  background: "rgba(11, 13, 24, 0.95)",
  border: "1px solid rgba(120, 130, 200, 0.3)",
  borderRadius: 10,
  color: "#f4f6ff",
  fontSize: 13,
};

// Backend API base URL. Reads VITE_API_URL from the environment (set in
// frontend/.env for local dev, or in the Vercel dashboard for production) and
// falls back to localhost so development works out of the box.
const API_BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

// Pre-configured axios instance pointing at the FastAPI quantum backend.
const api = axios.create({
  baseURL: API_BASE,
  timeout: 60000, // quantum simulations can take a moment
});

// Friendly message shown whenever a request fails for any reason.
const SERVER_ERROR = "Could not reach the quantum server. Is it running on :8000?";

// Format a Date as a zero-padded HH:MM:SS string for the activity log.
function formatTime(date) {
  return date.toLocaleTimeString("en-GB", {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hour12: false,
  });
}

export default function App() {
  // Activity History feed. Each entry is { id, time, algorithm, summary, accent }
  // with newest entries kept at the FRONT of the array (so they render on top).
  const [history, setHistory] = useState([]);

  // Shared logger handed to every card. A card calls this from its success
  // handler with the algorithm name, a short result summary and an accent
  // ("purple" | "cyan") used to colour-code the badge. Wrapped in useCallback
  // so the function identity stays stable across re-renders.
  const logActivity = useCallback((algorithm, summary, accent = "purple") => {
    setHistory((prev) => [
      {
        id: Date.now() + Math.random(), // unique key, even for rapid-fire runs
        time: formatTime(new Date()),
        algorithm,
        summary,
        accent,
      },
      ...prev, // newest first
    ]);
  }, []);

  // Empty the activity log.
  const clearHistory = useCallback(() => setHistory([]), []);

  return (
    <div className="app">
      {/* Decorative quantum backdrop */}
      <div className="bg-grid" />
      <div className="bg-glow" />

      <header className="header">
        <div className="logo-badge">⚛</div>
        <h1>Quantum Computing &amp; Cryptography Breaking System</h1>
        <p className="subtitle">Capstone Project — B.Tech CSE</p>
      </header>

      {/* The `index` on each card drives the staggered entrance animation
          (see `--card-index` usage in App.css) so they fade in one after another.
          Every card receives `logActivity` and calls it once a run succeeds. */}
      <main className="grid">
        <ShorCard index={0} logActivity={logActivity} />
        <BB84Card index={1} logActivity={logActivity} />
        <GroverCard index={2} logActivity={logActivity} />
        <HadamardCard index={3} logActivity={logActivity} />
        <CircuitCard index={4} logActivity={logActivity} />
        <RaceCard index={5} logActivity={logActivity} />
        <DeutschJozsaCard index={6} logActivity={logActivity} />
        <TeleportCard index={7} logActivity={logActivity} />
        <QFTCard index={8} logActivity={logActivity} />
        <RSAAttackCard index={9} logActivity={logActivity} />
      </main>

      {/* Full-width Activity History panel, sits below the card grid. */}
      <ActivityHistory history={history} onClear={clearHistory} />

      <footer className="footer">
        <span className="status-dot" />
        Backend&nbsp;·&nbsp;<code>{API_BASE}</code>
      </footer>
    </div>
  );
}

/* ============================================================
   Activity History — full-width feed of every algorithm run
   ============================================================ */
function ActivityHistory({ history, onClear }) {
  return (
    <section className="history-panel">
      <div className="history-head">
        <div className="history-title">
          <span className="history-icon">📜</span>
          <div>
            <h2>Activity History</h2>
            <p className="card-tag">A live feed of every algorithm you run</p>
          </div>
        </div>

        {/* Clear button is disabled when there's nothing to clear. */}
        <button
          type="button"
          className="btn btn-ghost history-clear"
          onClick={onClear}
          disabled={history.length === 0}
        >
          Clear History
        </button>
      </div>

      {history.length === 0 ? (
        // Placeholder shown before any algorithm has been run.
        <p className="history-empty">
          No activity yet. Run an algorithm to see history here.
        </p>
      ) : (
        // Scrollable list, newest entries at the top.
        <ul className="history-list">
          {history.map((entry) => (
            <li key={entry.id} className="history-item">
              <span className="history-time">{entry.time}</span>
              <span className={`history-badge badge-${entry.accent}`}>
                {entry.algorithm}
              </span>
              <span className="history-summary">{entry.summary}</span>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

/* ============================================================
   Small reusable presentational helpers
   ============================================================ */

// A single dashboard card with an icon, title and tagline header.
// `index` is exposed to CSS as the custom property `--card-index`, which the
// entrance keyframes use to stagger each card's fade-in/slide-up on load.
function Card({ icon, title, tag, accent, index = 0, children }) {
  return (
    <section className={`card accent-${accent}`} style={{ "--card-index": index }}>
      <div className="card-head">
        <span className="card-icon">{icon}</span>
        <div>
          <h2>{title}</h2>
          <p className="card-tag">{tag}</p>
        </div>
      </div>
      <div className="card-body">{children}</div>
    </section>
  );
}

// Red inline error banner used by every card.
function ErrorMsg({ children }) {
  if (!children) return null;
  return <div className="error-msg">⚠ {children}</div>;
}

// The action button shared by every card. While `loading`, it swaps its label
// for a small QuantumLoader + "Running…", gains a pulsing glow (.btn-loading),
// and shows a "Computing on quantum simulator…" note beneath it.
function RunButton({ loading, onClick, children, disabled = false }) {
  return (
    <>
      <button
        className={`btn ${loading ? "btn-loading" : ""}`}
        onClick={onClick}
        disabled={loading || disabled}
      >
        {loading ? (
          <span className="btn-loading-inner">
            <QuantumLoader size={20} />
            <span>Running…</span>
          </span>
        ) : (
          children
        )}
      </button>

      {loading && (
        <p className="computing-note">Computing on quantum simulator…</p>
      )}
    </>
  );
}

// BB84 error-rate gauge: a horizontal bar that fills with the error rate.
// Green/secure below the 15% threshold, red/breached at or above it, with a
// fixed marker line drawn at exactly 15%.
const BB84_THRESHOLD = 15;
function ErrorGauge({ value }) {
  const pct = Math.min(Math.max(value, 0), 100); // clamp the fill to 0–100%
  const high = value >= BB84_THRESHOLD; // ≥15% → likely eavesdropper
  return (
    <div className="gauge">
      <div className="gauge-head">
        <span className="gauge-title">Error rate gauge</span>
        <span className={`gauge-val ${high ? "danger" : "safe"}`}>
          {value.toFixed(1)}%
        </span>
      </div>
      <div className="gauge-track">
        {/* Fill width tracks the error rate; class flips colour at the threshold. */}
        <div
          className={`gauge-fill ${high ? "high" : "low"}`}
          style={{ width: `${pct}%` }}
        />
        {/* Fixed dashed marker at the 15% security threshold. */}
        <div className="gauge-threshold" style={{ left: `${BB84_THRESHOLD}%` }}>
          <span className="gauge-threshold-label">{BB84_THRESHOLD}%</span>
        </div>
      </div>
    </div>
  );
}

// RSA factor breakdown: the two recovered primes shown as glowing circles
// joined by a × sign — a clean visual of "p × q".
function FactorViz({ factor1, factor2 }) {
  return (
    <div className="factor-viz">
      <span className="factor-badge">{factor1}</span>
      <span className="factor-op">×</span>
      <span className="factor-badge">{factor2}</span>
    </div>
  );
}

/* ============================================================
   CARD 1 — RSA Breaker (Shor's Algorithm)
   ============================================================ */
// Fallback demo semi-primes shown as "Try these" chips when the
// /shor-suggestions endpoint can't be reached. Each grows in digit count so
// the card can show off increasingly large factorizations.
const SHOR_FALLBACK_SUGGESTIONS = [15, 143, 9991, 99973, 999919];

function ShorCard({ index, logActivity }) {
  const [number, setNumber] = useState(15);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  // "Try these" demo numbers — starts with the fallback list, then gets
  // replaced by the backend's suggestions once they load.
  const [suggestions, setSuggestions] = useState(SHOR_FALLBACK_SUGGESTIONS);

  // Fetch good demo semi-primes once when the card mounts. The endpoint returns
  // a list of suggestions (possibly objects with factorizations), so we
  // normalise everything down to plain numbers. If it fails we silently keep
  // the hardcoded fallback list.
  useEffect(() => {
    let cancelled = false;
    api
      .get("/shor-suggestions")
      .then(({ data }) => {
        const list = Array.isArray(data) ? data : data?.suggestions || [];
        const numbers = list
          .map((item) => (typeof item === "object" ? item.number : item))
          .filter((n) => Number.isFinite(Number(n)))
          .map(Number);
        if (!cancelled && numbers.length) setSuggestions(numbers);
      })
      .catch(() => {
        /* keep the fallback suggestions */
      });
    return () => {
      cancelled = true; // avoid setting state after unmount
    };
  }, []);

  const run = async () => {
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const { data } = await api.get(`/shor/${number}`);
      setResult(data);
      // Log either the break or the "it was prime" outcome.
      if (data.success) {
        logActivity(
          "RSA Breaker",
          `Broke RSA: ${data.number} = ${data.factor1} × ${data.factor2}`,
          "purple"
        );
      } else if (data.is_prime) {
        logActivity("RSA Breaker", `${data.number} is prime — nothing to break`, "purple");
      }
    } catch {
      setError(SERVER_ERROR);
    } finally {
      setLoading(false);
    }
  };

  // Clicking a suggestion chip just fills the input (and clears any old result).
  const pickSuggestion = (n) => {
    setNumber(n);
    setResult(null);
    setError("");
  };

  return (
    <Card icon="🔓" title="RSA Breaker" tag="Shor's Algorithm" accent="purple" index={index}>
      <label className="field">
        <span>Number to factor</span>
        <input
          type="number"
          min="2"
          value={number}
          onChange={(e) => setNumber(e.target.value)}
        />
      </label>

      {/* "Try these" demo chips — click to load a good example number. */}
      <div className="suggest-row">
        <span className="suggest-label">Try these:</span>
        {suggestions.map((n) => (
          <button
            key={n}
            type="button"
            className="suggest-chip"
            onClick={() => pickSuggestion(n)}
            disabled={loading}
          >
            {n}
          </button>
        ))}
      </div>

      <RunButton loading={loading} onClick={run}>
        Break RSA
      </RunButton>

      <ErrorMsg>{error}</ErrorMsg>

      {/* Three outcomes from the new response: a successful break, a prime
          (informative, not an error), or any other unsuccessful message. */}
      {result && result.success && (
        <div className="result">
          <p className="result-label">Factorization found</p>
          <p className="equation eq-scale">
            <span className="num">{result.number}</span>
            <span className="op"> = </span>
            <span className="prime">{result.factor1}</span>
            <span className="op"> × </span>
            <span className="prime">{result.factor2}</span>
          </p>

          {/* Glowing-circle visual of the two recovered prime factors. */}
          <FactorViz factor1={result.factor1} factor2={result.factor2} />

          <p className="hint">Secret primes recovered — RSA broken.</p>
        </div>
      )}

      {result && !result.success && result.is_prime && (
        <div className="result">
          {/* Prime number: nothing to factor — shown as friendly info, not an error. */}
          <div className="info-banner">
            🔒 {result.number} is prime — it has no smaller prime factors to break!
          </div>
          <p className="hint">{result.message}</p>
        </div>
      )}

      {result && !result.success && !result.is_prime && (
        <div className="result">
          {/* Any other unsuccessful outcome — fall back to the backend message. */}
          <div className="info-banner">{result.message || "Could not factor this number."}</div>
        </div>
      )}
    </Card>
  );
}

/* ============================================================
   CARD 2 — Quantum Security (BB84)
   ============================================================ */
function BB84Card({ index, logActivity }) {
  const [qubits, setQubits] = useState(50);
  const [eve, setEve] = useState(false);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const run = async () => {
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const { data } = await api.get(`/bb84/${qubits}/${eve ? "true" : "false"}`);
      setResult(data);
      // Same "non-secure status = breach" rule used by the result view below.
      const wasBreached = /eve|detect|insecure|compromis/i.test(data.status || "");
      // Log: "BB84 with 50 qubits: Eve detected (17.9% error)" or "...: Channel secure"
      logActivity(
        "BB84 Protocol",
        `BB84 with ${qubits} qubits: ${
          wasBreached
            ? `Eve detected (${Number(data.error_rate_percent).toFixed(1)}% error)`
            : "Channel secure"
        }`,
        "cyan"
      );
    } catch {
      setError(SERVER_ERROR);
    } finally {
      setLoading(false);
    }
  };

  // The backend reports a status string; treat anything non-secure as a breach.
  const breached =
    result && /eve|detect|insecure|compromis/i.test(result.status || "");

  return (
    <Card icon="🛡️" title="Quantum Security" tag="BB84 Protocol" accent="cyan" index={index}>
      <label className="field">
        <span>Number of qubits</span>
        <input
          type="number"
          min="1"
          value={qubits}
          onChange={(e) => setQubits(e.target.value)}
        />
      </label>

      <label className="checkbox">
        <input
          type="checkbox"
          checked={eve}
          onChange={(e) => setEve(e.target.checked)}
        />
        <span>Enable Eavesdropper (Eve)</span>
      </label>

      <RunButton loading={loading} onClick={run}>
        Run Protocol
      </RunButton>

      <ErrorMsg>{error}</ErrorMsg>

      {result && (
        <div className="result">
          <div className="stat-row">
            <span className="stat-key">Sifted key length</span>
            <span className="stat-val">
              {/* count up an integer → no decimals */}
              <CountUp value={Number(result.sifted_key_length)} decimals={0} />
            </span>
          </div>
          <div className="stat-row">
            <span className="stat-key">Error rate</span>
            <span className="stat-val">
              <CountUp value={Number(result.error_rate_percent)} suffix="%" />
            </span>
          </div>

          {/* Visual error-rate gauge below the text results. */}
          <ErrorGauge value={Number(result.error_rate_percent)} />

          <div className={`status-banner ${breached ? "danger" : "safe"}`}>
            {breached ? "🚨 EVE DETECTED!" : "🔒 Channel secure"}
            <span className="status-sub">{result.status}</span>
          </div>
        </div>
      )}
    </Card>
  );
}

/* ============================================================
   CARD 3 — Quantum Search (Grover's Algorithm)
   ============================================================ */
function GroverCard({ index, logActivity }) {
  const [size, setSize] = useState(8);
  const [secret, setSecret] = useState(5);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const run = async () => {
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const { data } = await api.get(`/grover/${size}/${secret}`);
      setResult(data);
      // Log: "Grover search: found index 5 (94.5%)"
      logActivity(
        "Grover Search",
        `Grover search: found index ${data.found_index} (${(
          data.secret_probability * 100
        ).toFixed(1)}%)`,
        "purple"
      );
    } catch {
      setError(SERVER_ERROR);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card icon="🔎" title="Quantum Search" tag="Grover's Algorithm" accent="purple" index={index}>
      <div className="field-row">
        <label className="field">
          <span>List size</span>
          <input
            type="number"
            min="2"
            value={size}
            onChange={(e) => setSize(e.target.value)}
          />
        </label>
        <label className="field">
          <span>Secret index</span>
          <input
            type="number"
            min="0"
            value={secret}
            onChange={(e) => setSecret(e.target.value)}
          />
        </label>
      </div>

      <RunButton loading={loading} onClick={run}>
        Search
      </RunButton>

      <ErrorMsg>{error}</ErrorMsg>

      {result && (
        <div className="result">
          <div className="stat-row">
            <span className="stat-key">Found index</span>
            <span className="stat-val">
              <CountUp value={Number(result.found_index)} decimals={0} />
            </span>
          </div>
          <div className="stat-row">
            <span className="stat-key">Probability</span>
            <span className="stat-val">
              <CountUp value={result.secret_probability * 100} suffix="%" />
            </span>
          </div>
          <div className="stat-row">
            <span className="stat-key">Iterations</span>
            <span className="stat-val">
              <CountUp value={Number(result.iterations)} decimals={0} />
            </span>
          </div>

          {/* Speedup chart: classical search needs ~N steps (list size) while
              Grover finds the target in far fewer iterations — the gap is the
              quantum advantage. */}
          <div className="chart-block">
            <p className="result-label">Search steps · speedup</p>
            <ResponsiveContainer width="100%" height={150}>
              <BarChart
                data={[
                  { name: "Classical", steps: Number(size) },
                  { name: "Quantum", steps: Number(result.iterations) },
                ]}
                margin={{ top: 8, right: 8, bottom: 0, left: -16 }}
              >
                <XAxis
                  dataKey="name"
                  tick={{ fill: CHART_AXIS, fontSize: 12 }}
                  axisLine={false}
                  tickLine={false}
                />
                <YAxis
                  allowDecimals={false}
                  width={32}
                  tick={{ fill: CHART_AXIS, fontSize: 11 }}
                  axisLine={false}
                  tickLine={false}
                />
                <Tooltip
                  cursor={{ fill: "rgba(255,255,255,0.04)" }}
                  contentStyle={TOOLTIP_STYLE}
                  formatter={(v) => [`${v} steps`, "Steps"]}
                />
                <Bar dataKey="steps" radius={[6, 6, 0, 0]} maxBarSize={70}>
                  {/* Classical bar in purple, Quantum bar in cyan. */}
                  <Cell fill={CHART_PURPLE} />
                  <Cell fill={CHART_CYAN} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div
            className={`status-banner ${
              result.found_correctly ? "safe" : "danger"
            }`}
          >
            {result.found_correctly
              ? "✅ Target found correctly"
              : "❌ Target not found"}
          </div>
        </div>
      )}
    </Card>
  );
}

/* ============================================================
   CARD 4 — Superposition (Hadamard Gate)
   ============================================================ */
function HadamardCard({ index, logActivity }) {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  // Bloch-sphere arrow angle (radians). 0 → points up to |0⟩ (a settled qubit).
  // After a successful Hadamard we set it to π/2 so the arrow swings to the
  // equator, visually showing the 50/50 superposition.
  const [theta, setTheta] = useState(0);

  const run = async () => {
    setLoading(true);
    setError("");
    setResult(null);
    setTheta(0); // reset the arrow to |0⟩ while we wait for the result
    try {
      const { data } = await api.get("/hadamard");
      setResult(data);
      setTheta(Math.PI / 2); // superposition achieved → swing arrow to equator
      // Log: "Created superposition: 50/50 state" (probabilities rounded to ints)
      logActivity(
        "Superposition",
        `Created superposition: ${Math.round(
          data.probability_zero * 100
        )}/${Math.round(data.probability_one * 100)} state`,
        "cyan"
      );
    } catch {
      setError(SERVER_ERROR);
    } finally {
      setLoading(false);
    }
  };

  // Convert probabilities (0–1) into bar widths.
  const p0 = result ? result.probability_zero * 100 : 0;
  const p1 = result ? result.probability_one * 100 : 0;

  return (
    <Card icon="🌀" title="Superposition" tag="Hadamard Gate" accent="cyan" index={index}>
      <RunButton loading={loading} onClick={run}>
        Create Superposition
      </RunButton>

      <ErrorMsg>{error}</ErrorMsg>

      {/* 3D Bloch sphere: arrow points up to |0⟩ until a superposition is
          created, then swings to the equator (theta = π/2). */}
      <BlochSphere theta={theta} />

      {result && (
        <div className="result">
          <div className="bar-block">
            <div className="bar-label">
              <code>|0⟩</code>
              <span><CountUp value={p0} suffix="%" /></span>
            </div>
            <div className="bar-track">
              <div className="bar-fill fill-cyan" style={{ width: `${p0}%` }} />
            </div>
          </div>

          <div className="bar-block">
            <div className="bar-label">
              <code>|1⟩</code>
              <span><CountUp value={p1} suffix="%" /></span>
            </div>
            <div className="bar-track">
              <div
                className="bar-fill fill-purple"
                style={{ width: `${p1}%` }}
              />
            </div>
          </div>

          <p className="hint">
            Amplitudes&nbsp;·&nbsp;
            <code>α₀ = {result.amplitude_zero}</code>&nbsp;
            <code>α₁ = {result.amplitude_one}</code>
          </p>
        </div>
      )}
    </Card>
  );
}

/* ============================================================
   CARD 5 — Quantum Circuit Builder (custom gate sequence)
   ============================================================ */
function CircuitCard({ index, logActivity }) {
  // The whole circuit is tracked as a single string of gate letters, e.g. "HXZ".
  const [circuit, setCircuit] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Append a gate letter to the sequence. Editing invalidates any old result.
  const addGate = (gate) => {
    setResult(null);
    setError("");
    setCircuit((prev) => prev + gate);
  };

  // Reset the builder back to an empty circuit.
  const clear = () => {
    setCircuit("");
    setResult(null);
    setError("");
  };

  const run = async () => {
    if (!circuit) return; // guard: nothing to run
    setLoading(true);
    setError("");
    setResult(null);
    try {
      // e.g. GET /circuit/HXZ
      const { data } = await api.get(`/circuit/${circuit}`);
      setResult(data);
      // Log: "Ran circuit HXZ: |0⟩ 50%, |1⟩ 50%" (probabilities rounded to ints)
      logActivity(
        "Circuit Builder",
        `Ran circuit ${circuit}: |0⟩ ${Math.round(
          data.probability_zero * 100
        )}%, |1⟩ ${Math.round(data.probability_one * 100)}%`,
        "purple"
      );
    } catch {
      setError(SERVER_ERROR);
    } finally {
      setLoading(false);
    }
  };

  // Split the string into individual gates for the visual badge row.
  const gates = circuit.split("");

  // Probabilities (0–1) → bar widths, same as the Superposition card.
  const p0 = result ? result.probability_zero * 100 : 0;
  const p1 = result ? result.probability_one * 100 : 0;

  return (
    <Card
      icon="🧩"
      title="Quantum Circuit Builder"
      tag="Build Your Own Circuit"
      accent="purple"
      index={index}
    >
      {/* Gate palette — click to append a gate to the circuit. */}
      <div className="gate-palette">
        <button type="button" className="gate-btn" onClick={() => addGate("H")}>
          H
        </button>
        <button type="button" className="gate-btn" onClick={() => addGate("X")}>
          X
        </button>
        <button type="button" className="gate-btn" onClick={() => addGate("Z")}>
          Z
        </button>
      </div>

      {/* Visual circuit sequence: [H]-[X]-[Z] (connectors drawn in CSS). */}
      <div className="circuit-track">
        {gates.length === 0 ? (
          <span className="circuit-placeholder">
            Click gates to build your circuit
          </span>
        ) : (
          gates.map((g, i) => (
            // index key is fine: the list only ever grows/clears, never reorders
            <span key={i} className="circuit-step">
              <span className={`gate-badge gate-${g}`}>{g}</span>
            </span>
          ))
        )}
      </div>

      {/* Clear sits just under the track; disabled when already empty. */}
      <button
        type="button"
        className="btn btn-ghost"
        onClick={clear}
        disabled={loading || gates.length === 0}
      >
        Clear
      </button>

      {/* Run is disabled while loading or when the circuit is empty. */}
      <RunButton loading={loading} onClick={run} disabled={gates.length === 0}>
        Run Circuit
      </RunButton>

      <ErrorMsg>{error}</ErrorMsg>

      {result && (
        <div className="result">
          {/* |0⟩ / |1⟩ probability bars — same style as the Superposition card. */}
          <div className="bar-block">
            <div className="bar-label">
              <code>|0⟩</code>
              <span><CountUp value={p0} suffix="%" /></span>
            </div>
            <div className="bar-track">
              <div className="bar-fill fill-cyan" style={{ width: `${p0}%` }} />
            </div>
          </div>

          <div className="bar-block">
            <div className="bar-label">
              <code>|1⟩</code>
              <span><CountUp value={p1} suffix="%" /></span>
            </div>
            <div className="bar-track">
              <div
                className="bar-fill fill-purple"
                style={{ width: `${p1}%` }}
              />
            </div>
          </div>

          <p className="hint">
            Amplitudes&nbsp;·&nbsp;
            <code>α₀ = {result.amplitude_zero}</code>&nbsp;
            <code>α₁ = {result.amplitude_one}</code>
          </p>
        </div>
      )}
    </Card>
  );
}

/* ============================================================
   CARD 6 — Classical vs Quantum Race (Speed Battle)
   ============================================================ */
function RaceCard({ index, logActivity }) {
  const [number, setNumber] = useState(9991);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const run = async () => {
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const { data } = await api.get(`/race/${number}`);
      setResult(data);
      // Log: "Race 9991: Quantum won 6.9x faster" (or a classical-win note)
      logActivity(
        "Quantum Race",
        data.speedup_factor > 1
          ? `Race ${data.number}: Quantum won ${Number(
              data.speedup_factor
            ).toFixed(1)}x faster`
          : `Race ${data.number}: Classical kept pace`,
        "cyan"
      );
    } catch {
      setError(SERVER_ERROR);
    } finally {
      setLoading(false);
    }
  };

  // Bar widths are relative to whichever side took the most steps, so the
  // slower (classical) bar fills toward 100% and the faster one stays short.
  const maxSteps = result
    ? Math.max(result.classical_steps, result.quantum_steps, 1)
    : 1;
  const classicalPct = result ? (result.classical_steps / maxSteps) * 100 : 0;
  const quantumPct = result ? (result.quantum_steps / maxSteps) * 100 : 0;
  const quantumWins = result && result.speedup_factor > 1;

  return (
    <Card
      icon="🏁"
      title="Classical vs Quantum Race"
      tag="Speed Battle"
      accent="cyan"
      index={index}
    >
      <label className="field">
        <span>Number to factor</span>
        <input
          type="number"
          min="2"
          value={number}
          onChange={(e) => setNumber(e.target.value)}
        />
      </label>

      <RunButton loading={loading} onClick={run}>
        Start Race
      </RunButton>

      <ErrorMsg>{error}</ErrorMsg>

      {result && (
        <div className="result">
          {/* Classical racer — slow turtle, red/orange bar. */}
          <div className="race-lane">
            <div className="race-label">
              <span>🐢 Classical</span>
              <span className="race-steps">{result.classical_steps} steps</span>
            </div>
            <div className="bar-track">
              <div
                className="bar-fill race-classical"
                style={{ width: `${classicalPct}%` }}
              />
            </div>
          </div>

          {/* Quantum racer — fast lightning, cyan/purple bar. */}
          <div className="race-lane">
            <div className="race-label">
              <span>⚡ Quantum</span>
              <span className="race-steps">{result.quantum_steps} steps</span>
            </div>
            <div className="bar-track">
              <div
                className="bar-fill race-quantum"
                style={{ width: `${quantumPct}%` }}
              />
            </div>
          </div>

          {/* Winner banner. */}
          {quantumWins ? (
            <div className="status-banner race-winner">
              ⚡ Quantum wins!
              <span className="status-sub">
                <CountUp value={result.speedup_factor} decimals={1} /> times faster
              </span>
            </div>
          ) : (
            <div className="status-banner safe">
              Try a bigger number like 9991 to see quantum dominate!
            </div>
          )}

          {/* Factorization recovered by the race. */}
          <p className="equation race-eq">
            <span className="num">{result.number}</span>
            <span className="op"> = </span>
            <span className="prime">{result.factor1}</span>
            <span className="op"> × </span>
            <span className="prime">{result.factor2}</span>
          </p>
        </div>
      )}
    </Card>
  );
}

/* ============================================================
   CARD 7 — Deutsch-Jozsa Algorithm (Quantum Advantage)
   ============================================================ */
function DeutschJozsaCard({ index, logActivity }) {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Runs the algorithm for a given oracle type ("constant" | "balanced").
  const run = async (functionType) => {
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const { data } = await api.get(`/deutsch-jozsa/${functionType}`);
      setResult(data);
      // Log: "Deutsch-Jozsa: balanced function (1 query)"
      logActivity(
        "Deutsch-Jozsa",
        `Deutsch-Jozsa: ${data.result} function (${data.quantum_queries_needed} query)`,
        "purple"
      );
    } catch {
      setError(SERVER_ERROR);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card
      icon="🧠"
      title="Deutsch-Jozsa Algorithm"
      tag="Quantum Advantage"
      accent="purple"
      index={index}
    >
      {/* Two oracle choices — both disabled while a run is in flight. */}
      <div className="dual-btns">
        <button
          className="btn"
          onClick={() => run("constant")}
          disabled={loading}
        >
          Test Constant Function
        </button>
        <button
          className="btn"
          onClick={() => run("balanced")}
          disabled={loading}
        >
          Test Balanced Function
        </button>
      </div>

      {/* Shared loading indicator (the two buttons can't host it cleanly). */}
      {loading && (
        <div className="loader-row">
          <QuantumLoader size={28} />
          <span className="computing-note">Computing on quantum simulator…</span>
        </div>
      )}

      <ErrorMsg>{error}</ErrorMsg>

      {result && (
        <div className="result">
          <p className="result-label">Determined function type</p>
          <p className="dj-verdict">{result.result}</p>

          {/* Classical vs quantum query comparison. */}
          <div className="dj-compare">
            <div className="dj-side classical">
              <span className="dj-side-label">Classical needs</span>
              <span className="dj-side-val">
                <CountUp value={Number(result.classical_queries_needed)} decimals={0} />
                <span className="dj-side-unit"> queries</span>
              </span>
            </div>
            <div className="dj-side quantum">
              <span className="dj-side-label">Quantum needs only</span>
              <span className="dj-side-val">
                {result.quantum_queries_needed}
                <span className="dj-side-unit"> query</span>
              </span>
            </div>
          </div>

          <p className="hint">{result.explanation}</p>
        </div>
      )}
    </Card>
  );
}

/* ============================================================
   CARD 8 — Quantum Teleportation (State Transfer)
   ============================================================ */
// Friendly ket symbols for each teleportable state.
const KET = { zero: "|0⟩", one: "|1⟩", plus: "|+⟩" };

function TeleportCard({ index, logActivity }) {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Teleports the chosen state ("zero" | "one" | "plus").
  const run = async (state) => {
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const { data } = await api.get(`/teleport/${state}`);
      setResult(data);
      // Log: "Teleported |+⟩ state: success"
      logActivity(
        "Teleportation",
        `Teleported ${KET[data.input_state]} state: ${
          data.success ? "success" : "failed"
        }`,
        "cyan"
      );
    } catch {
      setError(SERVER_ERROR);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card
      icon="🛰️"
      title="Quantum Teleportation"
      tag="State Transfer"
      accent="cyan"
      index={index}
    >
      {/* Pick which state Alice sends to Bob. */}
      <div className="state-btns">
        <button className="gate-btn" onClick={() => run("zero")} disabled={loading}>
          |0⟩
        </button>
        <button className="gate-btn" onClick={() => run("one")} disabled={loading}>
          |1⟩
        </button>
        <button className="gate-btn" onClick={() => run("plus")} disabled={loading}>
          |+⟩
        </button>
      </div>

      {loading && (
        <div className="loader-row">
          <QuantumLoader size={28} />
          <span className="computing-note">Teleporting qubit…</span>
        </div>
      )}

      <ErrorMsg>{error}</ErrorMsg>

      {result && (
        <div className="result">
          {/* Alice → entanglement link → Bob. The state is shown as a ket
              symbol; Bob's matches Alice's once teleportation succeeds. */}
          <div className="teleport-stage">
            <div className="teleport-party">
              <span className="teleport-name">Alice</span>
              <span className="teleport-state">{KET[result.input_state]}</span>
              <span className="teleport-role">original</span>
            </div>

            {/* Animated entanglement link between the two parties. */}
            <div className="teleport-link">
              <span className="teleport-link-line" />
              <span className="teleport-link-icon">🔗</span>
            </div>

            <div className="teleport-party">
              <span className="teleport-name">Bob</span>
              <span className="teleport-state">
                {result.success ? KET[result.input_state] : "—"}
              </span>
              <span className="teleport-role">received</span>
            </div>
          </div>

          {result.success && (
            <div className="status-banner safe">
              ✅ State teleported successfully!
            </div>
          )}

          <p className="hint">{result.explanation}</p>
        </div>
      )}
    </Card>
  );
}

/* ============================================================
   CARD 9 — Quantum Fourier Transform (Shor's Secret Engine)
   ============================================================ */
// The QFT can run on 2–4 qubits; offer those as quick-pick buttons.
const QFT_QUBIT_OPTIONS = [2, 3, 4];

// Small reusable amplitude bar chart used for both the input and output signals.
// `data` is the raw list of amplitude floats from the backend; we wrap each into
// { idx, amp } so recharts can plot index → amplitude.
function AmplitudeChart({ amplitudes, color, label }) {
  // Map the basis-state index to its amplitude for the chart.
  const data = amplitudes.map((amp, idx) => ({ idx, amp }));
  return (
    <div className="chart-block">
      <p className="result-label">{label}</p>
      <ResponsiveContainer width="100%" height={140}>
        <BarChart data={data} margin={{ top: 8, right: 8, bottom: 0, left: -16 }}>
          <XAxis
            dataKey="idx"
            tick={{ fill: CHART_AXIS, fontSize: 11 }}
            axisLine={false}
            tickLine={false}
          />
          <YAxis
            width={32}
            domain={[0, 1]}
            tick={{ fill: CHART_AXIS, fontSize: 11 }}
            axisLine={false}
            tickLine={false}
          />
          <Tooltip
            cursor={{ fill: "rgba(255,255,255,0.04)" }}
            contentStyle={TOOLTIP_STYLE}
            formatter={(v) => [Number(v).toFixed(3), "Amplitude"]}
            labelFormatter={(l) => `State |${l}⟩`}
          />
          <Bar dataKey="amp" fill={color} radius={[4, 4, 0, 0]} maxBarSize={48} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

function QFTCard({ index, logActivity }) {
  const [nQubits, setNQubits] = useState(3);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const run = async () => {
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const { data } = await api.get(`/qft/${nQubits}`);
      setResult(data);
      // Log: "Ran QFT on 3 qubits"
      logActivity(
        "Quantum Fourier Transform",
        `Ran QFT on ${data.n_qubits} qubits`,
        "purple"
      );
    } catch {
      setError(SERVER_ERROR);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card
      icon="🌊"
      title="Quantum Fourier Transform"
      tag="Shor's Secret Engine"
      accent="purple"
      index={index}
    >
      {/* Qubit picker — quick-pick buttons highlight the active choice. */}
      <label className="field">
        <span>Number of qubits</span>
        <div className="qft-qubit-btns">
          {QFT_QUBIT_OPTIONS.map((n) => (
            <button
              key={n}
              type="button"
              className={`qft-qubit-btn ${nQubits === n ? "active" : ""}`}
              onClick={() => setNQubits(n)}
              disabled={loading}
            >
              {n}
            </button>
          ))}
        </div>
      </label>

      <RunButton loading={loading} onClick={run}>
        Run QFT
      </RunButton>

      <ErrorMsg>{error}</ErrorMsg>

      {result && (
        <div className="result">
          {/* Two stacked amplitude charts: the periodic input signal, then the
              sharp frequency peaks produced by the QFT. */}
          <AmplitudeChart
            amplitudes={result.input_amplitudes}
            color={CHART_CYAN}
            label="Input Signal"
          />
          <AmplitudeChart
            amplitudes={result.output_amplitudes}
            color={CHART_PURPLE}
            label="After QFT (Frequencies)"
          />

          <p className="hint">{result.explanation}</p>
        </div>
      )}
    </Card>
  );
}

/* ============================================================
   CARD 10 — RSA Attack Demo (Encrypt then Break)
   ------------------------------------------------------------
   Tells the full dramatic story of a quantum computer breaking
   RSA encryption, end to end. Hits GET /rsa-demo/{message} and
   then reveals the result as a 4-stage narrative that pops in
   one step at a time:
     1. the plaintext secret (safe / green)
     2. the RSA-encrypted cipher (secure-looking / cyan)
     3. the quantum factoring attack (danger / red-purple)
     4. the recovered plaintext (broken / red)
   ============================================================ */
// Longest secret the backend will accept (matches the API contract).
const RSA_MAX_CHARS = 8;

function RSAAttackCard({ index, logActivity }) {
  const [message, setMessage] = useState("Hi");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  // How many of the 4 story steps are currently revealed (0–4). Drives the
  // staggered "reveal one step at a time" animation below.
  const [revealed, setRevealed] = useState(0);

  // Whenever a fresh result arrives, play the story: STEP 1 shows immediately,
  // then steps 2–4 pop in ~750ms apart for dramatic effect. Timers are cleared
  // on the next run / unmount so a quick re-run never leaks a stale sequence.
  useEffect(() => {
    if (!result) {
      setRevealed(0);
      return;
    }
    setRevealed(1); // STEP 1 — Original Message (instant)
    const timers = [
      setTimeout(() => setRevealed(2), 750), // STEP 2 — Encrypted
      setTimeout(() => setRevealed(3), 1500), // STEP 3 — Quantum Attack
      setTimeout(() => setRevealed(4), 2250), // STEP 4 — Decrypted!
    ];
    return () => timers.forEach(clearTimeout);
  }, [result]);

  const run = async () => {
    const msg = message.trim();
    if (!msg) return; // guard: nothing to encrypt
    setLoading(true);
    setError("");
    setResult(null);
    try {
      // encodeURIComponent keeps spaces / punctuation safe in the path.
      const { data } = await api.get(`/rsa-demo/${encodeURIComponent(msg)}`);
      setResult(data);
      // Log the dramatic outcome once the attack succeeds.
      if (data.attack_success) {
        logActivity(
          "RSA Attack Demo",
          `RSA attack: decrypted '${data.original_message}' successfully`,
          "purple"
        );
      }
    } catch {
      setError(SERVER_ERROR);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card
      icon="🔐"
      title="RSA Attack Demo"
      tag="Encrypt then Break"
      accent="purple"
      index={index}
    >
      {/* Short secret message to encrypt then break (max 8 chars). */}
      <label className="field">
        <span>Secret message (max {RSA_MAX_CHARS} chars)</span>
        <input
          type="text"
          maxLength={RSA_MAX_CHARS}
          value={message}
          placeholder="Hi"
          onChange={(e) => setMessage(e.target.value)}
        />
      </label>

      <RunButton loading={loading} onClick={run} disabled={!message.trim()}>
        Encrypt &amp; Break
      </RunButton>

      <ErrorMsg>{error}</ErrorMsg>

      {result && (
        <div className="result rsa-story">
          {/* STEP 1 — Original Message (safe / green) */}
          <div className={`rsa-step rsa-safe ${revealed >= 1 ? "show" : ""}`}>
            <div className="rsa-step-head">
              <span className="rsa-step-num">1</span>
              <span className="rsa-step-title">Original Message</span>
              <span className="rsa-step-icon">🔒</span>
            </div>
            <div className="rsa-plaintext">{result.original_message}</div>
          </div>

          {/* STEP 2 — Encrypted with RSA (secure-looking / cyan) */}
          <div className={`rsa-step rsa-secure ${revealed >= 2 ? "show" : ""}`}>
            <div className="rsa-step-head">
              <span className="rsa-step-num">2</span>
              <span className="rsa-step-title">Encrypted with RSA</span>
              <span className="rsa-step-icon">🔐</span>
            </div>
            <div className="rsa-keyrow">
              <span className="rsa-key-label">Public key</span>
              <code>n = {result.public_key.n}</code>
              <code>e = {result.public_key.e}</code>
            </div>
            {/* The cipher numbers — gibberish to anyone without the private key. */}
            <div className="rsa-cipher">
              {result.encrypted.map((c, i) => (
                <span key={i} className="rsa-cipher-num">
                  {c}
                </span>
              ))}
            </div>
            <p className="rsa-tag rsa-tag-secure">🔒 Secure — looks unbreakable!</p>
          </div>

          {/* STEP 3 — Quantum Attack (danger / red-purple) */}
          <div className={`rsa-step rsa-attack ${revealed >= 3 ? "show" : ""}`}>
            <div className="rsa-step-head">
              <span className="rsa-step-num">3</span>
              <span className="rsa-step-title">Quantum Attack</span>
              <span className="rsa-step-icon">⚛</span>
            </div>
            <p className="rsa-factor-eq">
              Factoring <code>n = {result.public_key.n}</code>
            </p>
            {/* The two recovered secret primes: n = p × q. */}
            <div className="rsa-factor-viz">
              <span className="rsa-prime">{result.recovered_primes.p}</span>
              <span className="rsa-op">×</span>
              <span className="rsa-prime">{result.recovered_primes.q}</span>
            </div>
            <div className="rsa-keyrow">
              <span className="rsa-key-label">Private key recovered</span>
              <code>d = {result.recovered_private_key}</code>
            </div>
          </div>

          {/* STEP 4 — Decrypted! (broken / red) */}
          <div className={`rsa-step rsa-broken ${revealed >= 4 ? "show" : ""}`}>
            <div className="rsa-step-head">
              <span className="rsa-step-num">4</span>
              <span className="rsa-step-title">Decrypted!</span>
              <span className="rsa-step-icon">🔓</span>
            </div>
            <div className="rsa-plaintext rsa-plaintext-broken">
              {result.decrypted_message}
            </div>
            <p className="rsa-tag rsa-tag-broken">
              💥 Attack successful — message revealed!
            </p>
          </div>

          {/* Explanation, revealed once the full story has played out. */}
          {revealed >= 4 && <p className="hint">{result.explanation}</p>}
        </div>
      )}
    </Card>
  );
}
