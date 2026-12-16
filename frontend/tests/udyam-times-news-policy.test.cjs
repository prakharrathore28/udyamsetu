const test=require('node:test');
const assert=require('node:assert/strict');
const path=require('node:path');
const root=process.env.UDYAM_PROJECT_ROOT||path.resolve(__dirname,'../..');
const p=require(path.join(root,'frontend/udyam-times-news-policy.js'));
const now=Date.parse('2026-12-15T18:00:00Z');
const item=(id,hours)=>({id,published_at:new Date(now-hours*3600000).toISOString(),publication_date_status:'provided_in_feed'});
test('publication age, fallback and archive never use ingestion time',()=>{
 const a=item('a',2),b=item('b',48),c=item('c',100),d=item('d',200),u={id:'u',feed_observed_at:new Date(now).toISOString()};
 assert.deepEqual([a,b,c,d,u].map(x=>p.bucket(x,now)),['24h','72h','week','archive','undated']);
 assert.deepEqual(p.front([d,b,u,a],now).map(x=>x.id),['a']);
 assert.deepEqual(p.front([d,b,u],now).map(x=>x.id),['b']);
 assert.equal(p.bucket(item('future',-1),now),'undated');
 assert.equal(p.matches(d,'archive','',now),true);
 assert.equal(p.matches(u,'72h','',now),false);
});
test('IST calendar days and geographic filters are separate',()=>{
 const a=item('a',2);a.geography='madhya_pradesh';
 assert.equal(p.relative(a,'en',now),'Today');
 assert.equal(p.matches(a,'today','madhya_pradesh',now),true);
 assert.equal(p.matches(a,'today','national',now),false);
 for(const lang of ['en','hi','ur','mr'])assert.ok(p.label(12,lang));
});

test("freshness labels match their documented positions",()=>{
 assert.equal(p.label(12,"en"),"No recent verified news");
 assert.match(p.label(13,"en"),/assumes IST/);
 assert.equal(p.label(14,"en"),"Undated source headlines");
 assert.equal(p.label(15,"en"),"Sector coverage");
 assert.equal(p.label(16,"en"),"72-hour fallback");
});
