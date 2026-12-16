const test=require("node:test"),assert=require("node:assert/strict"),path=require("node:path");
const api=require(path.resolve(__dirname,"../udyam-times-editions.js"));
const ms=s=>Date.parse(s);
test("edition boundaries and countdown use IST across midnight",()=>{
 assert.deepEqual(api.next(ms("2026-12-16T01:29:59Z")),{at:ms("2026-12-16T01:30:00Z"),kind:"morning"});
 assert.equal(api.remaining(ms("2026-12-16T01:30:00Z"),ms("2026-12-16T01:29:59Z")),"00:00:01");
 assert.equal(api.next(ms("2026-12-16T01:30:00Z")).kind,"evening");
 assert.equal(api.next(ms("2026-12-16T13:30:00Z")).at,ms("2026-12-17T01:30:00Z"));
 assert.equal(api.next(ms("2026-12-15T19:00:00Z")).at,ms("2026-12-16T01:30:00Z"));
 assert.equal(api.delayed("2026-12-16T01:00:00Z",ms("2026-12-16T02:10:00Z")),true);
 assert.equal(api.delayed("2026-12-16T01:35:00Z",ms("2026-12-16T02:10:00Z")),false);
 for(const l of ["en","hi","ur","mr"])assert.ok(api.label(0,l)&&api.label(1,l));
});
