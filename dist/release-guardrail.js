/* F.4.6, HMS-2.1.7. Mirrors brm/guardrails.py; no server dependency. */
(function (global) {
  'use strict';
  const within = (v, lo, hi) => typeof v === 'number' && Number.isFinite(v) && v >= lo && v <= hi;
  const sameKeys = (o, keys) => Object.keys(o).sort().join('|') === [...keys].sort().join('|');
  const expected = {'Very high': .8, High: .6, Moderate: .4, Low: .2, 'Very low': 0};
  function checkRelease(p, results, previous = null, {acknowledged = false} = {}) {
    const cells = results.cells || [], old = previous === null ? [] : previous.cells || [];
    const threats = p.threats || {}, suitability = p.habitat_suitability || {}, sensitivity = p.sensitivity || {}, classes = p.risk_classes || [];
    let G1 = false, G2 = false, G3 = false, G4 = false, G5 = false, drift = null;
    try {
      G1 = within(p.k,.05,1) && within(p.z,1,5) && sameKeys(threats,['road','urban','agriculture']) &&
        Object.values(threats).every(v => within(v.weight,0,1) && within(v.max_distance_km,.5,15) && ['linear','exponential'].includes(v.decay)) &&
        Object.values(threats).reduce((a,v)=>a+v.weight,0)>0 && Object.keys(suitability).length>0 && sameKeys(sensitivity,Object.keys(suitability)) &&
        Object.values(suitability).every(v=>within(v,0,1)) && Object.values(sensitivity).every(v=>sameKeys(v,Object.keys(threats)) && Object.values(v).every(x=>within(x,0,1))) &&
        classes.length===5 && sameKeys(Object.fromEntries(classes.map(v=>[v.name,v.min])),Object.keys(expected)) && classes.every(v=>expected[v.name]===v.min);
    } catch (_) { G1=false; }
    try {
      const ids=cells.map(c=>c.cell_id), label=r=>Object.keys(expected).find(n=>r>=expected[n]);
      G2=cells.length>0 && ids.every(x=>typeof x==='string' && x.length>0) && new Set(ids).size===ids.length && cells.every(c=>{
        const {habitat_quality:q,degradation:d,risk_score:r,habitat_suitability:h}=c;
        return [q,d,r,h].every(x=>within(x,0,1)) && Math.abs(r-(1-q))<=1.000001e-6 && q<=h+1e-6 && c.risk_class===label(r) &&
          Object.prototype.hasOwnProperty.call(suitability,c.land_cover) && within(suitability[c.land_cover],0,1) && Math.abs(h-suitability[c.land_cover])<=1e-6;
      });
      const max=Math.max(0,...cells.map(c=>c.degradation)); G3=within(max,0,1) && max>0 && within(p.k,.25*max,max);
      const counts={}; cells.forEach(c=>counts[c.risk_class]=(counts[c.risk_class]||0)+1); G4=cells.length>0 && Math.max(...Object.values(counts))/cells.length<=.8;
      const oldMap=new Map(old.map(c=>[c.cell_id,c.risk_class]));
      const same=previous===null || (oldMap.size===old.length && old.length===ids.length && ids.every(id=>oldMap.has(id)));
      drift=previous===null || !same || !ids.length ? null : cells.filter(c=>oldMap.get(c.cell_id)!==c.risk_class).length/cells.length;
      G5=same && (previous===null || (drift!==null && (drift<.25 || acknowledged===true)));
    } catch (_) { G2=G3=G4=G5=false; drift=null; }
    const checks={G1:!!G1,G2:!!G2,G3:!!G3,G4:!!G4,G5:!!G5};
    return {status:Object.values(checks).every(Boolean)?'PASS':'BLOCK',checks,drift_fraction:drift,drift_acknowledged:acknowledged===true};
  }
  if (typeof module !== 'undefined' && module.exports) module.exports={checkRelease};
  if (global.BRM) global.BRM.checkRelease=checkRelease;
})(typeof window==='undefined'?globalThis:window);
