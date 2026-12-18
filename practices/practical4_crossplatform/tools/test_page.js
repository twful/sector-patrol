"use strict";
// Test the embedded page script with real Wasm modules and mocked DOM/dialogs.
// Browser-specific visual rendering is not part of this test.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const html = fs.readFileSync(path.join(__dirname, "..", "wasm", "index.html"), "utf8");
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const elements = Object.fromEntries(["status", "n", "result10", "calculate", "start", "result11"].map(id => [id, {
    value: id === "n" ? "10" : "", textContent: "", disabled: true,
    checkValidity() {return /^\d+$/.test(this.value) && Number(this.value) <= 46340;},
    addEventListener(name, fn) { this[name] = fn; }
}]));
const inputs = ["1","2","3","4","5","6","7","8","9","0"];
const alerts = [], logs = [], errors = [];
const context = {
    WebAssembly, Uint8Array, Number,
    document: { getElementById(id) { return elements[id]; } },
    window: { prompt() { return inputs.shift(); }, alert(value) { alerts.push(value); } },
    console: { log(value) { logs.push(value); }, error(e) { errors.push(e); } }
};
(async () => {
    await vm.runInNewContext(script, context);
    assert.deepEqual(errors, []);
    assert.deepEqual(logs, [55]);
    assert.equal(elements.calculate.disabled, false);
    assert.equal(elements.result10.textContent, "S(10) = 55");
    elements.n.value = "20";
    elements.calculate.click();
    assert.equal(elements.result10.textContent, "S(20) = 210");
    elements.n.value = "-1";
    elements.calculate.click();
    assert.match(elements.result10.textContent, /Введите/);
    elements.start.click();
    assert.equal(elements.result11.textContent, "Сумма = 45");
    assert.deepEqual(alerts, ["Сумма = 45"]);
    assert.equal(inputs.length, 0);
    console.log("HTML script integration test passed (mocked UI, real Wasm).");
})().catch(err => { console.error(err); process.exitCode = 1; });
