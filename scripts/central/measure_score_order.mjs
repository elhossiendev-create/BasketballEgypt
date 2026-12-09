// Measures that each team's score sits inside that team's own block (geometry, real browser).
// Driven by scripts/central/check_score_order.py.
import { readFileSync, writeFileSync } from 'node:fs';
const [, , listPath, outPath, poolArg] = process.argv;
const PORT = process.env.CDP_PORT || '9333';
const list = JSON.parse(readFileSync(listPath, 'utf8'));
const POOL = Math.max(1, parseInt(poolArg || '6', 10));
const base = 'http://127.0.0.1:' + PORT;
const EXPR = `(function(){
  function pick(r){return {l:Math.round(r.left), r:Math.round(r.right), t:Math.round(r.top), b:Math.round(r.bottom)};}
  var out=[];
  var cards=[].slice.call(document.querySelectorAll('div.vs')).filter(function(d){
    var b=d.getBoundingClientRect(); return b.width>0 && b.height>0;
  });
  for(var i=0;i<cards.length && out.length<2;i++){
    var d=cards[i];
    var blocks=[].slice.call(d.children).filter(function(el){return el.classList && el.classList.contains('tb');});
    if(blocks.length!==2) continue;
    var rec={path:location.pathname, blocks:[]};
    for(var k=0;k<2;k++){
      var blk=blocks[k];
      var nm=blk.querySelector('.tl'), sv=blk.querySelector('.sv');
      if(!nm||!sv) { rec.error='block without name or score'; break; }
      var rb=pick(blk.getBoundingClientRect()), rn=pick(nm.getBoundingClientRect()), rs=pick(sv.getBoundingClientRect());
      rec.blocks.push({name:nm.textContent.trim(), score:sv.textContent.trim(), blk:rb, name_:rn, sc:rs,
        inside: rs.l>=rb.l-2 && rs.r<=rb.r+2, dx: Math.round(Math.abs((rs.l+rs.r)/2-(rn.l+rn.r)/2))});
    }
    if(rec.blocks.length===2) out.push(rec);
  }
  return JSON.stringify({path:location.pathname, items:out});
})()`;
async function worker(queue, results) {
  const t = await (await fetch(base + '/json/new?' + encodeURIComponent('about:blank'), { method: 'PUT' })).json();
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.onopen = r);
  let id = 0; const pending = new Map();
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } };
  const send = (method, params = {}) => new Promise(res => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({ id: i, method, params })); });
  await send('Page.enable');
  while (queue.length) {
    const item = queue.shift();
    let value = null, err = null;
    try {
      await send('Page.navigate', { url: item.url });
      for (let i = 0; i < 60; i++) {
        const s = await send('Runtime.evaluate', { expression: 'document.readyState', returnByValue: true });
        if (s.result && s.result.result && s.result.result.value === 'complete') break;
        await new Promise(r => setTimeout(r, 40));
      }
      const r = await send('Runtime.evaluate', { expression: EXPR, returnByValue: true });
      value = r.result && r.result.result ? r.result.result.value : null;
    } catch (e) { err = e.message; }
    results.push({ url: item.url, expect: item.expect || null, value, error: err });
  }
  ws.close();
}
const queue = list.slice(); const results = [];
await Promise.all(Array.from({ length: POOL }, () => worker(queue, results)));
writeFileSync(outPath, JSON.stringify(results));
process.exit(0);
