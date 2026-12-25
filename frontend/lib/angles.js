// Rotation angles in radians, written as numbers or multiples of pi.

const ANGLE_PATTERN = /^([+-]?)(\d*\.?\d+)?(\*?pi)?(?:\/(\d*\.?\d+))?$/;

// "0.5", "pi", "-pi/4", "2*pi/3", "np.pi/2", "math.pi", "π/8" -> radians, or null if invalid.
export function parseAngle(text) {
  if (typeof text === "number") return Number.isFinite(text) ? text : null;
  if (typeof text !== "string") return null;
  const normalized = text
    .trim()
    .toLowerCase()
    .replace(/\s+/g, "")
    .replace(/(np|numpy|math)\.pi|π/g, "pi");
  const match = normalized.match(ANGLE_PATTERN);
  if (!match || (!match[2] && !match[3])) return null;
  const [, sign, coefficient, pi, divisor] = match;
  let value = coefficient ? parseFloat(coefficient) : 1;
  if (pi) value *= Math.PI;
  if (divisor) {
    const d = parseFloat(divisor);
    if (d === 0) return null;
    value /= d;
  }
  return sign === "-" ? -value : value;
}

// Radians -> short label: "π/2", "-3π/4", "0", or "0.79" when not a simple multiple of π.
export function formatAngle(radians) {
  if (!Number.isFinite(radians)) return "0";
  if (Math.abs(radians) < 1e-9) return "0";
  for (let d = 1; d <= 8; d++) {
    const n = Math.round((radians * d) / Math.PI);
    if (n !== 0 && Math.abs(radians - (n * Math.PI) / d) < 1e-6) {
      const numerator = Math.abs(n) === 1 ? "π" : `${Math.abs(n)}π`;
      return `${n < 0 ? "-" : ""}${numerator}${d === 1 ? "" : `/${d}`}`;
    }
  }
  return String(Number(radians.toFixed(2)));
}

export const ROTATION_GATES = ["rx", "ry", "rz", "p"];
