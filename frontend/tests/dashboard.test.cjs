const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const test = require("node:test");
const source = fs.readFileSync(path.join(__dirname, "..", "dashboard.js"), "utf8");
function createDashboard(get) {
  const nodes = new Map(), listeners = new Map();
  function node() { return { textContent:"", hidden:false, children:[], dataset:{}, classList:{contains:()=>false},
    replaceChildren(){this.children=[];this.textContent="";}, append(...items){this.children.push(...items);},
    setAttribute(){}, addEventListener(){} }; }
  const document = { readyState:"complete", querySelectorAll:()=>[], createElement:node,
    getElementById(id){if(!nodes.has(id))nodes.set(id,node());return nodes.get(id);} };
  const window = {addEventListener(name,fn){listeners.set(name,fn);}};
  vm.runInNewContext(source,{window,document,UdyamAPI:{get},Promise,Number,Intl,String,Date});
  return {window,nodes,listeners};
}
const summary = () => ({success:true,data:{counts:{saved_businesses:2,business_plans:4,financial_records:1},
  recent_plans:[{id:"p",title:"Plan",created_at:"2026-01-01T00:00:00Z",sections_recorded:2,sections_total:6}],
  updated_plans:[],recent_calculations:[],activity:[],
  latest_plan_financials:{plan_title:"Plan",required_investment:"125000",estimated_monthly_profit:null}}});
const profile = {success:true,data:{id:"user",full_name:"Test Account",preferred_language:"hi"}};
test("dashboard loads account-scoped summary and handles missing figures", async()=>{
  const calls=[];const {window,nodes}=createDashboard(async p=>{calls.push(p);return p==="users/me"?profile:summary();});
  await window.refreshDashboardData();
  assert.deepEqual(calls,["users/me","dashboard/summary"]);
  assert.equal(nodes.get("dashSavedBusinessCount").textContent,"2");
  assert.equal(nodes.get("dashPlanStatsCount").textContent,"4");
  assert.equal(nodes.get("dashPreferredLanguage").textContent,"Hindi");
  assert.match(nodes.get("dashFinancialInvestment").textContent,/1,25,000/);
  assert.equal(nodes.get("dashFinancialProfit").textContent,"Not available");
  assert.equal(nodes.get("dashRecentPlans").children.length,1);
  assert.equal(nodes.get("dashActivity").textContent,"No recorded activity yet.");
});
test("unauthorized and unavailable responses do not show invented counts",async()=>{
  const {window,nodes}=createDashboard(async()=>{const e=new Error();e.status=401;throw e;});
  await window.refreshDashboardData();assert.equal(nodes.get("dashSavedPlansCount").textContent,"Sign in to view");
  const failed=createDashboard(async p=>{if(p==="users/me")return profile;throw new Error("unavailable");});
  await failed.window.refreshDashboardData();
  assert.equal(failed.nodes.get("dashSavedBusinessCount").textContent,"Unavailable");
  assert.equal(failed.nodes.get("dashboardRetry").hidden,false);
});
test("refresh reads updated counts and clears private data on session change",async()=>{
  let count=1;const {window,nodes,listeners}=createDashboard(async p=>p==="users/me"?profile:
    {...summary(),data:{...summary().data,counts:{saved_businesses:count,business_plans:0}}});
  await window.refreshDashboardData();assert.equal(nodes.get("dashSavedBusinessCount").textContent,"1");
  count=3;await window.refreshDashboardData();assert.equal(nodes.get("dashSavedBusinessCount").textContent,"3");
  listeners.get("udyam:auth-changed")();assert.equal(nodes.get("dashSavedBusinessCount").textContent,"Sign in to view");
});


test("a response from a previous session cannot repopulate private dashboard data", async()=>{
  let finish;
  const {window,nodes,listeners}=createDashboard(async p=>{
    if(p==="users/me")return profile;
    return new Promise(resolve=>{finish=resolve;});
  });
  const loading=window.refreshDashboardData();
  await new Promise(resolve=>setImmediate(resolve));
  listeners.get("udyam:auth-changed")();
  finish(summary());await loading;
  assert.equal(nodes.get("dashSavedBusinessCount").textContent,"Sign in to view");
  assert.equal(nodes.get("dashAccountName").textContent,"Sign in to view");
});
