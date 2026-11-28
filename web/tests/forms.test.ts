// Checks that the generated TypeScript evaluators equal the Python (sympy.lambdify) golden values.
// Global context: data/forms.yaml is the single source of every equation; `uv run atlas build`
// generates both src/generated/forms.ts and forms.golden.json, and this test proves they agree.
import { describe, expect, it } from "vitest";
import { FORMS } from "../src/generated/forms";
import golden from "../src/generated/forms.golden.json";

describe("generated forms", () => {
  const entries = Object.entries(golden as Record<string, { values: Record<string, number>; value: number }>);

  it("cover exactly the golden set", () => {
    expect(Object.keys(FORMS).sort()).toEqual(entries.map(([id]) => id).sort());
  });

  for (const [id, g] of entries) {
    it(`${id} matches the Python value`, () => {
      const v = FORMS[id].f(g.values);
      expect(Math.abs(v - g.value)).toBeLessThanOrEqual(1e-12 * Math.max(1, Math.abs(g.value)));
    });
  }
});
