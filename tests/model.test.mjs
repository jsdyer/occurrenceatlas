import assert from "node:assert/strict";
import test from "node:test";
import { csvCell, selectRecords } from "../web/model.mjs";

test("matches all words plus exact facets", () => {
  const row = { id: "M25P0156", mode: "Marine", date: "2025-08-03", province: "BRITISH COLUMBIA",
    place: "Burrard Inlet", type: "Grounding" };
  assert.deepEqual(selectRecords([row], { text: "grounding Burrard", mode: "Marine", year: "2025" }), [row]);
  assert.deepEqual(selectRecords([row], { text: "grounding Burrard", mode: "Rail" }), []);
});
test("exports punctuation and protects spreadsheet formulas", () => {
  assert.equal(csvCell('a,"b"'), '"a,""b"""');
  assert.equal(csvCell("=2+2"), '"\'=2+2"');
});
