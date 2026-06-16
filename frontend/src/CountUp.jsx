import { useEffect, useRef, useState } from "react";

/* ============================================================
   Reusable count-up animation
   ------------------------------------------------------------
   Smoothly animates a number from 0 up to a target value using
   requestAnimationFrame (so it stays in sync with the display
   refresh rate and is automatically paused on background tabs).

   Because each card renders its result with `{result && (...)}`,
   this component mounts fresh every time a new result appears —
   so the count-up naturally restarts from 0 on every run.
   ============================================================ */

// Hook form: returns the current animated value as a raw number.
export function useCountUp(target, duration = 800) {
  const [value, setValue] = useState(0);
  const rafRef = useRef();

  useEffect(() => {
    const start = performance.now();

    const tick = (now) => {
      // progress from 0 → 1 across the requested duration
      const t = Math.min((now - start) / duration, 1);
      // easeOutCubic: fast at first, gently decelerating into the final value
      const eased = 1 - Math.pow(1 - t, 3);
      setValue(target * eased);

      if (t < 1) {
        rafRef.current = requestAnimationFrame(tick);
      } else {
        setValue(target); // snap to the exact target to avoid rounding drift
      }
    };

    rafRef.current = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(rafRef.current); // cleanup on unmount
  }, [target, duration]);

  return value;
}

// Component form: renders the animated number, formatted.
//   value    – the final number to count up to
//   decimals – how many decimal places to show (default 1, e.g. "94.5")
//   suffix   – appended after the number (e.g. "%")
//   duration – animation length in ms (default 800 ≈ 0.8s)
export default function CountUp({ value, decimals = 1, suffix = "", duration = 800 }) {
  const animated = useCountUp(value, duration);
  return (
    <>
      {animated.toFixed(decimals)}
      {suffix}
    </>
  );
}
