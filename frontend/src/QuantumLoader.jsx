import "./QuantumLoader.css";

/* ============================================================
   QuantumLoader
   ------------------------------------------------------------
   A pure-CSS, quantum-themed spinner: three electrons orbiting
   a glowing, pulsing nucleus (like an atom). Colors match the
   dashboard's purple/cyan theme.

   Props:
     size – diameter in px (default 56). Exposed to CSS as the
            custom property `--ql-size` so the nucleus, orbits
            and electrons all scale together. Use a small value
            (e.g. 20) inside a button, the default inside a card.
   ============================================================ */
export default function QuantumLoader({ size = 56 }) {
  return (
    <span
      className="qloader"
      style={{ "--ql-size": `${size}px` }}
      role="status"
      aria-label="Loading"
    >
      {/* Glowing core */}
      <span className="qloader-nucleus" />

      {/* Three tilted, spinning orbits — each carries one electron */}
      <span className="qloader-orbit orbit-1">
        <span className="qloader-electron" />
      </span>
      <span className="qloader-orbit orbit-2">
        <span className="qloader-electron" />
      </span>
      <span className="qloader-orbit orbit-3">
        <span className="qloader-electron" />
      </span>
    </span>
  );
}
