#pragma once
#include <Arduino.h>

static const char page[] PROGMEM = R"HTML(<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hearth | candle</title>
<style>
*{box-sizing:border-box}body{background:#201a21;color:#fff1d7;font:18px system-ui;margin:0}
main{margin:auto;padding:8vh 24px;max-width:480px}
header,label{display:flex;justify-content:space-between;align-items:baseline}
header{color:#dcbfa6;font-size:.9rem}h1{font:3rem Georgia;margin:.5em 0}
button{font:inherit;border:0;border-radius:16px;color:#291a12;background:#ffb663;
width:100%;padding:1rem;margin:1rem 0 2rem;cursor:pointer}
input{accent-color:#ffb663;width:100%;height:44px;margin:4px 0 24px}
output{font-variant-numeric:tabular-nums}#status{color:#f0b29a}
</style>
<main>
<header>LOCAL CONTROL <span id="cell">Reading cell…</span></header>
<h1>Hearth</h1>
<form>
<button type="button" id="lamp" disabled>Connecting…</button>
<label for="level">Brightness <output id="l"></output></label>
<input id="level" type="range" min="1" max="100" disabled>
<label for="wind">Flicker <output id="w"></output></label>
<input id="wind" type="range" min="0" max="100" disabled>
<p role="status" id="status"></p>
</form>
<script>
const el=id=>document.getElementById(id);
let on=false, ready=false;
function draw(){
  el('lamp').textContent=on?'Turn off':'Turn on';
  el('l').value=el('level').value+'%';
  el('w').value=el('wind').value+'%';
}
async function sync(write=false){
  const opts=write?{method:'POST',body:new URLSearchParams({
    on:+on, level:el('level').value,wind:el('wind').value})}:{};
  try{
    const r=await fetch('/api',opts);
    if(!r.ok) throw Error();
    const data=await r.json();
    if(!ready || write){
      on=data.on;
      el('level').value=data.level;
      el('wind').value=data.wind;
      for(const input of document.querySelectorAll('input,button')) input.disabled=false;
      ready=true; draw();
    }
    el('cell').textContent=(data.mv/1000).toFixed(2)+' V';
    el('status').textContent=data.low?'Low battery · place on dock':'';
  }catch{
    ready=false;
    for(const input of document.querySelectorAll('input,button')) input.disabled=true;
    el('status').textContent='Connection lost. Check Wi-Fi or dock the candle.';
  }
}
el('lamp').onclick=()=>{on=!on; draw(); sync(true)};
for(const id of ['level','wind']){
  el(id).oninput=draw;
  el(id).onchange=()=>sync(true);
}
sync(); setInterval(()=>sync(),5000);
</script>
</main></html>)HTML";
