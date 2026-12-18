"use strict";
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const dir = path.join(__dirname, "..", "wasm");
function load(name) {
  const bytes = fs.readFileSync(path.join(dir, name + ".wasm"));
  assert(WebAssembly.validate(bytes), name + " is not a valid Wasm module");
  return bytes;
}
(async () => {
  const triangular = load("triangular");
  const sum = load("sum_input");
  const { instance: wasmInstance } = await WebAssembly.instantiate(triangular);
  for (const n of [0, 1, 10, 100, 46340])
    assert.equal(wasmInstance.exports.S(n), n * (n + 1) / 2);
  console.log("Task 10: S(10) =", wasmInstance.exports.S(10));
  for (const input of [[1,2,3,4,5,6,7,8,9,0], [0], [-4, 8, -2, 0]]) {
    let i = 0;
    let results = [];
    const {instance} = await WebAssembly.instantiate(sum, {env:{
      prompt() { assert(i < input.length); return input[i++]; },
      alert(v) { results.push(v); }
    }});
    instance.exports.sum_input();
    assert.equal(i, input.length);
    assert.deepEqual(results, [input.reduce((a,b) => a+b, 0)]);
    console.log("Task 11: input", input.join(" "), "=>", results[0]);
  }
  const html = fs.readFileSync(path.join(dir, "index.html"), "utf8");
  for (const [label, binary] of [["triangularBytes", triangular], ["sumBytes", sum]]) {
    const embedded = html.match(new RegExp("const " + label + " = new Uint8Array\\((\\[[^\\]]*\\])\\);"));
    assert(embedded, "Embedded binary missing: " + label);
    assert.deepEqual(Buffer.from(JSON.parse(embedded[1])), binary);
  }
  console.log("Wasm tests passed; offline HTML contains identical modules.");
})().catch(err => { console.error(err); process.exitCode = 1; });
