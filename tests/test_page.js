"use strict";
// Browser host integration test: actual embedded Wasm, mocked platform DOM/Canvas.
const fs=require("node:fs");
const path=require("node:path");
const assert=require("node:assert/strict");
const vm=require("node:vm");
const html=fs.readFileSync(process.argv[2]||path.join(__dirname,"../web/index.html"),"utf8");
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const ids=["screen","score","remaining","restart","overlay","message","detail","status","left","right","fire"];
let rectangles=[];
const makeElement=id=>({
    textContent:"",hidden:false,disabled:true,width:640,height:400,
    listeners:{},classList:{add(){},remove(){}},
    addEventListener(name,fn){this.listeners[name]=fn;},
    getContext(){return {fillStyle:"",fillRect(x,y,w,h){rectangles.push([x,y,w,h]);}};},
    setPointerCapture(){}
});
const elements=Object.fromEntries(ids.map(id=>[id,makeElement(id)]));
const windowListeners={};
const frames=[];
const ctx={
    document:{getElementById(id){return elements[id];}},
    window:{addEventListener(name,fn){windowListeners[name]=fn;}},
    WebAssembly,Uint8Array,atob,console,
    requestAnimationFrame(fn){frames.push(fn);}
};
function event(key){return {key,repeat:false,preventDefault(){},pointerId:1};}
function frame(t){assert(frames.length>0);frames.shift()(t);}
(async()=>{
    vm.createContext(ctx);
    await vm.runInContext(script,ctx);
    assert.match(elements.status.textContent,/WebAssembly/);
    assert.equal(elements.restart.disabled,false);
    assert.equal(elements.score.textContent,"00");
    assert.equal(elements.remaining.textContent,"06");
    assert(rectangles.length>20);
    elements.restart.listeners.click();
    assert.equal(elements.overlay.hidden,true);
    windowListeners.keydown(event("ArrowLeft"));
    frame(1);frame(101);
    windowListeners.keyup(event("ArrowLeft"));
    elements.right.listeners.pointerdown(event());
    frame(201);
    elements.right.listeners.pointerup(event());
    elements.fire.listeners.pointerdown(event());
    frame(301);
    elements.fire.listeners.pointerup(event());
    const state=vm.runInContext("[vm.vm_read(2),vm.vm_read(4)]",ctx);
    assert.equal(state[0],15);
    assert(state[1]>=0);
    for(let i=4;i<250;i++)frame(1+i*100);
    assert.equal(elements.overlay.hidden,false);
    assert.equal(elements.message.textContent,"ПАТРУЛЬ ПОТЕРЯН");
    windowListeners.keydown(event("r"));
    assert.equal(elements.overlay.hidden,true);
    assert.equal(elements.score.textContent,"00");
    console.log("Page integration passed: embedded VM, canvas calls, key/pointer input, loss and restart.");
})().catch(err=>{console.error(err);process.exit(1)});
