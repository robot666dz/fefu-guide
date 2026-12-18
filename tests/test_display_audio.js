"use strict";
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");
const path = require("path");
const source = fs.readFileSync(path.join(__dirname, "../static/js/display.js"), "utf8");
const listeners = {};
const elements = new Map();
function element(id) {
  if (!elements.has(id)) elements.set(id, {
    id, textContent: "", innerHTML: "", hidden: false, dataset: {}, style: {},
    classList: {add(){}, remove(){}, toggle(){}},
    addEventListener(type, cb) { this["on" + type] = cb; },
    querySelector() { return {classList: {add(){}}}; }
  });
  return elements.get(id);
}
const spoken = [], tones = [];
let userGesture = false, rejectFirstCall = true;
class FakeUtterance {
  constructor(text) { this.text = text; this.lang = ""; this.volume = 1; this.rate = 1; this.pitch = 1; }
}
const synth = {
  getVoices: () => [{name:"Test Russian", lang:"ru-RU"}, {name:"Test English", lang:"en-GB"}],
  addEventListener(){}, resume(){ return Promise.resolve(); }, cancel(){},
  speak(u) {
    if (u.volume > 0 && !userGesture && rejectFirstCall) {
      rejectFirstCall = false;
      setTimeout(() => u.onerror && u.onerror({error:"not-allowed"}), 0);
      return;
    }
    if (u.text.trim()) spoken.push({text:u.text, lang:u.lang, volume:u.volume});
    setTimeout(() => { if (u.onstart) u.onstart(); setTimeout(() => { if (u.onend) u.onend(); }, 5); }, 0);
  }
};
class FakeAudioContext {
  constructor(){ this.state = "suspended"; this.currentTime = 1; this.destination = {}; }
  resume(){ this.state = "running"; return Promise.resolve(); }
  close(){ this.state = "closed"; return Promise.resolve(); }
  createOscillator(){ const o={type:"",frequency:{setValueAtTime(){}},connect(){},start(t){tones.push(t);},stop(){}}; return o; }
  createGain(){ return {gain:{setValueAtTime(){},exponentialRampToValueAtTime(){}},connect(){}}; }
}
const document = {
  getElementById: element,
  addEventListener(type, cb) { (listeners[type] ||= []).push(cb); },
  documentElement: {requestFullscreen(){}},
  hidden: false
};
const state = {
  service:"Queue", office:"E744", now:1797530000, server_time:"18:48", date:"2026-12-17",
  settings:{sound_ru:true,sound_en:true,volume:.78,rate:.94,repeat:1,pitch:1,show_waiting_count:true},
  serving:[{no:1,display_no:"О-1",desk:1,status:"called",urgent:false,name:"Иванов И."}],
  next:[], counts:{waiting:0,urgent:0},
  ann:[{id:101,no:1,display_no:"О-1",desk:1,urgent:false,say_ru:"Номер О один, пройдите к окну номер один.",say_en:"Number O one, please proceed to window number one"}],
  cursor:101
};
let fetchCount = 0;
const context = {
  console, document,
  window: {
    speechSynthesis:synth,
    AudioContext:FakeAudioContext,
    addEventListener(type, cb){ (listeners["window:"+type] ||= []).push(cb); }
  },
  speechSynthesis:synth,
  SpeechSynthesisUtterance:FakeUtterance,
  AudioContext:FakeAudioContext,
  localStorage:{getItem(){return null;}, setItem(){}},
  fetch: async () => ({ok:true,json:async()=>({ ...state, ann: fetchCount++ === 0 ? [] : state.ann, cursor: fetchCount === 1 ? 0 : state.cursor })}),
  setTimeout, clearTimeout, setInterval:()=>0,
  Date, Math, Promise, Number, String, JSON, Set
};
vm.createContext(context);
vm.runInContext(source, context, {filename:"display.js"});
(async () => {
  await new Promise(resolve => setTimeout(resolve, 30));
  context.render(state, false);
  await new Promise(resolve => setTimeout(resolve, 750));
  assert.strictEqual(spoken.length, 0, "blocked autoplay must not discard or falsely speak the call");
  assert.strictEqual(vm.runInContext("queue.length", context), 1, "blocked announcement must remain queued");

  // The display has no sound button: a click on the blank screen unlocks audio silently.
  userGesture = true;
  for (const fn of listeners.pointerdown || []) fn({target:element("app")});
  await new Promise(resolve => setTimeout(resolve, 900));
  const phrases = spoken.map(x => x.text);
  assert(phrases.includes(state.ann[0].say_ru), "Russian announcement must be spoken after an arbitrary display click");
  assert(phrases.includes(state.ann[0].say_en), "English announcement must be spoken after an arbitrary display click");
  assert(tones.length >= 4, "soft two-note bell chime should play its layered tones");
  assert.strictEqual(vm.runInContext("queue.length", context), 0, "announcement queue should be drained");
  console.log("PASS: display stays control-free; autoplay is attempted, blocked calls stay queued, any screen click unlocks RU+EN speech, and the chime plays.");
})().catch(err => { console.error(err); process.exitCode = 1; });
