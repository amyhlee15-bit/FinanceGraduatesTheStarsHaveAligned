"""Original chiptune music and sound effects, synthesized in the browser.

Browsers only allow sound after the visitor clicks, so the music starts on the
first click anywhere on the page and then loops. A small MUSIC button in the
corner turns it on or off. Sound effects play for button clicks, choices,
turns, landing, and for each step of the launch animation (launch.py calls
window.parent.__voyage.sfx(...)).

The engine is installed once into the main Streamlit page, so the music keeps
playing across reruns and page changes.
"""
import json

ENGINE = r"""
(function(){
if (window.__voyage) return;
const V = window.__voyage = {on: true};
let ac = null, master = null, musicBus = null, timer = null, next = 0, step = 0;
function ctx(){
  if (!ac){
    ac = new (window.AudioContext || window.webkitAudioContext)();
    master = ac.createGain(); master.gain.value = .7; master.connect(ac.destination);
    musicBus = ac.createGain(); musicBus.gain.value = .55; musicBus.connect(master);
  }
  if (ac.state !== 'running') ac.resume();
  return ac;
}
V.ctx = ctx;
const hz = m => 440 * Math.pow(2, (m - 69) / 12);
function tone(t, f, type, vol, dur, bus){
  const o = ac.createOscillator(), g = ac.createGain();
  o.type = type; o.frequency.value = f;
  g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.0001, t + dur);
  o.connect(g).connect(bus || master); o.start(t); o.stop(t + dur + .02);
}
function sweep(t, f0, f1, dur, type, vol){
  const o = ac.createOscillator(), g = ac.createGain();
  o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + dur);
  g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.0001, t + dur);
  o.connect(g).connect(master); o.start(t); o.stop(t + dur + .02);
}
function noise(t, dur, vol, freq, q){
  const n = Math.floor(ac.sampleRate * dur), buf = ac.createBuffer(1, n, ac.sampleRate), d = buf.getChannelData(0);
  for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1;
  const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain();
  s.buffer = buf; f.type = 'bandpass'; f.frequency.value = freq; f.Q.value = q || 1;
  g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.0001, t + dur);
  s.connect(f).connect(g).connect(master); s.start(t); s.stop(t + dur);
}
// ---- music: A minor / F / C / G arpeggio loop with bass and hi-hat
const prog = [[57,[0,3,7,12]],[53,[0,4,7,12]],[48,[0,4,7,12]],[55,[0,4,7,12]]];
const pat = [0,1,2,3,2,1,2,3], sd = 60/118/2;
function sched(){
  while (next < ac.currentTime + .2){
    const ch = prog[Math.floor(step/8) % 4];
    tone(next, hz(ch[0] + 12 + ch[1][pat[step % 8]]), 'square', .05, sd*.9, musicBus);
    if (step % 4 === 0) tone(next, hz(ch[0] - 12), 'triangle', .22, sd*3.5, musicBus);
    if (step % 16 === 14) tone(next, hz(ch[0] + 24 + ch[1][2]), 'square', .03, sd*2, musicBus);
    next += sd; step++;
  }
}
V.startMusic = function(){ ctx(); if (timer) return; next = ac.currentTime + .05; timer = setInterval(sched, 25); ui(); };
V.stopMusic = function(){ if (timer) clearInterval(timer); timer = null; ui(); };
V.playing = () => !!timer;
// ---- sound effects
V.sfx = function(kind){
  if (!ac) return; ctx(); const t = ac.currentTime;
  switch (kind){
    case 'blip':   tone(t, hz(84), 'square', .05, .06); break;
    case 'select': [72,76,79,84].forEach((m,i) => tone(t + i*.07, hz(m), 'square', .07, .14)); break;
    case 'step':   noise(t, .05, .25, 260, 2); break;
    case 'door':   sweep(t, 420, 110, .3, 'sawtooth', .07); noise(t + .28, .08, .3, 180, 1); break;
    case 'beep':   tone(t, hz(81), 'square', .08, .18); break;
    case 'go':     tone(t, hz(93), 'square', .09, .4); break;
    case 'launch': noise(t, 2.8, .5, 120, .7); sweep(t, 70, 520, 2.8, 'sawtooth', .05); break;
    case 'thrust': noise(t, 1.1, .3, 140, .7); break;
    case 'thud':   noise(t, .35, .6, 90, 1); tone(t, 55, 'triangle', .25, .35); break;
    case 'whoosh': noise(t, .45, .25, 1400, .8); sweep(t, 220, 880, .35, 'triangle', .07); break;
    case 'land':   [60,64,67,72,76,79,84].forEach((m,i) => tone(t + i*.09, hz(m), 'square', .07, .22)); tone(t + .7, hz(88), 'square', .07, .6); break;
  }
};
// ---- floating MUSIC button
const btn = document.createElement('button');
btn.id = 'voyage-music';
btn.style.cssText = "position:fixed;right:18px;bottom:18px;z-index:999999;font-family:'Press Start 2P',monospace;font-size:11px;padding:10px 12px;background:#2a2260;color:#fdd08a;border:3px solid #fcc47a;cursor:pointer";
function ui(){ btn.textContent = !V.on ? 'MUSIC: OFF' : (timer ? 'MUSIC: ON' : 'MUSIC: TAP TO START'); }
btn.addEventListener('click', e => {
  e.stopPropagation(); ctx();
  V.on = !(V.on && timer);
  if (V.on) V.startMusic(); else V.stopMusic();
});
document.body.appendChild(btn); ui();
// first click anywhere starts the music
document.addEventListener('pointerdown', e => { if (e.target === btn) return; ctx(); if (V.on && !timer) V.startMusic(); }, true);
// click sounds
document.addEventListener('click', e => {
  const b = e.target.closest('button');
  if (b && b !== btn){
    const tx = (b.innerText || '').trim();
    if (/^Choose Captain/.test(tx)) V.sfx('select');
    else if (/^Begin the voyage/.test(tx)) V.sfx('go');
    else if (/^Next turn/.test(tx)) V.sfx('whoosh');
    else if (/^Land$/.test(tx)) V.sfx('whoosh');
    else V.sfx('blip');
    return;
  }
  if (e.target.closest('label, [role="option"], [data-testid="stSidebarNavLink"], a')) V.sfx('blip');
}, true);
})();
"""

# A zero-height component whose only job is to install ENGINE into the main page.
INSTALLER = (
    "<script>(function(){try{var P=window.parent;if(P.__voyage)return;"
    "var s=P.document.createElement('script');s.textContent=" + json.dumps(ENGINE).replace("</", "<\\/") +
    ";P.document.head.appendChild(s);}catch(e){console.log('voyage sound unavailable',e)}})();</script>"
)
