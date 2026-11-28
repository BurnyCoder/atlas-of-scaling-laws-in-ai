// Number formatting for labels, tooltips and tables.
// Global context: scaling-law quantities span many orders of magnitude (parameters ~1e9, FLOPs ~1e24,
// exponents ~0.3), so one formatter decides between plain decimals and powers of ten, and keeps the
// precision the source reported instead of inventing digits.

const SUPERSCRIPT: Record<string, string> = {
  "-": "⁻", "0": "⁰", "1": "¹", "2": "²", "3": "³", "4": "⁴", "5": "⁵", "6": "⁶", "7": "⁷", "8": "⁸", "9": "⁹",
};

/** Write an integer exponent with Unicode superscripts, e.g. -12 -> "⁻¹²". */
export function superscript(n: number): string {
  return String(n).split("").map((c) => SUPERSCRIPT[c] ?? c).join("");
}

/**
 * Format a number for display: plain decimal for ordinary magnitudes, "m × 10ⁿ" for very large or
 * small values. `digits` is the number of significant digits (default 4, trailing zeros trimmed).
 */
export function fmt(value: number, digits = 4): string {
  if (!Number.isFinite(value)) return String(value);
  if (value === 0) return "0";
  const abs = Math.abs(value);
  if (abs >= 1e5 || abs < 1e-3) {
    const exponent = Math.floor(Math.log10(abs));
    let mantissa = value / 10 ** exponent;
    // Rounding can push the mantissa to 10 (9.9996 -> "10.00"); renormalize in that case.
    if (Math.abs(Number(mantissa.toPrecision(digits))) >= 10) return fmt(value * 1.0000001, digits);
    mantissa = Number(mantissa.toPrecision(digits));
    const m = String(mantissa);
    return `${m === "1" ? "" : m + " × "}10${superscript(exponent)}`;
  }
  return String(Number(value.toPrecision(digits)));
}

/** Format a value with its unit, adding a space unless the unit is a symbol like "%". */
export function withUnit(value: number, unit: string, digits = 4): string {
  if (!unit) return fmt(value, digits);
  return unit === "%" ? `${fmt(value, digits)}%` : `${fmt(value, digits)} ${unit}`;
}

/** Decimal year (2024.5) -> "Jul 2024". */
export function fmtYear(x: number): string {
  const year = Math.floor(x);
  const month = Math.min(11, Math.floor((x - year) * 12));
  return `${["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][month]} ${year}`;
}
