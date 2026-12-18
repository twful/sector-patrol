"use strict";
const fs=require("node:fs");
const assert=require("node:assert/strict");
const path=require("node:path");
const root=path.join(__dirname,"..");
const binary=fs.readFileSync(process.argv[2]||path.join(root,"web/vm.wasm"));
const code=fs.readFileSync(process.argv[3]||path.join(root,"web/logic.bin"));
const trace=JSON.parse(fs.readFileSync(process.argv[4]||path.join(root,"build/model_traces.json")));
(async()=>{
    assert(WebAssembly.validate(binary));
    const {instance}=await WebAssembly.instantiate(binary);
    const vm=instance.exports;
    assert.equal(vm.vm_load_byte(8192,0),-3);
    assert.equal(vm.vm_set_length(3),-5);
    for(let i=0;i<code.length;i++) assert.equal(vm.vm_load_byte(i,code[i]),0);
    assert.equal(vm.vm_set_length(code.length),0);
    function state(){return trace.addresses.map(i=>vm.vm_read(i));}
    let ticks=0;
    for(const run of trace.traces){
        vm.vm_reset();assert.equal(vm.vm_run(0),0);
        assert.deepEqual(state(),run.states[0],run.name+" initial");
        for(let i=0;i<run.inputs.length;i++){
            assert.equal(vm.vm_run(run.inputs[i]),0,run.name+" tick "+i);
            assert.deepEqual(state(),run.states[i+1],run.name+" tick "+i);
            ticks++;
        }
    }
    console.log("Wasm: "+trace.traces.length+" model sequences, "+ticks+" ticks matched");
    const html=fs.readFileSync(path.join(root,"web/index.html"),"utf8");
    const embedded=[...html.matchAll(/atob\("([A-Za-z0-9+/=]+)"\)/g)].map(m=>Buffer.from(m[1],"base64"));
    // The distributed HTML must contain the distributed binaries exactly.
    assert.deepEqual(embedded[0],fs.readFileSync(path.join(root,"web/vm.wasm")));
    assert.deepEqual(embedded[1],fs.readFileSync(path.join(root,"web/logic.bin")));
    console.log("Embedded browser binaries match distributed files.");
})().catch(err=>{console.error(err);process.exit(1)});
