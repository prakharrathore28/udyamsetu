const test=require("node:test");
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const budget=require("../udyam-times.js").budget;
const data=JSON.parse(fs.readFileSync(path.join(__dirname,"../assets/udyam-times-budget.json"),"utf8"));
test("reviewed editions and comparable estimates",()=>{
  const e=budget.edition(data.editions[0]);
  assert.equal(e.allocations.length,4);
  const a=budget.allocation(e.allocations[0],e.year);
  assert.equal(a.current,130561.38);
  assert.equal(a.previous,127290.16);
  assert.ok(Math.abs(a.percent-(130561.38-127290.16)/127290.16*100)<1e-9);
  assert.equal(budget.edition(data.editions[1]).announcements.length,0);
});
test("invalid units, dates and zero bases are handled",()=>{
  const a=data.editions[0].allocations[0];
  assert.equal(budget.allocation({...a,estimate:"RE"}, "2026-27").comparable,false);
  assert.equal(budget.allocation({...a,estimate:"Actual",previous_estimate:"Actual"}, "2026-27").comparable,true);
  assert.equal(budget.allocation({...a,unit:"USD"},"2026-27"),null);
  assert.equal(budget.allocation({...a,current:-1},"2026-27"),null);
  assert.equal(budget.allocation({...a,previous_year:"2023-24"},"2026-27").comparable,false);
  assert.equal(budget.allocation({...a,previous:0},"2026-27").percent,null);
  assert.equal(budget.validYear("2026-29"),false);
});
test("state content and unsupported policy claims fail closed",()=>{
  const e=data.editions[0];
  assert.equal(budget.edition({...e,announcements:[{...e.announcements[0],status:"approved"}]}).announcements.length,0);
  assert.equal(budget.edition({...data.editions[2],allocations:e.allocations}).allocations.length,0);
  assert.equal(budget.safeUrl("https://finance.mp.gov.in.evil.test/"),"");
  assert.equal(budget.safeUrl("javascript:alert(1)"),"");
});
test("all interface languages have budget labels",()=>{
  for(const lang of ["en","hi","ur","mr"])for(const key of ["title","year","sector","noCompare","metadata","plan"])assert.ok(budget.tr(key,lang));
});
