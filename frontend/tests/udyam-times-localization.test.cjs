const test=require("node:test");
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const root=process.env.UDYAM_PROJECT_ROOT||path.resolve(__dirname,"../..");
const read=name=>JSON.parse(fs.readFileSync(path.join(root,"frontend/assets",name),"utf8").replace(/^\uFEFF/,""));
const local=require(path.join(root,"frontend/udyam-times-localization.js"));
const news=read("udyam-times.json").articles;
const cache=read("udyam-times-localization.json");
local.setCache(cache);
test("existing genuine releases have explicitly classified translations",()=>{
  const reviewed=news.filter(a=>cache.articles[a.id]);
  for(const lang of local.languages){
    const rows=reviewed.map(a=>local.title(a,lang));
    assert.ok(rows.some(Boolean),lang);
    assert.ok(rows.filter(Boolean).every(r=>["original","pib_official","machine_translation"].includes(r.kind)));
  }
  assert.ok(reviewed.some(a=>local.title(a,"en")?.kind==="pib_official"));
  assert.ok(reviewed.some(a=>local.title(a,"ur")?.kind==="pib_official"));
  assert.ok(reviewed.some(a=>local.title(a,"mr")?.kind==="machine_translation"));
  for(const a of news)for(const lang of local.languages){const value=local.title(a,lang);if(value)assert.ok(["original","pib_official","machine_translation"].includes(value.kind));}
});
test("original binding and explicit fallback protect changed articles",()=>{
  const a=news.find(a=>cache.articles[a.id]),changed={...a,title:a.title+" changed"};
  assert.equal(local.title(changed,"en"),null);
  assert.equal(local.title(changed,"en",true).text,changed.title);
  assert.equal(local.title({...a,source_url:"https://example.com"},"en"),null);
  assert.equal(local.summary(a,"en"),null);
});
test("official links and cached text are constrained",()=>{
  assert.equal(local.officialUrl("https://pib.gov.in.evil.test/PressReleasePage.aspx?PRID=1"),"");
  assert.equal(local.officialUrl("javascript:alert(1)"),"");
  assert.equal(local.text("<script>bad</script>","en","hi"),null);
  assert.equal(local.text("missing","en","hi"),null);
  for(const entry of Object.values(cache.articles))for(const v of Object.values(entry.variants)){
    assert.ok(local.officialUrl(v.source_url));
    assert.equal(v.kind,"pib_official");
  }
});
test("budget and impact editorial translations retain amounts",()=>{
  const budget=read("udyam-times-budget.json").editions[0].announcements;
  const a=read("udyam-times-impact.json").analyses[0];
  const fields=[...budget.flatMap(x=>[x.title,x.summary,...Object.values(x.impact)]),
    a.facts.announcement,a.facts.region,a.interpretation.why_it_matters,a.interpretation.who_may_be_affected,
    ...a.interpretation.sectors,...a.interpretation.opportunities,...a.interpretation.risks,...a.interpretation.next_steps];
  for(const s of fields)for(const lang of ["hi","ur","mr"])assert.ok(local.text(s,"en",lang),lang+" "+s);
  const amount=budget.find(x=>x.id==="sme").summary;
  for(const lang of ["hi","ur","mr"])assert.ok(local.text(amount,"en",lang).text.includes("₹10,000"));
});


test("new uncached article headline and summary can use the reviewed local machine-translation cache",()=>{
  const article={id:"new-release",source_url:"https://pib.gov.in/PressReleasePage.aspx?PRID=123",title:"New rural food processing support for 2,000 units",summary:"Support announced for 2,000 units.",source_language:"en"};
  local.setCache({schema_version:1,articles:{},editorial:{
    [article.title]:{source_language:"en",translations:{hi:{text:"नई ग्रामीण खाद्य प्रसंस्करण सहायता 2,000 इकाइयों के लिए",kind:"machine_translation",review_status:"unreviewed"}}},
    [article.summary]:{source_language:"en",translations:{hi:{text:"2,000 इकाइयों के लिए सहायता घोषित।",kind:"machine_translation",review_status:"unreviewed"}}}
  }});
  assert.equal(local.title(article,"hi").kind,"machine_translation");
  assert.equal(local.title(article,"hi").text,"नई ग्रामीण खाद्य प्रसंस्करण सहायता 2,000 इकाइयों के लिए");
  assert.equal(local.title(article,"en").text,article.title);
  assert.equal(local.summary(article,"hi").kind,"machine_translation");
  assert.equal(local.summary(article,"en").text,article.summary);
  assert.equal(local.title(article,"mr"),null);
});
