/* Source-reviewed editorial context for Udyam Times. No provider calls or writes. */
(function (root, factory) {
  const api = factory(root);
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.UdyamTimesImpact = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function (root) {
  "use strict";
  const labels = {
    en: ["Business Impact Analysis","Official facts","Editorial interpretation","Why it matters","Who may be affected","Sectors","Potential opportunities","Risks and challenges","Practical next steps","Related schemes","Related business ideas","Policy status","Region","Effective date","Funding","Eligibility","Application instructions","Source","Published","Review status","Source reviewed","Insufficient verified source information for an analysis.","Not verified","Explore related business ideas","Calculate startup investment","Estimate monthly profit","Explore government schemes","Create a business plan","Loading references…","References unavailable. Retry","No matching references available.","Related by topic only; eligibility is not confirmed.","Not assessed","Proposed","Announced","Approved","Operational","Editorial text is in English; the article remains in its original language."],
    hi: ["व्यवसाय प्रभाव विश्लेषण","आधिकारिक तथ्य","संपादकीय व्याख्या","यह क्यों महत्वपूर्ण है","कौन प्रभावित हो सकता है","क्षेत्र","संभावित अवसर","जोखिम और चुनौतियां","व्यावहारिक अगले कदम","संबंधित योजनाएं","संबंधित व्यवसाय विचार","नीति की स्थिति","क्षेत्रीय दायरा","प्रभावी तिथि","वित्तपोषण","पात्रता","आवेदन निर्देश","स्रोत","प्रकाशित","समीक्षा स्थिति","स्रोत की समीक्षा की गई","विश्लेषण के लिए पर्याप्त सत्यापित स्रोत जानकारी नहीं है।","सत्यापित नहीं","संबंधित व्यवसाय देखें","शुरुआती निवेश की गणना","मासिक लाभ का अनुमान","सरकारी योजनाएं देखें","व्यवसाय योजना बनाएं","संदर्भ लोड हो रहे हैं…","संदर्भ उपलब्ध नहीं। पुनः प्रयास करें","कोई संबंधित संदर्भ उपलब्ध नहीं।","केवल विषय से संबंधित; पात्रता की पुष्टि नहीं।","आकलन नहीं","प्रस्तावित","घोषित","स्वीकृत","संचालित","संपादकीय पाठ अंग्रेज़ी में है; लेख मूल भाषा में है।"],
    ur: ["کاروباری اثرات کا تجزیہ","سرکاری حقائق","ادارتی تشریح","یہ کیوں اہم ہے","کون متاثر ہو سکتا ہے","شعبے","ممکنہ مواقع","خطرات اور مشکلات","عملی اگلے اقدامات","متعلقہ اسکیمیں","متعلقہ کاروباری خیالات","پالیسی کی حیثیت","علاقہ","مؤثر تاریخ","فنڈنگ","اہلیت","درخواست کی ہدایات","ماخذ","اشاعت","جائزے کی حیثیت","ماخذ کا جائزہ لیا گیا","تجزیے کے لیے کافی تصدیق شدہ معلومات نہیں۔","تصدیق نہیں ہوئی","متعلقہ کاروبار دیکھیں","ابتدائی سرمایہ کا حساب","ماہانہ منافع کا اندازہ","سرکاری اسکیمیں دیکھیں","کاروباری منصوبہ بنائیں","حوالے لوڈ ہو رہے ہیں…","حوالے دستیاب نہیں۔ دوبارہ کوشش کریں","کوئی متعلقہ حوالہ دستیاب نہیں۔","صرف موضوع سے متعلق؛ اہلیت کی تصدیق نہیں۔","جائزہ نہیں لیا گیا","مجوزہ","اعلان شدہ","منظور شدہ","فعال","ادارتی متن انگریزی میں ہے؛ مضمون اصل زبان میں ہے۔"],
    mr: ["व्यवसाय परिणाम विश्लेषण","अधिकृत तथ्ये","संपादकीय अर्थ","हे महत्त्वाचे का","कोण प्रभावित होऊ शकते","क्षेत्रे","संभाव्य संधी","धोके व आव्हाने","व्यावहारिक पुढील पावले","संबंधित योजना","संबंधित व्यवसाय कल्पना","धोरणाची स्थिती","प्रदेश","प्रभावी तारीख","निधी","पात्रता","अर्ज सूचना","स्रोत","प्रकाशित","पुनरावलोकन स्थिती","स्रोताचे पुनरावलोकन केले","विश्लेषणासाठी पुरेशी सत्यापित माहिती नाही.","सत्यापित नाही","संबंधित व्यवसाय पाहा","प्रारंभिक गुंतवणूक मोजा","मासिक नफ्याचा अंदाज","सरकारी योजना पाहा","व्यवसाय आराखडा तयार करा","संदर्भ लोड होत आहेत…","संदर्भ उपलब्ध नाहीत. पुन्हा प्रयत्न करा","संबंधित संदर्भ उपलब्ध नाहीत.","केवळ विषयाशी संबंधित; पात्रता निश्चित नाही.","मूल्यांकन नाही","प्रस्तावित","घोषित","मंजूर","कार्यरत","संपादकीय मजकूर इंग्रजीत आहे; लेख मूळ भाषेत आहे."]
  };
  const keys = ["title","facts","editorial","why","who","sectors","opportunities","risks","steps","schemes","ideas","policy","region","effective","funding","eligibility","application","source","published","review","reviewed","insufficient","unverified","exploreIdeas","investment","profit","exploreSchemes","plan","loading","referenceError","noReferences","topical","not_assessed","proposed","announced","approved","operational","englishNote"];
  const label = key => {
    const index = keys.indexOf(key);
    return (labels[root.document?.documentElement.lang] || labels.en)[index] || labels.en[index] || "";
  };
  const slug = x => typeof x === "string" && /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(x) && x.length <= 100;
  const uuid = x => typeof x === "string" && /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(x);
  const date = x => typeof x === "string" && /^\d{4}-\d{2}-\d{2}$/.test(x) && !Number.isNaN(Date.parse(x)) && new Date(x).toISOString().slice(0,10) === x;
  const text = x => typeof x === "string" && x.trim().length > 0 && x.length <= 1200 ? x.trim() : "";
  const list = x => Array.isArray(x) ? x.slice(0,12).map(text).filter(Boolean) : [];
  const slugs = x => Array.isArray(x) ? [...new Set(x.slice(0,12).filter(slug))] : [];
  function releaseId(value) {
    try {
      const u = new URL(value);
      if (u.protocol !== "https:" || !["pib.gov.in","www.pib.gov.in"].includes(u.hostname) ||
          u.username || u.password || u.port || !/^\/PressRelease(?:Iframe)?Page\.aspx$/i.test(u.pathname)) return "";
      return /^\d+$/.test(u.searchParams.get("PRID") || "") ? u.searchParams.get("PRID") : "";
    } catch (_) { return ""; }
  }
  function governmentUrl(value) {
    try {
      const u = new URL(value);
      return u.protocol === "https:" && u.hostname.endsWith(".gov.in") && !u.username && !u.password && !u.port ? u.href : "";
    } catch (_) { return ""; }
  }
  function analysisFor(record, article) {
    if (!record || !article || record.article_id !== article.id || record.source_id !== article.source_id ||
        record.review_status !== "source_reviewed" || !date(record.review_date) || !date(record.publication_date) ||
        !releaseId(record.source_url) || releaseId(record.source_url) !== releaseId(article.source_url) ||
        !text(record.facts?.announcement) || !text(record.interpretation?.why_it_matters)) return null;
    const f = record.facts, e = record.interpretation;
    return {
      source_url: record.source_url, publication_date: record.publication_date, review_date: record.review_date,
      facts: {announcement:text(f.announcement), policy_status:["proposed","announced","approved","operational"].includes(f.policy_status) ? f.policy_status : "not_assessed",
        region:text(f.region), effective_date:date(f.effective_date) ? f.effective_date : "", funding:text(f.funding),
        eligibility:text(f.eligibility), application_instructions:text(f.application_instructions), application_url:governmentUrl(f.application_url)},
      interpretation: {why_it_matters:text(e.why_it_matters), who_may_be_affected:text(e.who_may_be_affected),
        sectors:list(e.sectors), opportunities:list(e.opportunities), risks:list(e.risks), next_steps:list(e.next_steps)},
      business_slugs:slugs(record.business_slugs), scheme_slugs:slugs(record.scheme_slugs)
    };
  }
  function resolveBusinesses(records, wanted) {
    if (!Array.isArray(records)) return [];
    return records.filter(r => r && uuid(r.id) && slug(r.slug) && text(r.name) && wanted.includes(r.slug))
      .map(r => ({id:r.id, slug:r.slug, name:text(r.name)}));
  }
  function resolveSchemes(records, wanted) {
    if (!Array.isArray(records)) return [];
    return records.filter(r => r && slug(r.slug) && text(r.name) && wanted.includes(r.slug))
      .map(r => ({slug:r.slug, name:text(r.name)}));
  }
  let snapshot = [], activeArticle = null, activeOriginal = false, loading = null, loaded = false;
  async function load() {
    if (loading) return loading;
    loading = (async () => {
      try {
        const response = await root.fetch(new URL("./frontend/assets/udyam-times-impact.json",root.document.baseURI), {credentials:"same-origin",cache:"no-store"});
        if (!response.ok) throw Error();
        const data = JSON.parse((await response.text()).replace(/^\uFEFF/,""));
        if (data.schema_version !== 1 || !Array.isArray(data.analyses)) throw Error();
        snapshot = data.analyses; loaded = true;
      } catch (_) { loaded = false; }
    })().finally(() => { loading = null; });
    return loading;
  }
  function el(tag, cls, value) {
    const node = root.document.createElement(tag);
    if (cls) node.className = cls;
    if (value) node.textContent = value;
    return node;
  }
  function go(view, focusId) {
    const dialog = root.document.getElementById("ut-dialog");
    if (dialog?.open) dialog.close();
    root.switchView?.(view);
    if (focusId) root.document.getElementById(focusId)?.focus();
  }
  function action(labelText, fn) {
    const b = el("button","min-h-10 rounded-lg border border-emerald-300 bg-white px-3 py-2 text-xs font-bold text-[#14532D] hover:bg-emerald-50",labelText);
    b.type = "button"; b.addEventListener("click",fn); return b;
  }
  function field(parent, name, value) {
    const row = el("div","rounded-xl border border-emerald-100 bg-white p-3");
    row.append(el("dt","text-xs font-bold text-[#14532D]",name),el("dd","mt-1 text-sm leading-6 text-slate-700",value || label("unverified")));
    parent.append(row);
  }
  function render(article, original=false) {
    activeArticle = article; activeOriginal = original;
    const panel = root.document.getElementById("ut-impact-panel"), related = root.document.getElementById("ut-related");
    if (!panel || !related) return;
    panel.replaceChildren(); related.replaceChildren();
    panel.append(el("h3","font-serif text-xl font-bold text-[#14532D]",label("title")));
    const record = snapshot.find(r => r?.article_id === article?.id);
    const a = analysisFor(record, article);
    if (!a) {
      panel.append(el("p","mt-2 text-sm text-slate-700",label("insufficient")));
      if (!loaded) panel.append(action(label("referenceError"),async () => { await load(); render(article); }));
      return;
    }
    if (!original && root.document.documentElement.lang!=="en") panel.append(el("p","mt-2 text-xs text-slate-600",root.UdyamTimesLocalization?.label("machine",root.document.documentElement.lang)||""));
    panel.append(el("h4","mt-4 text-sm font-bold text-[#14532D]",label("facts")));
    const facts = el("dl","mt-2 grid gap-3 sm:grid-cols-2");
    const local = value => {
      if (!value || original) return value;
      const l=root.UdyamTimesLocalization, lang=root.document.documentElement.lang;
      const v=l?.text(value,"en",lang);
      return v ? v.text + (v.kind==="machine_translation" ? " · "+l.label("machine",lang) : "") : l?.label("unavailable",lang) || "";
    };
    field(facts,label("facts"),local(a.facts.announcement));
    field(facts,label("policy"),label(a.facts.policy_status));
    field(facts,label("region"),local(a.facts.region)); field(facts,label("effective"),a.facts.effective_date);
    field(facts,label("funding"),local(a.facts.funding)); field(facts,label("eligibility"),local(a.facts.eligibility));
    field(facts,label("application"),local(a.facts.application_instructions));
    panel.append(facts);
    const link = el("a","mt-2 inline-block text-sm font-bold text-[#14532D] underline",label("source")+" · "+label("published")+": "+a.publication_date);
    link.href = a.source_url; link.target = "_blank"; link.rel = "noopener noreferrer"; panel.append(link);
    if (a.facts.application_url) {
      const application = el("a","mt-2 block text-sm font-bold text-[#14532D] underline",label("application"));
      application.href = a.facts.application_url; application.target = "_blank"; application.rel = "noopener noreferrer"; panel.append(application);
    }
    panel.append(el("p","mt-2 text-xs text-slate-600",label("review")+": "+label("reviewed")+" · "+record.review_date));
    panel.append(el("h4","mt-4 text-sm font-bold text-amber-900",label("editorial")));
    
    const editorial = el("dl","mt-2 grid gap-3 sm:grid-cols-2"), e = a.interpretation;
    [["why",e.why_it_matters],["who",e.who_may_be_affected],["sectors",e.sectors],
      ["opportunities",e.opportunities],["risks",e.risks],["steps",e.next_steps]].forEach(([k,v]) => field(editorial,label(k),Array.isArray(v) ? v.map(local).join("; ") : local(v)));
    panel.append(editorial);
    related.append(action(label("investment"),() => go("planner","inpEquipmentCost")),
      action(label("profit"),() => go("planner","inpRevenue")),
      action(label("plan"),() => { go("plans"); const p=root.document.getElementById("manualPlanDetails"); if(p) p.open=true; }));
    function referenceButton(kind, wanted) {
      if (!wanted.length) return;
      const output = el("div","w-full space-y-2"), button = action(label(kind === "business" ? "exploreIdeas" : "exploreSchemes"),async () => {
        button.disabled=true; output.replaceChildren(el("p","text-xs text-slate-600",label("loading")));
        try {
          const response = await root.UdyamAPI.get(kind === "business" ? "businesses?limit=100&offset=0" : "schemes?limit=100&offset=0");
          const data = response?.data;
          if (!data || !Array.isArray(data.items)) throw Error();
          const items = kind === "business" ? resolveBusinesses(data.items,wanted) : resolveSchemes(data.items,wanted);
          output.replaceChildren();
          if (!items.length) output.append(el("p","text-xs text-slate-600",label("noReferences")));
          if (kind === "scheme" && items.length) output.append(el("p","text-xs text-slate-600",label("topical")));
          items.forEach(item => output.append(action(item.name,() => {
            if (kind === "scheme") { go("schemes"); return; }
            go("recommendations");
            const search = root.document.getElementById("recSearchInput"), category = root.document.getElementById("recCatSelect");
            if (search) search.value=item.name;
            if (category) category.value="All";
            ["recMinInvestment","recMaxInvestment"].forEach(id => { const n=root.document.getElementById(id); if(n) n.value=""; });
            root.applyRecFilters?.();
          })));
        } catch (_) { output.replaceChildren(el("p","text-xs text-rose-800",label("referenceError"))); }
        finally { button.disabled=false; }
      });
      related.append(button,output);
    }
    referenceButton("business",a.business_slugs); referenceButton("scheme",a.scheme_slugs);
  }
  function refresh() { if (activeArticle && root.document?.getElementById("ut-dialog")?.open) render(activeArticle,activeOriginal); }
  return {load, render, refresh, analysisFor, releaseId, governmentUrl, resolveBusinesses, resolveSchemes, label, keys};
});

if (typeof document !== "undefined") {
(() => {
"use strict";
const np=window.UdyamTimesNewsPolicy;
const nl=i=>np.label(i,lang());
const categories=[
["budgets",["Union & State Budgets","केंद्रीय और राज्य बजट","مرکزی اور ریاستی بجٹ","केंद्रीय व राज्य अर्थसंकल्प"]],
["agriculture",["Agriculture & Farmers","कृषि और किसान","زراعت اور کسان","शेती व शेतकरी"]],
["dairy",["Dairy & Livestock","डेयरी और पशुपालन","ڈیری اور مویشی","दुग्धव्यवसाय व पशुधन"]],
["poultry",["Poultry & Fisheries","कुक्कुट और मत्स्य पालन","مرغ بانی اور ماہی گیری","कुक्कुटपालन व मत्स्यव्यवसाय"]],
["mandi",["Mandi, MSP & Commodities","मंडी, एमएसपी और जिंस","منڈی، ایم ایس پی اور اجناس","बाजारभाव, हमीभाव व वस्तू"]],
["food",["Food Processing","खाद्य प्रसंस्करण","فوڈ پروسیسنگ","अन्न प्रक्रिया उद्योग"]],
["msme",["MSME & Manufacturing","एमएसएमई और विनिर्माण","ایم ایس ایم ای اور مینوفیکچرنگ","एमएसएमई व उत्पादन"]],
["retail",["Retail & Rural Entrepreneurship","खुदरा और ग्रामीण उद्यम","ریٹیل اور دیہی کاروبار","किरकोळ व ग्रामीण उद्यम"]],
["banking",["Banking, Loans & Tax","बैंकिंग, ऋण और कर","بینکاری، قرض اور ٹیکس","बँकिंग, कर्ज व कर"]],
["weather",["Weather & Farm Advisories","मौसम और कृषि सलाह","موسم اور زرعی مشورے","हवामान व कृषी सल्ले"]],
["trade",["Export & Import","निर्यात और आयात","برآمدات اور درآمدات","निर्यात व आयात"]],
["technology",["Technology, Machinery & Energy","तकनीक, मशीनरी और ऊर्जा","ٹیکنالوجی، مشینری اور توانائی","तंत्रज्ञान, यंत्रसामग्री व ऊर्जा"]],
["regional",["State & District News","राज्य और जिला समाचार","ریاست اور ضلع کی خبریں","राज्य व जिल्हा बातम्या"]],
["stories",["Entrepreneur Stories","उद्यमी कहानियां","کاروباری کہانیاں","उद्योजकांच्या कथा"]]
, ...Object.keys(np.sectors).map(id=>[id,["en","hi","ur","mr"].map(l=>np.sectorLabel(id,l))])
];
const marketCopy={
en:{title:"Agricultural Market Intelligence",intro:"Observed mandi prices, announced MSP, weather and livestock data are kept as separate information types.",market:"Observed mandi prices",crop:"Commodity",state:"State",district:"District",marketName:"Mandi",min:"Minimum",max:"Maximum",modal:"Modal",unit:"Unit",observed:"Observation date",fetched:"Fetched at",lastMarketUpdate:"Last successful market update",filter:"Filter",noMarket:"No verified mandi price records are available. The official dataset has no API listed for this resource; prices are not estimated.",stale:"Showing the last successful market snapshot; it is stale.",msp:"Minimum Support Price (MSP)",season:"Season",year:"Marketing year",announcement:"Official announcement",price:"MSP (₹/quintal)",mspNote:"MSP is an announced support price. It is not an observed mandi price and does not guarantee procurement or an individual farmer’s eligibility.",weather:"Weather & agricultural advisories",weatherUnavailable:"No district forecast or warning is published here until API access and data reuse approval are confirmed.",dairy:"Dairy, livestock & fisheries",dairyUnavailable:"No verified local milk procurement price or livestock advisory is available in this snapshot. Milk rates vary by cooperative, location, fat and SNF.",lastVerified:"Snapshot last verified",source:"Official source",sourceLinks:"Official data portals",unavailable:"Unavailable",notAnnounced:"Not included in this verified snapshot."},
hi:{title:"कृषि बाजार जानकारी",intro:"मंडी के देखे गए भाव, घोषित MSP, मौसम और पशुधन डेटा अलग-अलग सूचना प्रकारों में रखे गए हैं।",market:"देखे गए मंडी भाव",crop:"फसल",state:"राज्य",district:"जिला",marketName:"मंडी",min:"न्यूनतम",max:"अधिकतम",modal:"मॉडल",unit:"इकाई",observed:"अवलोकन तिथि",fetched:"प्राप्ति समय",lastMarketUpdate:"बाजार डेटा का अंतिम सफल अपडेट",filter:"फ़िल्टर",noMarket:"कोई सत्यापित मंडी भाव उपलब्ध नहीं है। इस संसाधन के लिए आधिकारिक डेटासेट API सूचीबद्ध नहीं करता; भाव का अनुमान नहीं लगाया गया है।",stale:"अंतिम सफल बाजार स्नैपशॉट दिखाया जा रहा है; यह पुराना है।",msp:"न्यूनतम समर्थन मूल्य (MSP)",season:"मौसम",year:"विपणन वर्ष",announcement:"आधिकारिक घोषणा",price:"MSP (₹/क्विंटल)",mspNote:"MSP घोषित समर्थन मूल्य है। यह मंडी का देखा गया भाव नहीं है और खरीद या किसी किसान की पात्रता की गारंटी नहीं देता।",weather:"मौसम और कृषि सलाह",weatherUnavailable:"API पहुंच और डेटा पुनः उपयोग स्वीकृति की पुष्टि तक जिला पूर्वानुमान या चेतावनी प्रकाशित नहीं होगी।",dairy:"डेयरी, पशुधन और मत्स्य",dairyUnavailable:"इस स्नैपशॉट में स्थानीय दूध खरीद मूल्य या पशुधन सलाह सत्यापित नहीं है। दूध दर सहकारी संस्था, स्थान, वसा और SNF के अनुसार बदलती है।",lastVerified:"स्नैपशॉट सत्यापन",source:"आधिकारिक स्रोत",sourceLinks:"आधिकारिक डेटा पोर्टल",unavailable:"उपलब्ध नहीं",notAnnounced:"इस सत्यापित स्नैपशॉट में शामिल नहीं।"},
ur:{title:"زرعی منڈی کی معلومات",intro:"مشاہدہ شدہ منڈی قیمتیں، اعلان شدہ MSP، موسم اور مویشیوں کا ڈیٹا الگ الگ رکھا جاتا ہے۔",market:"مشاہدہ شدہ منڈی قیمتیں",crop:"فصل",state:"ریاست",district:"ضلع",marketName:"منڈی",min:"کم از کم",max:"زیادہ سے زیادہ",modal:"موڈل",unit:"اکائی",observed:"مشاہدے کی تاریخ",fetched:"حاصل کرنے کا وقت",lastMarketUpdate:"منڈی کے ڈیٹا کی آخری کامیاب تازہ کاری",filter:"فلٹر",noMarket:"کوئی تصدیق شدہ منڈی قیمت دستیاب نہیں۔ اس سرکاری وسیلے کے لیے API درج نہیں؛ قیمتوں کا اندازہ نہیں لگایا گیا۔",stale:"آخری کامیاب منڈی اسنیپ شاٹ دکھایا جا رہا ہے؛ یہ پرانا ہے۔",msp:"کم از کم امدادی قیمت (MSP)",season:"موسم",year:"مارکیٹنگ سال",announcement:"سرکاری اعلان",price:"MSP (₹/کوئنٹل)",mspNote:"MSP ایک اعلان کردہ امدادی قیمت ہے۔ یہ مشاہدہ شدہ منڈی قیمت نہیں اور خریداری یا کسی کسان کی اہلیت کی ضمانت نہیں۔",weather:"موسم اور زرعی مشورے",weatherUnavailable:"API رسائی اور ڈیٹا کے دوبارہ استعمال کی منظوری کی تصدیق تک ضلعی پیش گوئی یا انتباہ شائع نہیں ہوگا۔",dairy:"ڈیری، مویشی اور ماہی گیری",dairyUnavailable:"اس اسنیپ شاٹ میں مقامی دودھ کی خرید قیمت یا مویشیوں کا مشورہ تصدیق شدہ نہیں۔ دودھ کی قیمت کوآپریٹو، مقام، چکنائی اور SNF کے مطابق بدلتی ہے۔",lastVerified:"اسنیپ شاٹ کی آخری تصدیق",source:"سرکاری ماخذ",sourceLinks:"سرکاری ڈیٹا پورٹل",unavailable:"دستیاب نہیں",notAnnounced:"اس تصدیق شدہ اسنیپ شاٹ میں شامل نہیں۔"},
mr:{title:"कृषी बाजार माहिती",intro:"निरीक्षित बाजारभाव, घोषित MSP, हवामान आणि पशुधन माहिती स्वतंत्र प्रकारांमध्ये ठेवली आहे.",market:"निरीक्षित बाजारभाव",crop:"पीक",state:"राज्य",district:"जिल्हा",marketName:"बाजार समिती",min:"किमान",max:"कमाल",modal:"मोडल",unit:"एकक",observed:"निरीक्षण तारीख",fetched:"मिळाल्याची वेळ",lastMarketUpdate:"बाजार डेटाचा शेवटचा यशस्वी अपडेट",filter:"गाळा",noMarket:"सत्यापित बाजारभाव उपलब्ध नाहीत. या अधिकृत संसाधनासाठी API सूचीबद्ध नाही; भावांचा अंदाज दिलेला नाही.",stale:"शेवटचा यशस्वी बाजार स्नॅपशॉट दाखवला आहे; तो जुना आहे.",msp:"किमान आधारभूत किंमत (MSP)",season:"हंगाम",year:"विपणन वर्ष",announcement:"अधिकृत घोषणा",price:"MSP (₹/क्विंटल)",mspNote:"MSP ही घोषित आधारभूत किंमत आहे. ती निरीक्षित बाजारभाव नाही आणि खरेदी किंवा शेतकऱ्याची पात्रता यांची हमी देत नाही.",weather:"हवामान व कृषी सल्ले",weatherUnavailable:"API प्रवेश आणि माहिती पुनर्वापर मंजुरीची खात्री होईपर्यंत जिल्हा अंदाज किंवा इशारे दाखवले जाणार नाहीत.",dairy:"दुग्धव्यवसाय, पशुधन व मत्स्यव्यवसाय",dairyUnavailable:"या स्नॅपशॉटमध्ये स्थानिक दूध खरेदीदर किंवा पशुधन सल्ला सत्यापित नाही. दूधदर सहकारी संस्था, ठिकाण, फॅट आणि SNF नुसार बदलतात.",lastVerified:"स्नॅपशॉटची अंतिम पडताळणी",source:"अधिकृत स्रोत",sourceLinks:"अधिकृत डेटा पोर्टल",unavailable:"उपलब्ध नाही",notAnnounced:"या सत्यापित स्नॅपशॉटमध्ये समाविष्ट नाही."}
};
const text={
en:{feedCheck:"Latest feed check",measureUnassessed:"Implementation status has not been assessed from the feed.",officialRelease:"Official source release",dateUnavailable:"Publication date not provided in the official RSS feed.",nav:"Udyam Times",edition:"Daily digital edition",ticker:"Verified headlines will appear after source approval and publication.",emptyFeed:"No relevant items were returned by the approved feed at its last check.",sourceChecked:"Official source checked successfully.",latestBadge:"Latest official update",last:"Last successful update",never:"No successful update yet",title:"Business, agriculture and rural enterprise — reported with sources.",sub:"Official announcements and market information, with dates, attribution and clear freshness labels.",search:"Search headlines",category:"Category",all:"All categories",source:"Source",allSources:"All sources",budget:"Budget special editions",type:"Edition",union:"Union Budget",state:"State Budget",stateChoose:"Choose state or Union Territory",budgetNote:"Proposals, approved measures and operational rules will be distinguished using official documents. No budget claims are published in this foundation edition.",topics:["Agriculture allocations","Dairy and livestock","MSME funding","Infrastructure investment","Tax changes","Rural development","Business opportunities","Official documents"],budgetDocs:"Official Union Budget archive",front:"Front page",secondary:"Secondary headlines",latest:"Across the sectors",empty:"News availability",emptyText:"No relevant official headlines are available in the current snapshot.",archive:"Edition archive",archiveText:"The archive will populate only after source-approved items are published.",sources:"Source registry",sourcesText:"Only approved PIB RSS feeds are fetched manually. Other sources stay disabled until reuse terms and permitted fields are confirmed.",retry:"Retry snapshot",error:"The local newspaper snapshot could not be loaded.",impact:"Business Impact Analysis",impactText:"A source-grounded impact panel will appear only after editorial review.",meaning:"What the announcement means",beneficiaries:"Who may benefit",sectors:"Affected business sectors",opportunities:"Potential opportunities",steps:"Practical next steps",schemes:"Related government schemes",ideas:"Related business ideas",tools:"Calculators and business planner",official:"Official source",published:"Published",close:"Close",sourceMode:"PIB RSS · manual updates",newsStatusTitle:"News status",newsStatusAvailable:"{total} relevant official headlines are in the current snapshot.",newsStatusUndated:"{total} relevant official headlines are available; {undated} have no publication date in the official RSS feed.",approval:"Source approval pending",pending:"Not approved for ingestion",availability:"Availability",reuse:"Reuse permission",method:"Access method",attribution:"Attribution",noData:"Not published for this article.",matches:"No articles match these filters."},
hi:{feedCheck:"फीड की नवीनतम जांच",measureUnassessed:"फ़ीड के आधार पर लागू होने की स्थिति का आकलन नहीं किया गया।",officialRelease:"आधिकारिक स्रोत विज्ञप्ति",dateUnavailable:"आधिकारिक RSS फ़ीड में प्रकाशन तिथि नहीं दी गई।",nav:"उद्यम टाइम्स",edition:"दैनिक डिजिटल संस्करण",ticker:"स्रोत स्वीकृति के बाद सत्यापित सुर्खियां यहां प्रकाशित होंगी।",emptyFeed:"अंतिम जांच में स्वीकृत फीड से कोई प्रासंगिक समाचार नहीं मिला।",sourceChecked:"आधिकारिक स्रोत की जांच सफल रही।",latestBadge:"नवीनतम आधिकारिक अपडेट",last:"अंतिम सफल अपडेट",never:"अभी तक कोई सफल अपडेट नहीं",title:"व्यवसाय, कृषि और ग्रामीण उद्यम — स्रोतों के साथ रिपोर्टिंग।",sub:"आधिकारिक घोषणाएं और बाजार जानकारी, तिथि, श्रेय और नवीनता संकेतों के साथ।",search:"सुर्खियां खोजें",category:"श्रेणी",all:"सभी श्रेणियां",source:"स्रोत",allSources:"सभी स्रोत",budget:"बजट विशेष संस्करण",type:"संस्करण",union:"केंद्रीय बजट",state:"राज्य बजट",stateChoose:"राज्य या केंद्र शासित प्रदेश चुनें",budgetNote:"आधिकारिक दस्तावेजों के आधार पर प्रस्ताव, स्वीकृति और लागू नियम अलग दिखेंगे। इस आधार संस्करण में बजट दावे प्रकाशित नहीं हैं।",topics:["कृषि आवंटन","डेयरी और पशुधन","एमएसएमई वित्त","बुनियादी ढांचा","कर परिवर्तन","ग्रामीण विकास","व्यापार अवसर","आधिकारिक दस्तावेज़"],budgetDocs:"आधिकारिक केंद्रीय बजट संग्रह",front:"मुखपृष्ठ",secondary:"अन्य सुर्खियां",latest:"विभिन्न क्षेत्र",empty:"समाचार उपलब्धता",emptyText:"वर्तमान स्नैपशॉट में कोई प्रासंगिक आधिकारिक सुर्खी उपलब्ध नहीं है।",archive:"संस्करण संग्रह",archiveText:"स्रोत-स्वीकृत सामग्री प्रकाशित होने के बाद संग्रह भरेगा।",sources:"स्रोत सूची",sourcesText:"केवल स्वीकृत PIB RSS फ़ीड हाथ से प्राप्त की जाती हैं। पुनः उपयोग की शर्तें और अनुमत फ़ील्ड की पुष्टि तक अन्य स्रोत बंद हैं।",retry:"स्नैपशॉट पुनः प्रयास",error:"स्थानीय समाचार स्नैपशॉट लोड नहीं हो सका।",impact:"व्यवसाय प्रभाव विश्लेषण",impactText:"प्रभाव पैनल संपादकीय समीक्षा और प्रकाशन के बाद ही दिखेगा।",meaning:"घोषणा का अर्थ",beneficiaries:"किसे लाभ हो सकता है",sectors:"प्रभावित व्यवसाय क्षेत्र",opportunities:"संभावित अवसर",steps:"व्यावहारिक अगले कदम",schemes:"संबंधित सरकारी योजनाएं",ideas:"संबंधित व्यवसाय विचार",tools:"कैलकुलेटर और व्यवसाय योजना",official:"आधिकारिक स्रोत",published:"प्रकाशित",close:"बंद करें",sourceMode:"PIB RSS · मैनुअल अपडेट",newsStatusTitle:"समाचार स्थिति",newsStatusAvailable:"वर्तमान स्नैपशॉट में {total} प्रासंगिक आधिकारिक सुर्खियां हैं।",newsStatusUndated:"{total} प्रासंगिक आधिकारिक सुर्खियां उपलब्ध हैं; {undated} की प्रकाशन तिथि आधिकारिक RSS फ़ीड में नहीं है।",approval:"स्रोत स्वीकृति लंबित",pending:"आयात के लिए स्वीकृत नहीं",availability:"उपलब्धता",reuse:"पुनः उपयोग अनुमति",method:"प्रवेश विधि",attribution:"श्रेय",noData:"इस लेख के लिए प्रकाशित नहीं।",matches:"इन फ़िल्टर से कोई लेख नहीं मिला।"},
ur:{feedCheck:"فیڈ کی تازہ جانچ",measureUnassessed:"فیڈ کی بنیاد پر نفاذ کی حیثیت کا جائزہ نہیں لیا گیا۔",officialRelease:"سرکاری ماخذ کی خبر",dateUnavailable:"سرکاری RSS فیڈ میں اشاعت کی تاریخ فراہم نہیں کی گئی۔",nav:"ادیم ٹائمز",edition:"روزانہ ڈیجیٹل ایڈیشن",ticker:"منظور شدہ ذرائع سے تصدیق شدہ سرخیاں اشاعت کے بعد یہاں آئیں گی۔",emptyFeed:"آخری جانچ میں منظور شدہ فیڈ سے کوئی متعلقہ خبر نہیں ملی۔",sourceChecked:"سرکاری ماخذ کی جانچ کامیاب رہی۔",latestBadge:"تازہ ترین سرکاری اطلاع",last:"آخری کامیاب اپ ڈیٹ",never:"ابھی تک کوئی کامیاب اپ ڈیٹ نہیں",title:"کاروبار، زراعت اور دیہی کاروبار — مستند ذرائع کے ساتھ۔",sub:"سرکاری اعلانات اور بازار کی معلومات، تاریخ اور واضح تازگی کے اشاروں کے ساتھ۔",search:"سرخیاں تلاش کریں",category:"زمرہ",all:"تمام زمرے",source:"ماخذ",allSources:"تمام ذرائع",budget:"بجٹ کے خصوصی ایڈیشن",type:"ایڈیشن",union:"مرکزی بجٹ",state:"ریاستی بجٹ",stateChoose:"ریاست یا علاقہ منتخب کریں",budgetNote:"سرکاری دستاویزات کی بنیاد پر تجاویز، منظوری اور نافذ قواعد الگ دکھائے جائیں گے۔ اس بنیاد ایڈیشن میں بجٹ کے دعوے شائع نہیں۔",topics:["زرعی مختص رقم","ڈیری اور مویشی","ایم ایس ایم ای فنڈنگ","انفراسٹرکچر","ٹیکس تبدیلیاں","دیہی ترقی","کاروباری مواقع","سرکاری دستاویزات"],budgetDocs:"سرکاری مرکزی بجٹ آرکائیو",front:"صفحۂ اول",secondary:"دیگر سرخیاں",latest:"مختلف شعبے",empty:"خبروں کی دستیابی",emptyText:"موجودہ اسنیپ شاٹ میں کوئی متعلقہ سرکاری سرخی دستیاب نہیں۔",archive:"ایڈیشن آرکائیو",archiveText:"منظور شدہ خبر شائع ہونے کے بعد آرکائیو بھرے گا۔",sources:"ذرائع کی فہرست",sourcesText:"صرف منظور شدہ PIB RSS فیڈ دستی طور پر حاصل کی جاتی ہیں۔ دوبارہ استعمال کی شرائط اور مجاز فیلڈز کی تصدیق تک دیگر ذرائع بند ہیں۔",retry:"اسنیپ شاٹ دوبارہ آزمائیں",error:"مقامی اسنیپ شاٹ لوڈ نہیں ہوا۔",impact:"کاروباری اثر کا تجزیہ",impactText:"ماخذ پر مبنی پینل مدیر کی جانچ اور اشاعت کے بعد ہی آئے گا۔",meaning:"اعلان کا مطلب",beneficiaries:"ممکنہ مستفید افراد",sectors:"متاثرہ شعبے",opportunities:"ممکنہ مواقع",steps:"عملی اگلے اقدامات",schemes:"متعلقہ سرکاری اسکیمیں",ideas:"متعلقہ کاروباری خیالات",tools:"کیلکولیٹر اور منصوبہ",official:"سرکاری ماخذ",published:"اشاعت",close:"بند کریں",sourceMode:"PIB RSS · دستی اپ ڈیٹس",newsStatusTitle:"خبروں کی صورت حال",newsStatusAvailable:"موجودہ اسنیپ شاٹ میں {total} متعلقہ سرکاری سرخیاں موجود ہیں۔",newsStatusUndated:"{total} متعلقہ سرکاری سرخیاں دستیاب ہیں؛ {undated} کی اشاعت کی تاریخ سرکاری RSS فیڈ میں موجود نہیں۔",approval:"ماخذ کی منظوری زیر التوا",pending:"درآمد کی منظوری نہیں",availability:"دستیابی",reuse:"دوبارہ استعمال کی اجازت",method:"رسائی کا طریقہ",attribution:"حوالہ",noData:"اس خبر کے لیے شائع نہیں۔",matches:"ان فلٹرز سے خبر نہیں ملی۔"},
mr:{feedCheck:"फीडची नवीनतम तपासणी",measureUnassessed:"फीडवरून अंमलबजावणीची स्थिती तपासलेली नाही.",officialRelease:"अधिकृत स्रोत प्रसिद्धीपत्रक",dateUnavailable:"अधिकृत RSS फीडमध्ये प्रकाशन तारीख दिलेली नाही.",nav:"उद्यम टाइम्स",edition:"दैनिक डिजिटल आवृत्ती",ticker:"स्रोत मान्यतेनंतर सत्यापित मथळे येथे प्रकाशित होतील.",emptyFeed:"शेवटच्या तपासणीत मान्य फीडमध्ये संबंधित बातमी आढळली नाही.",sourceChecked:"अधिकृत स्रोताची तपासणी यशस्वी झाली.",latestBadge:"नवीनतम अधिकृत अद्यतन",last:"शेवटचे यशस्वी अद्यतन",never:"अद्याप यशस्वी अद्यतन नाही",title:"व्यवसाय, शेती आणि ग्रामीण उद्यम — स्रोतांसह बातम्या.",sub:"अधिकृत घोषणा आणि बाजार माहिती, तारीख, श्रेय व ताजेपणा सूचकांसह.",search:"मथळे शोधा",category:"विभाग",all:"सर्व विभाग",source:"स्रोत",allSources:"सर्व स्रोत",budget:"अर्थसंकल्प विशेष आवृत्ती",type:"आवृत्ती",union:"केंद्रीय अर्थसंकल्प",state:"राज्य अर्थसंकल्प",stateChoose:"राज्य किंवा केंद्रशासित प्रदेश निवडा",budgetNote:"अधिकृत दस्तऐवजांनुसार प्रस्ताव, मंजुरी व कार्यरत नियम वेगळे दाखवले जातील. या पाया आवृत्तीत अर्थसंकल्पीय दावे नाहीत.",topics:["कृषी तरतुदी","दुग्धव्यवसाय व पशुधन","एमएसएमई निधी","पायाभूत गुंतवणूक","कर बदल","ग्रामीण विकास","व्यवसाय संधी","अधिकृत दस्तऐवज"],budgetDocs:"अधिकृत केंद्रीय अर्थसंकल्प संग्रह",front:"मुखपृष्ठ",secondary:"इतर मथळे",latest:"विविध क्षेत्रे",empty:"बातम्यांची उपलब्धता",emptyText:"सध्याच्या स्नॅपशॉटमध्ये संबंधित अधिकृत मथळे उपलब्ध नाहीत.",archive:"आवृत्ती संग्रह",archiveText:"स्रोत-मंजूर वृत्त प्रकाशित झाल्यानंतर संग्रह भरेल.",sources:"स्रोत नोंदणी",sourcesText:"फक्त मान्य PIB RSS फीड्स हाताने घेतल्या जातात. पुनर्वापराच्या अटी आणि अनुमत माहितीची पुष्टी होईपर्यंत इतर स्रोत बंद आहेत.",retry:"स्नॅपशॉट पुन्हा प्रयत्न",error:"स्थानिक स्नॅपशॉट लोड होऊ शकला नाही.",impact:"व्यवसाय परिणाम विश्लेषण",impactText:"परिणाम पॅनेल संपादकीय पुनरावलोकनानंतरच दिसेल.",meaning:"घोषणेचा अर्थ",beneficiaries:"कोणाला लाभ होऊ शकतो",sectors:"प्रभावित व्यवसाय क्षेत्रे",opportunities:"संभाव्य संधी",steps:"पुढील व्यावहारिक पावले",schemes:"संबंधित सरकारी योजना",ideas:"संबंधित व्यवसाय कल्पना",tools:"कॅल्क्युलेटर व व्यवसाय आराखडा",official:"अधिकृत स्रोत",published:"प्रकाशित",close:"बंद करा",sourceMode:"PIB RSS · हाताने अपडेट",newsStatusTitle:"बातमी स्थिती",newsStatusAvailable:"सध्याच्या स्नॅपशॉटमध्ये {total} संबंधित अधिकृत मथळे आहेत.",newsStatusUndated:"{total} संबंधित अधिकृत मथळे उपलब्ध आहेत; {undated} ची प्रकाशन तारीख अधिकृत RSS फीडमध्ये नाही.",approval:"स्रोत मान्यता प्रलंबित",pending:"आयातीस मान्यता नाही",availability:"उपलब्धता",reuse:"पुनर्वापर परवानगी",method:"प्रवेश पद्धत",attribution:"श्रेय",noData:"या लेखासाठी प्रकाशित नाही.",matches:"या फिल्टरमध्ये लेख नाहीत."}
};
const states=["Andhra Pradesh","Arunachal Pradesh","Assam","Bihar","Chhattisgarh","Goa","Gujarat","Haryana","Himachal Pradesh","Jharkhand","Karnataka","Kerala","Madhya Pradesh","Maharashtra","Manipur","Meghalaya","Mizoram","Nagaland","Odisha","Punjab","Rajasthan","Sikkim","Tamil Nadu","Telangana","Tripura","Uttar Pradesh","Uttarakhand","West Bengal","Andaman and Nicobar Islands","Chandigarh","Dadra and Nagar Haveli and Daman and Diu","Delhi","Jammu and Kashmir","Ladakh","Lakshadweep","Puducherry"];
let snapshot={articles:[],editions:[],status:"awaiting_source_approval",last_successful_update:null},sources=[],marketSnapshot=null,marketPage=0;
const lang=()=>["en","hi","ur","mr"].includes(document.documentElement.lang)?document.documentElement.lang:"en";
const tr=k=>text[lang()][k]||text.en[k]||k;
const mt=k=>marketCopy[lang()][k]||window.UdyamTimesAgri?.label(k,lang())||marketCopy.en[k]||k;
const E=(tag,cls="",value="")=>{const n=document.createElement(tag);if(cls)n.className=cls;if(value)n.textContent=value;return n};
const fmt=x=>{const d=new Date(x);return Number.isNaN(d.getTime())?"":new Intl.DateTimeFormat(lang(),{dateStyle:"medium",timeStyle:"short",timeZone:"Asia/Kolkata"}).format(d)};
const makeButton=(label,action,value,cls)=>{const b=E("button",cls,label);b.type="button";b.dataset.utAction=action;if(value)b.dataset.utValue=value;return b};
function select(id,label,opts){const l=E("label","grid min-w-0 gap-1 text-xs font-semibold text-slate-700");l.append(E("span","",label));const s=E("select","w-full rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-sm");s.id=id;s.setAttribute("aria-label",label);opts.forEach(([v,t])=>{const o=E("option","",t);o.value=v;s.append(o)});l.append(s);return l}
function marketLink(sourceId,label){const item=sources.find(x=>x.id===sourceId);if(!item)return null;let url="";try{const u=new URL(item.official_url);if(u.protocol==="https:"&&!u.username&&!u.password&&(!u.port||u.port==="443"))url=u.href}catch(_){}if(!url)return null;const a=E("a","inline-flex min-h-10 items-center rounded-lg border border-emerald-200 px-3 py-2 text-xs font-bold text-[#14532D] underline hover:bg-[#EAF5EC]",label||item.official_source_name);a.href=url;a.target="_blank";a.rel="noopener noreferrer";return a}
function buildMarket(){
 const section=E("section","ut-market mt-8 min-w-0 space-y-5");section.id="ut-market";
 const heading=E("div","border-b-2 border-[#14532D] pb-3");heading.append(E("p","text-[10px] font-black uppercase tracking-[.2em] text-[#228B45]","Market desk"),E("h2","mt-1 font-serif text-xl font-bold text-[#14532D] sm:text-2xl",mt("title")),E("p","mt-2 max-w-4xl text-sm leading-6 text-slate-600",mt("intro")));section.append(heading);
 const market=E("article","min-w-0 rounded-2xl border border-slate-200 bg-white p-4 sm:p-6");market.append(E("h3","font-serif text-lg font-bold text-[#14532D]",mt("market")));
 const filters=E("div","mt-4 grid min-w-0 gap-3 sm:grid-cols-3");[["ut-market-commodity","crop"],["ut-market-variety","variety"],["ut-market-name","marketName"],["ut-market-state","state"],["ut-market-district","district"]].forEach(([id,key])=>{const label=E("label","grid min-w-0 gap-1 text-xs font-semibold text-slate-700");label.append(E("span","",mt(key)));const input=E("input","w-full min-w-0 rounded-xl border border-slate-300 px-3 py-2.5 text-sm");input.type="search";input.id=id;input.dataset.utMarketFilter=key;input.setAttribute("aria-label",mt(key));input.placeholder=mt("filter");label.append(input);filters.append(label)});market.append(filters);
 const sort=select("ut-market-sort",mt("sort"),[["newest",mt("newest")],["commodityAZ",mt("commodityAZ")],["priceLow",mt("priceLow")],["priceHigh",mt("priceHigh")],["districtAZ",mt("districtAZ")]]);market.append(sort);
 const credit=E("p","ut-agri-muted","Directorate of Marketing & Inspection / AGMARKNET · Open Government Data Platform India · Government Open Data License – India");
 const license=E("a","ut-agri-link"," · License");license.href="https://data.gov.in/Godl";license.target="_blank";license.rel="noopener noreferrer";credit.append(license);market.append(credit);
 const tableWrap=E("div","ut-market-table mt-4 max-w-full overflow-x-auto rounded-xl border border-slate-200");const table=E("table","w-full min-w-[700px] border-collapse text-left text-xs sm:text-sm");table.id="ut-market-table";const thead=E("thead","bg-[#F1F7F2] text-[#14532D]");const trh=E("tr");["crop","variety","state","district","marketName","min","max","modal","unit","observed","fetched","source"].forEach(k=>trh.append(E("th","whitespace-nowrap px-3 py-3 font-bold",mt(k))));thead.append(trh);table.append(thead,E("tbody"));tableWrap.append(table);market.append(tableWrap);
 const pager=E("div","ut-agri-pager");pager.id="ut-market-pager";
 const prev=E("button","ut-agri-button"),next=E("button","ut-agri-button"),count=E("span","ut-agri-muted");
 prev.type=next.type="button";prev.id="ut-market-prev";next.id="ut-market-next";count.id="ut-market-count";count.setAttribute("aria-live","polite");
 prev.addEventListener("click",()=>{marketPage=Math.max(0,marketPage-1);renderMarket()});
 next.addEventListener("click",()=>{marketPage++;renderMarket()});pager.append(prev,count,next);market.append(pager);const noMarket=E("p","mt-3 text-sm leading-6 text-amber-900",mt("noMarket"));noMarket.id="ut-market-empty";market.append(noMarket);const lastMarket=E("p","mt-2 text-xs text-slate-500",`${mt("lastMarketUpdate")}: ${mt("unavailable")}`);lastMarket.id="ut-market-last-update";const staleStatus=E("p","mt-1 hidden text-xs font-bold text-amber-800",mt("stale"));staleStatus.id="ut-market-stale";market.insertBefore(lastMarket,tableWrap);market.insertBefore(staleStatus,tableWrap);const marketSources=E("div","mt-3 flex flex-wrap gap-2");marketSources.id="ut-market-source-links";market.append(marketSources);section.append(market);
 const msp=E("article","min-w-0 rounded-2xl border border-emerald-200 bg-white p-4 sm:p-6");msp.append(E("h3","font-serif text-lg font-bold text-[#14532D]",mt("msp")));
 const mfilters=E("div","mt-4 grid min-w-0 gap-3 sm:grid-cols-3");const cropFilter=E("label","grid min-w-0 gap-1 text-xs font-semibold text-slate-700");cropFilter.append(E("span","",mt("crop")));const cropInput=E("input","w-full min-w-0 rounded-xl border border-slate-300 px-3 py-2.5 text-sm");cropInput.type="search";cropInput.id="ut-msp-crop";cropInput.placeholder=mt("filter");cropFilter.append(cropInput);mfilters.append(cropFilter,select("ut-msp-season",mt("season"),[["",mt("filter")],["Kharif",window.UdyamTimesAgri?.displayName("Kharif",lang())??"Kharif"],["Rabi",window.UdyamTimesAgri?.displayName("Rabi",lang())??"Rabi"]]),select("ut-msp-year",mt("year"),[["",mt("filter")]]));msp.append(mfilters);
 const mw=E("div","ut-market-table mt-4 max-w-full overflow-x-auto rounded-xl border border-slate-200");const mtbl=E("table","w-full min-w-[560px] border-collapse text-left text-xs sm:text-sm");mtbl.id="ut-msp-table";const mh=E("thead","bg-[#F1F7F2] text-[#14532D]"),mr=E("tr");["crop","season","year","price","announcement","source"].forEach(k=>mr.append(E("th","whitespace-nowrap px-3 py-3 font-bold",mt(k))));mh.append(mr);mtbl.append(mh,E("tbody"));mw.append(mtbl);const verified=E("p","mt-2 text-xs text-slate-500",`${mt("lastVerified")}: ${mt("unavailable")}`);verified.id="ut-market-verified";msp.append(mw,E("p","mt-3 text-sm leading-6 text-slate-700",mt("mspNote")),verified);section.append(msp);
 const desk=E("div","ut-agri-desk");desk.id="ut-agri-desk";section.append(desk);
 const note=E("div","rounded-xl border border-amber-200 bg-amber-50 p-4 text-xs leading-5 text-amber-950");note.append(E("strong","",`${mt("sourceLinks")}: `));const noteLinks=E("span");noteLinks.id="ut-market-all-source-links";note.append(noteLinks);section.append(note);
 const labels=new Map([...Object.keys(marketCopy.en),...Object.keys(marketCopy.en).filter(k=>mt(k))].map(k=>[mt(k),k]));
 section.querySelectorAll("*").forEach(n=>{if(!n.children.length&&labels.has(n.textContent))n.dataset.utMarketLabel=labels.get(n.textContent)});
 return section
}
function build(){
 const v=E("main","tab-view flex-1 bg-[#F5F7F5]");v.id="view-times";v.setAttribute("aria-labelledby","ut-title");const w=E("div","mx-auto w-full max-w-7xl px-4 py-6 sm:px-6 lg:px-8");
 const mast=E("header","border-y-4 border-double border-[#14532D] bg-white px-4 py-5 text-center sm:px-8 sm:py-7");mast.append(E("p","text-xs font-extrabold uppercase tracking-[.25em] text-[#228B45]",tr("edition")));const h=E("h1","mt-2 font-serif text-4xl font-black tracking-tight text-[#14532D] sm:text-6xl","UDYAM TIMES");h.id="ut-title";const tagline=E("p","mt-2 text-sm font-semibold text-slate-700 sm:text-base","From Farms to Factories — Empowering Bharat.");tagline.id="ut-tagline";mast.append(h,tagline);const date=E("p","mt-3 text-xs text-slate-600",new Intl.DateTimeFormat(lang(),{dateStyle:"full",timeZone:"Asia/Kolkata"}).format(new Date()));date.id="ut-date";mast.append(date);w.append(mast);
 const ticker=E("section","mt-4 grid min-w-0 grid-cols-[auto_minmax(0,1fr)] overflow-hidden rounded-xl border border-rose-200 bg-white");ticker.setAttribute("aria-live","polite");ticker.append(E("span","bg-rose-700 px-3 py-3 text-[10px] font-black uppercase tracking-wider text-white sm:px-4 sm:text-xs","Verified updates"));ticker.firstChild.id="ut-verified-label";const tt=E("p","min-w-0 self-center px-3 py-2 text-xs leading-5 text-slate-700 sm:px-4 sm:text-sm",tr("ticker"));tt.id="ut-ticker";ticker.append(tt);w.append(ticker);
 const meta=E("div","mt-3 flex flex-col gap-1 text-xs text-slate-600 sm:flex-row sm:justify-between");const upd=E("p");upd.append(E("strong","",tr("last")+": "));const uv=E("span","",tr("never"));uv.id="ut-update";upd.append(uv);meta.append(upd);const st=E("p","font-semibold text-amber-800",tr("approval"));st.id="ut-status";meta.append(st);w.append(meta);
 const modeBadge=E("span","ut-mode-badge","PIB releases");modeBadge.id="ut-update-mode";meta.append(modeBadge);
 const budget=E("section","mt-6 min-w-0 rounded-2xl border border-emerald-200 bg-white p-4 sm:p-6");budget.id="ut-budget-edition";const market=buildMarket();
 const filters=E("section","mt-6 rounded-2xl border border-slate-200 bg-white p-4 sm:p-5"),fg=E("div","grid gap-3 sm:grid-cols-2 lg:grid-cols-4"),searchLabel=E("label","grid min-w-0 gap-1 text-xs font-semibold text-slate-700");searchLabel.append(E("span","",tr("search")));const inp=E("input","w-full min-w-0 rounded-xl border border-slate-300 px-3 py-2.5 text-sm");inp.type="search";inp.id="ut-search";inp.placeholder=tr("search");inp.setAttribute("aria-label",tr("search"));searchLabel.append(inp);fg.append(searchLabel,select("ut-category",tr("category"),[["",tr("all")],...categories.map(c=>[c[0],c[1][["en","hi","ur","mr"].indexOf(lang())]])]),select("ut-source",tr("source"),[["",tr("allSources")]]),select("ut-date-filter",nl(0),[["recent",nl(2)],["24h",nl(3)],["today",nl(4)],["yesterday",nl(5)],["week",nl(6)],["archive",nl(7)]]),select("ut-geo",nl(1),[["",nl(8)],["national",nl(9)],["madhya_pradesh",nl(10)]]));filters.append(fg);w.append(filters);
 const nav=E("nav","mt-4 flex gap-2 overflow-x-auto pb-2");nav.setAttribute("aria-label","News categories");nav.append(makeButton(tr("all"),"category","","shrink-0 rounded-full bg-[#14532D] px-3 py-2 text-xs font-bold text-white"));categories.forEach(c=>nav.append(makeButton(c[1][["en","hi","ur","mr"].indexOf(lang())],"category",c[0],"shrink-0 rounded-full border border-slate-300 bg-white px-3 py-2 text-xs font-semibold text-slate-700")));w.append(nav);
 const paper=E("section","ut-paper");paper.id="ut-paper";
 const heading=E("h2","ut-section-heading",tr("front"));paper.append(heading);
 const feature=E("div","ut-lead-grid");feature.id="ut-feature";
 const secondary=E("div","ut-secondary-grid");secondary.id="ut-secondary";paper.append(feature,secondary);w.append(paper);
 const newsStatus=E("section","ut-news-status");newsStatus.id="ut-news-status";
 const emptyTitle=E("h2","",tr("empty"));emptyTitle.id="ut-empty-title";
 const emptyCopy=E("p","",tr("emptyText"));emptyCopy.id="ut-empty-text";newsStatus.append(emptyTitle,emptyCopy);w.append(newsStatus);
 const results=E("section","ut-results-section");results.id="ut-results-section";
 results.append(E("h2","ut-section-heading",tr("latest")));const result=E("div","ut-news-grid");result.id="ut-results";results.append(result);w.append(results);
 const categorySections=E("section","ut-category-sections");categorySections.id="ut-category-sections";w.append(categorySections,budget,market);
 const archive=E("section","mt-8 rounded-2xl border border-slate-200 bg-white p-4 sm:p-6");archive.append(E("h2","font-serif text-xl font-bold text-[#14532D]",tr("archive")),E("p","mt-2 text-sm leading-6 text-slate-600",tr("archiveText")));const archives=E("div","mt-4 text-sm text-slate-600",tr("archiveText"));archives.id="ut-archives";archive.append(archives);w.append(archive);
 const registry=E("details","mt-8 rounded-2xl border border-slate-200 bg-white");registry.append(E("summary","cursor-pointer px-4 py-4 font-serif text-lg font-bold text-[#14532D]",tr("sources")),E("p","px-4 pb-3 text-sm leading-6 text-slate-600",opsRegistryText()));const sourceCards=E("div","grid gap-3 px-4 pb-4 sm:grid-cols-2 xl:grid-cols-3");sourceCards.id="ut-registry";registry.append(sourceCards);w.append(registry);
 const err=E("div","mt-4 hidden rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-900");err.id="ut-error";err.setAttribute("role","alert");err.append(E("p","",tr("error")),makeButton(tr("retry"),"retry","","mt-3 min-h-10 rounded-lg bg-rose-800 px-4 py-2 font-bold text-white"));w.append(err);
 const datasetNotice=(id,kind,parent)=>{
   const box=E("div","mt-3 rounded-lg border border-amber-200 bg-amber-50 p-3 text-sm");
   box.id=id;box.hidden=true;
   const b=makeButton(tr("retry"),"retry-data",kind,"mt-2 rounded-lg border px-3 py-2 font-semibold");
   box.append(E("p","",tr("error")),b);parent.append(box);
 };
 datasetNotice("ut-sources-error","sources",w);
 datasetNotice("ut-market-error","market",market);
 const renderError=E("p","mt-3 rounded-lg bg-amber-50 p-3 text-sm",tr("error"));
 renderError.id="ut-render-error";renderError.hidden=true;w.append(renderError);
 const dlg=E("dialog","w-[min(96vw,760px)] max-h-[90vh] overflow-y-auto rounded-2xl p-0 shadow-2xl backdrop:bg-slate-950/60");dlg.id="ut-dialog";dlg.setAttribute("aria-labelledby","ut-article-title");const inner=E("div","p-5 sm:p-7"),top=E("div","flex items-start justify-between gap-4 border-b border-slate-200 pb-4"),title=E("h2","font-serif text-2xl font-bold text-[#14532D] sm:text-3xl");title.id="ut-article-title";top.append(title,makeButton(tr("close"),"close","","min-h-10 shrink-0 rounded-lg border border-slate-300 px-3 py-2 text-sm font-bold"));inner.append(top);const am=E("p","mt-3 text-xs leading-5 text-slate-600");am.id="ut-article-meta";inner.append(am);const toggle=makeButton("","original","","mt-3 rounded-lg border border-slate-300 px-3 py-2 text-sm font-bold text-[#14532D]");toggle.id="ut-original-toggle";inner.append(toggle);const sum=E("p","mt-4 text-base leading-7 text-slate-700");sum.id="ut-article-summary";inner.append(sum);const source=E("a","mt-4 inline-flex min-h-11 items-center rounded-lg bg-[#14532D] px-4 py-2 text-sm font-bold text-white",tr("official"));source.id="ut-article-source";source.target="_blank";source.rel="noopener noreferrer";inner.append(source);const impact=E("section","mt-6 rounded-2xl border border-amber-200 bg-amber-50 p-4 sm:p-5");impact.id="ut-impact-panel";impact.append(E("h3","font-serif text-xl font-bold text-amber-950",tr("impact")),E("p","mt-2 text-sm leading-6 text-amber-900",tr("impactText")));const fields=E("dl","mt-4 grid gap-3 sm:grid-cols-2");fields.id="ut-impact-fields";impact.append(fields);inner.append(impact);const related=E("div","mt-5 flex flex-wrap gap-2");related.id="ut-related";inner.append(related);dlg.append(inner);w.append(dlg);v.append(w);
 const labelsByText=new Map(Object.keys(text[lang()]).map(k=>[tr(k),k]));
 v.querySelectorAll("*").forEach(n=>{if(!n.children.length&&labelsByText.has(n.textContent))n.dataset.utLabel=labelsByText.get(n.textContent);});
 nav.querySelectorAll("button").forEach(b=>{b.dataset.utCategory=b.dataset.utValue||"";});
 return v
}
function marketDataIsStale(timestamp,now=Date.now()){const parsed=Date.parse(timestamp);return !Number.isFinite(parsed)||now-parsed>48*60*60*1000}
function marketSafeUrl(value){try{const u=new URL(value),host=u.hostname.toLowerCase();return u.protocol==="https:"&&!u.username&&!u.password&&(!u.port||u.port==="443")&&["pib.gov.in","www.pib.gov.in","data.gov.in","www.data.gov.in","enam.gov.in","www.enam.gov.in","api.imd.gov.in","www.nddb.coop","www.dahd.gov.in","dahd.gov.in"].includes(host)?u.href:""}catch(_){return ""}}
function marketMatches(value,query){
 return window.UdyamTimesAgri?.matchesName(value,query) ??
   String(value||"").toLocaleLowerCase().includes(String(query||"").toLocaleLowerCase());
}
function renderMarket(){
 document.querySelectorAll("[data-ut-market-label]").forEach(n=>n.textContent=mt(n.dataset.utMarketLabel));
 document.querySelectorAll("[data-ut-market-filter]").forEach(n=>{n.placeholder=mt("filter");n.setAttribute("aria-label",mt(n.dataset.utMarketFilter))});
 document.querySelectorAll("#ut-msp-season option").forEach(o=>{
   o.textContent=o.value?(window.UdyamTimesAgri?.displayName(o.value,lang())??o.value):mt("filter");
 });
 const sortOptions=document.querySelectorAll("#ut-market-sort option");
 sortOptions.forEach(n=>n.textContent=mt(n.value));
 const m=marketSnapshot||{},prices=Array.isArray(m.market_prices?.records)?m.market_prices.records:[],tbody=document.querySelector("#ut-market-table tbody"),mspRows=Array.isArray(m.msp?.records)?m.msp.records:[],mspBody=document.querySelector("#ut-msp-table tbody");if(!tbody||!mspBody)return;
 const value=id=>(document.getElementById(id)?.value||"").trim().toLocaleLowerCase();const filteredPrices=prices.filter(r=>(!value("ut-market-name")||marketMatches(r.market,value("ut-market-name")))&&(!value("ut-market-variety")||String(r.variety||"").toLocaleLowerCase().includes(value("ut-market-variety")))&&(!value("ut-market-commodity")||marketMatches(r.commodity,value("ut-market-commodity")))&&(!value("ut-market-state")||marketMatches(r.state,value("ut-market-state")))&&(!value("ut-market-district")||marketMatches(r.district,value("ut-market-district"))));const order=document.getElementById("ut-market-sort")?.value||"newest";
 filteredPrices.sort((a,b)=>order==="priceLow"?a.modal_price-b.modal_price:order==="priceHigh"?b.modal_price-a.modal_price:
 order==="commodityAZ"?String(a.commodity).localeCompare(b.commodity,lang()):order==="districtAZ"?String(a.district).localeCompare(b.district,lang()):String(b.observation_date).localeCompare(a.observation_date));
 const pageSize=20,pageCount=Math.max(1,Math.ceil(filteredPrices.length/pageSize));
 marketPage=Math.min(marketPage,pageCount-1);
 const visiblePrices=filteredPrices.slice(marketPage*pageSize,(marketPage+1)*pageSize);
 const prev=document.getElementById("ut-market-prev"),next=document.getElementById("ut-market-next"),count=document.getElementById("ut-market-count"),pager=document.getElementById("ut-market-pager");
 if(prev){prev.textContent=mt("previous");prev.disabled=marketPage===0}
 if(next){next.textContent=mt("nextPage");next.disabled=marketPage>=pageCount-1}
 if(count)count.textContent=mt("rows")+": "+(filteredPrices.length?marketPage*pageSize+1:0)+"–"+Math.min((marketPage+1)*pageSize,filteredPrices.length)+" / "+filteredPrices.length;
 if(pager)pager.hidden=pageCount<=1;
 const noMarket=document.getElementById("ut-market-empty");if(noMarket)noMarket.hidden=prices.length>0;const latestFetch=prices.map(r=>r.fetched_at).filter(Boolean).sort().at(-1)||m.market_prices?.last_successful_update||null;const lastMarket=document.getElementById("ut-market-last-update");if(lastMarket)lastMarket.textContent=`${mt("lastMarketUpdate")}: ${latestFetch?fmt(latestFetch):mt("unavailable")}`;const staleStatus=document.getElementById("ut-market-stale");if(staleStatus)staleStatus.classList.toggle("hidden",!latestFetch||!(m.market_prices?.status==="stale"||marketDataIsStale(latestFetch)||prices.some(r=>marketDataIsStale(r.observation_date+"T23:59:59+05:30"))));tbody.replaceChildren();
 if(!filteredPrices.length){const row=E("tr"),cell=E("td","px-3 py-4 text-slate-600",prices.length?mt("notAnnounced"):String(m.market_prices?.message||mt("noMarket")));cell.colSpan=11;row.append(cell);tbody.append(row)}else visiblePrices.forEach(r=>{const row=E("tr","border-t border-slate-100");[r.commodity,r.variety||mt("unavailable"),r.state,r.district,r.market,r.minimum_price,r.maximum_price,r.modal_price,r.unit,r.observation_date,r.fetched_at?fmt(r.fetched_at):mt("unavailable")].map(v=>(window.UdyamTimesAgri?.displayName(v,lang())??v)).forEach(x=>row.append(E("td","whitespace-nowrap px-3 py-3 text-slate-700",String(x??mt("unavailable")))));const c=E("td","whitespace-nowrap px-3 py-3");const url=marketSafeUrl(r.source_url);if(url){const a=E("a","font-semibold text-[#228B45] underline",mt("source"));a.href=url;a.target="_blank";a.rel="noopener noreferrer";c.append(a)}else c.textContent=mt("unavailable");row.append(c);tbody.append(row)});
 const crop=value("ut-msp-crop"),season=document.getElementById("ut-msp-season")?.value||"",year=document.getElementById("ut-msp-year")?.value||"",filteredMsp=mspRows.filter(r=>(!crop||marketMatches(r.crop,crop))&&(!season||r.season===season)&&(!year||r.marketing_year===year));mspBody.replaceChildren();if(!filteredMsp.length){const row=E("tr"),cell=E("td","px-3 py-4 text-slate-600",mspRows.length?mt("notAnnounced"):mt("unavailable"));cell.colSpan=6;row.append(cell);mspBody.append(row)}else filteredMsp.forEach(r=>{const row=E("tr","border-t border-slate-100");[(window.UdyamTimesAgri?.displayName(r.crop,lang())??r.crop),(window.UdyamTimesAgri?.displayName(r.season,lang())??r.season),r.marketing_year,`₹${Number(r.price_rupees_per_quintal).toLocaleString("en-IN")}`,r.announcement_date].forEach(x=>row.append(E("td","whitespace-nowrap px-3 py-3 text-slate-700",String(x))));const c=E("td","whitespace-nowrap px-3 py-3");const url=marketSafeUrl(r.source_url);if(url){const a=E("a","font-semibold text-[#228B45] underline","PIB");a.href=url;a.target="_blank";a.rel="noopener noreferrer";c.append(a)}else c.textContent=mt("unavailable");row.append(c);mspBody.append(row)});
 const ys=document.getElementById("ut-msp-year"),old=ys?.value;if(ys){const years=[...new Set(mspRows.map(r=>r.marketing_year).filter(x=>/^\d{4}-\d{2}$/.test(x)))].sort();ys.replaceChildren(...[["",mt("filter")],...years.map(y=>[y,y])].map(([v,l])=>{const o=E("option","",l);o.value=v;return o}));if(years.includes(old))ys.value=old}
 const portals=[
   ["AGMARKNET","https://agmarknet.gov.in/"],["data.gov.in","https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi"],
   ["e-NAM","https://www.enam.gov.in/"],["IMD","https://api.imd.gov.in/public/"],
   ["NDDB","https://www.nddb.coop/"],["DAHD","https://www.dahd.gov.in/"],
   ["Department of Fisheries","https://www.dof.gov.in/"]
 ];
 [["ut-market-source-links",portals.slice(0,3)],["ut-market-all-source-links",portals]].forEach(([id,items])=>{
   const box=document.getElementById(id);if(!box)return;
   box.replaceChildren();items.forEach(([name,url],i)=>{
     if(i)box.append(document.createTextNode(" · "));
     const a=E("a","font-semibold text-[#14532D] underline",name);
     a.href=url;a.target="_blank";a.rel="noopener noreferrer";box.append(a);
   });
 });
 window.UdyamTimesAgri?.render(m,lang(),fmt);
 const verified=document.getElementById("ut-market-verified");if(verified)verified.textContent=`${mt("lastVerified")}: ${m.last_successful_update?fmt(m.last_successful_update):mt("unavailable")}`;
}
const registryLabels={
 en:["Permitted metadata","Categories","Update frequency","Not confirmed","Not checked","Status","Last success","Fetched","Parsed","Relevant","Rejected","Missing dates"],
 hi:["अनुमत मेटाडेटा","श्रेणियाँ","अपडेट आवृत्ति","पुष्टि नहीं","जाँचा नहीं गया","स्थिति","अंतिम सफलता","प्राप्त","पार्स किए गए","प्रासंगिक","अस्वीकृत","तिथि अनुपलब्ध"],
 ur:["اجازت یافتہ میٹا ڈیٹا","زمرے","تازہ کاری کی تعدد","تصدیق نہیں","جانچ نہیں ہوئی","حالت","آخری کامیابی","وصول شدہ","پارس شدہ","متعلقہ","مسترد","تاریخیں غائب"],
 mr:["परवानगी असलेला मेटाडेटा","श्रेणी","अद्यतन वारंवारता","पुष्टी नाही","तपासले नाही","स्थिती","शेवटचे यश","प्राप्त","वाचलेले","संबंधित","नाकारलेले","तारखा अनुपलब्ध"]
};
const regLabel=i=>registryLabels[lang()][i];
function renderSources(){const box=document.getElementById("ut-registry");if(!box)return;box.replaceChildren();sources.forEach(s=>{const c=E("article","min-w-0 rounded-xl border border-slate-200 p-4");c.append(E("h3","font-bold text-slate-900",s.official_source_name));const a=E("a","mt-1 block break-all text-xs font-semibold text-[#228B45] underline",s.official_url);if(s.link_permission_status!=="pending"){a.href=s.official_url;a.target="_blank";a.rel="noopener noreferrer";c.append(a);}[["availability",s.source_availability_status],["reuse",s.reuse_permission_status],["method",s.access_method],["attribution",s.attribution_requirements]].forEach(pair=>c.append(E("p","mt-2 text-xs leading-5 text-slate-600",tr(pair[0])+": "+pair[1])));const check=snapshot.source_checks?.[s.id];let checkText=check?`${regLabel(5)} ${check.status}`:regLabel(4);if(check?.checked_at)checkText+=" · "+fmt(check.checked_at)+" IST";if(check?.last_successful_at)checkText+=" · "+regLabel(6)+" "+fmt(check.last_successful_at)+" IST";if(check?.http_status)checkText+=` · HTTP ${check.http_status}`;for(const [key,label] of [["fetched_items",7],["successfully_parsed_items",8],["relevant_items",9],["rejected_items",10],["missing_publication_dates",11]])if(Number.isInteger(check?.[key]))checkText+=` · ${regLabel(label)} ${check[key]}`;if(check?.error_category)checkText+=` · ${check.error_category}`;c.append(E("p","mt-2 text-xs leading-5 text-slate-600",tr("feedCheck")+": "+checkText));c.append(E("p","mt-2 text-xs leading-5 text-slate-600",regLabel(0)+": "+(s.permitted_metadata_fields?.length?s.permitted_metadata_fields.join(", "):tr("pending"))));c.append(E("p","mt-2 text-xs leading-5 text-slate-600",regLabel(1)+": "+(s.supported_categories||[]).join(", ")));c.append(E("p","mt-2 text-xs leading-5 text-slate-600",regLabel(2)+": "+(s.update_frequency||regLabel(3))));box.append(c)})}
const localization=()=>window.UdyamTimesLocalization;
const newsTitle=(a,original=false)=>localization()?.title(a,lang(),original);
const newsSummary=(a,original=false)=>localization()?.summary(a,lang(),original);
const translatedLabel=key=>localization()?.label(key,lang())||"";
const displayTitle=a=>{
 const v=newsTitle(a);
 if(v)return v.text+(v.kind==="machine_translation"?" · "+translatedLabel("machine"):"");
 const original=localization()?.title(a,lang(),true);
 return original?original.text+" · "+translatedLabel("unavailable"):translatedLabel("unavailable");
};
function publicNews(a){return a.source_id!=="rbi"||sources.find(s=>s.id==="rbi")?.link_permission_status==="approved";}
function filtered(){
 const q=(document.getElementById("ut-search")?.value||"").trim().toLocaleLowerCase(),cat=document.getElementById("ut-category")?.value||"",src=document.getElementById("ut-source")?.value||"",range=document.getElementById("ut-date-filter")?.value||"recent",geo=document.getElementById("ut-geo")?.value||"";
 return np.sorted((snapshot.articles||[]).filter(a=>publicNews(a)&&np.matches(a,range==="recent"?"72h":range,geo)&&(!cat||a.category===cat)&&(!src||a.source_id===src)&&(!q||[newsTitle(a)?.text,newsSummary(a)?.text].filter(Boolean).join(" ").toLocaleLowerCase().includes(q))));
}
function publicationText(a){
 const relative=np.relative(a,lang()),p=np.published(a);
 return p===null?tr("dateUnavailable"): [relative,fmt(a.published_at)+" IST",["source_zone_unspecified_IST_assumed","publisher_local_IST_assumed"].includes(a.publication_timezone_status)?nl(13):""].filter(Boolean).join(" · ");
}

const newsOpsLabels={
 en:["Last attempted","Available articles","Source availability","Update mode","Manual / local","GitHub Actions run","Stale or delayed","Some sources unavailable","Not checked","Available","Unavailable","Latest received headline · date unavailable"],
 hi:["अंतिम प्रयास","उपलब्ध लेख","स्रोत उपलब्धता","अपडेट मोड","मैनुअल / स्थानीय","GitHub Actions रन","पुराना या विलंबित","कुछ स्रोत अनुपलब्ध","जाँच नहीं हुई","उपलब्ध","अनुपलब्ध","अंतिम प्राप्त शीर्षक · तिथि अनुपलब्ध"],
 ur:["آخری کوشش","دستیاب مضامین","ماخذ کی دستیابی","تازہ کاری کا طریقہ","دستی / مقامی","GitHub Actions رن","پرانا یا تاخیر سے","کچھ ماخذ دستیاب نہیں","جانچ نہیں ہوئی","دستیاب","دستیاب نہیں","آخری موصولہ سرخی · تاریخ دستیاب نہیں"],
 mr:["शेवटचा प्रयत्न","उपलब्ध लेख","स्रोत उपलब्धता","अद्यतन पद्धत","स्वहस्ते / स्थानिक","GitHub Actions रन","जुने किंवा विलंबित","काही स्रोत अनुपलब्ध","तपासले नाही","उपलब्ध","अनुपलब्ध","शेवटची प्राप्त बातमी · तारीख अनुपलब्ध"]
};
const opsLabel=i=>(newsOpsLabels[lang()]||newsOpsLabels.en)[i];
function opsRegistryText(){return ({
 en:"Only approved PIB feeds and the public release index are ingested. RBI headlines and links remain hidden until reuse permission is recorded; other sources remain disabled pending review.",
 hi:"केवल स्वीकृत PIB फ़ीड और सार्वजनिक रिलीज़ सूची शामिल हैं। पुनः उपयोग की अनुमति दर्ज होने तक RBI शीर्षक और लिंक छिपे रहेंगे; अन्य स्रोत समीक्षा तक बंद हैं।",
 ur:"صرف منظور شدہ PIB فیڈز اور عوامی ریلیز انڈیکس شامل ہیں۔ دوبارہ استعمال کی اجازت درج ہونے تک RBI کی سرخیاں اور روابط پوشیدہ رہیں گے؛ دیگر ذرائع جائزے تک بند ہیں۔",
 mr:"फक्त मंजूर PIB फीड आणि सार्वजनिक प्रसिद्धी सूची वापरली जाते. पुनर्वापराची परवानगी नोंदवल्यापर्यंत RBI मथळे व दुवे लपवले आहेत; इतर स्रोत पुनरावलोकनापर्यंत बंद आहेत."
})[lang()]||"";}
function renderEditionClock(){
 const box=document.getElementById("ut-edition-clock"),api=window.UdyamTimesEditions;if(!box||!api)return;
 const now=Date.now(),next=api.next(now),l=i=>api.label(i,lang());
 const when=new Intl.DateTimeFormat(lang(),{timeZone:"Asia/Kolkata",dateStyle:"medium",timeStyle:"short"}).format(new Date(next.at));
 const late=api.delayed(snapshot.last_successful_update,now);
 const current=snapshot.publication_editions?.[0];
 const currentLabel=current?l(current.review_status==="candidate"?8:current.kind==="morning"?0:1)+" ("+new Intl.DateTimeFormat(lang(),{timeZone:"Asia/Kolkata",dateStyle:"medium"}).format(new Date(current.scheduled_at))+") · ":"";
 box.textContent=currentLabel+l(2)+": "+l(next.kind==="morning"?0:1)+" · "+when+" "+l(7)+" · "+l(3)+": "+api.remaining(next.at,now)+(late?" · "+l(4):"");
}
let editionClockTimer=null;
function renderNewsOperations(){
 const status=document.getElementById("ut-status"), update=document.getElementById("ut-update"), root=document.getElementById("view-times");
 if(!root||!status||!update)return;
 let ops=document.getElementById("ut-news-operations");
 if(!ops){ops=E("details","ut-operations");ops.id="ut-news-operations";status.closest("div").after(ops);}
 let clock=document.getElementById("ut-edition-clock");
 if(!clock){clock=E("p","ut-operations");clock.id="ut-edition-clock";ops.before(clock);}
 renderEditionClock();if(!editionClockTimer)editionClockTimer=setInterval(renderEditionClock,1000);
 const last=snapshot.last_successful_update,attempt=snapshot.last_attempted_at;
 update.textContent=last&&fmt(last)?fmt(last)+" IST":tr("never");
 const checks=snapshot.source_checks||{},enabled=sources.filter(s=>s.ingestion_enabled===true);
 const failed=enabled.some(s=>["failed","partial"].includes(checks[s.id]?.status));
 const age=last?Date.now()-Date.parse(last):NaN;
 const stale=!!last&&(!Number.isFinite(age)||age>14*60*60*1000||snapshot.status==="stale");
 status.textContent=failed||snapshot.status==="partial"?opsLabel(7):stale?opsLabel(6):snapshot.status==="unavailable"?opsLabel(10):last?tr("sourceChecked"):tr("approval");
 const badge=document.getElementById("ut-update-mode");if(badge)badge.textContent="PIB · "+opsLabel(snapshot.update_mode==="github_actions"?5:4);
 const detail=E("div","ut-operations-detail");
 detail.append(E("p","",opsLabel(0)+": "+(attempt&&fmt(attempt)?fmt(attempt)+" IST":tr("never"))),
  E("p","",opsLabel(1)+": "+(snapshot.articles||[]).length+" · "+opsLabel(3)+": "+opsLabel(snapshot.update_mode==="github_actions"?5:4)),
  E("p","",opsLabel(2)+": "+enabled.map(s=>s.official_source_name+" — "+(["failed","partial"].includes(checks[s.id]?.status)?opsLabel(10):["success","success_empty"].includes(checks[s.id]?.status)?opsLabel(9):opsLabel(8))).join(" · ")));
 ops.replaceChildren(E("summary","",opsLabel(2)),detail);
}
function render(){
 renderNewsOperations();
 const list=filtered(),all=np.sorted(snapshot.articles||[]),front=np.front(all.filter(publicNews));
  renderCoverage(all);
 const f=document.getElementById("ut-feature"),sec=document.getElementById("ut-secondary"),r=document.getElementById("ut-results"),groups=document.getElementById("ut-category-sections");if(!f)return;
 const ticker=document.getElementById("ut-ticker"),latest=front[0],latestSource=latest?sources.find(x=>x.id===latest.source_id):null;
 const emptyTitle=document.getElementById("ut-empty-title"),emptyCopy=document.getElementById("ut-empty-text"),undated=all.filter(a=>!a.published_at).length;
 if(emptyTitle)emptyTitle.textContent=tr("newsStatusTitle");
 if(emptyCopy)emptyCopy.textContent=!all.length?tr("emptyText"):undated?tr("newsStatusUndated").replace("{total}",String(all.length)).replace("{undated}",String(undated)):tr("newsStatusAvailable").replace("{total}",String(all.length));
 if(ticker)ticker.textContent=latest?[np.bucket(latest)==="72h"?nl(16):tr("latestBadge"),displayTitle(latest),latestSource?.official_source_name,publicationText(latest)].filter(Boolean).join(" · "):nl(12);
 const filtering=Boolean((document.getElementById("ut-search")?.value||"").trim()||document.getElementById("ut-category")?.value||document.getElementById("ut-source")?.value||document.getElementById("ut-geo")?.value||document.getElementById("ut-date-filter")?.value!=="recent");
 const paper=document.getElementById("ut-paper"),results=document.getElementById("ut-results-section"),status=document.getElementById("ut-news-status");
 let badge=document.getElementById("ut-front-freshness");if(!badge){badge=E("p","ut-card-meta");badge.id="ut-front-freshness";paper.querySelector("h2")?.after(badge);}
 badge.textContent=nl(front.length&&np.bucket(front[0])==="72h"?16:3);
 paper.hidden=filtering||!front.length;results.hidden=!filtering;groups.hidden=filtering||!front.length;status.hidden=filtering||!!front.length;
 [f,sec,r,groups].forEach(n=>n?.replaceChildren());
 if(!list.length){if(filtering)r.append(E("p","ut-empty-result",nl(12)));renderCoverage(all);return}
 const categoryText=a=>categories.find(x=>x[0]===a.category)?.[1][["en","hi","ur","mr"].indexOf(lang())]||"";
 const makeArticleCard=(a,featured=false)=>{
   const card=E("article","ut-news-card"+(featured?" ut-feature-card":""));
   card.append(E("p","ut-card-category",categoryText(a)));
   card.append(makeButton(displayTitle(a),"open",String(a.id),"ut-card-title"));
   if(a.summary){const v=newsSummary(a);card.append(E("p","ut-card-summary",v?v.text+(v.kind==="machine_translation"?" · "+translatedLabel("machine"):""):translatedLabel("unavailable")));}
   const src=sources.find(x=>x.id===a.source_id),meta=E("div","ut-card-meta");
   meta.append(E("span","",src?.official_source_name||""),E("span","",publicationText(a)));
   let safe="";try{const u=new URL(a.source_url),allowed=[src?.official_url,src?.feed_url].filter(Boolean).map(v=>new URL(v).origin);if(publicNews(a)&&u.protocol==="https:"&&src&&allowed.includes(u.origin)&&!u.username&&!u.password&&!u.port)safe=u.href}catch(_){}
   if(safe){const link=E("a","ut-source-link",tr("official"));link.href=safe;link.target="_blank";link.rel="noopener noreferrer";meta.append(link)}
   card.append(meta);return card;
 };
 if(filtering){list.forEach(a=>r.append(makeArticleCard(a)));return}
 f.append(makeArticleCard(front[0],true));f.dataset.count=String(Math.min(front.length,3));
 front.slice(1,3).forEach(a=>sec.append(makeArticleCard(a)));
 const byCategory=new Map();list.forEach(a=>{if(!byCategory.has(a.category))byCategory.set(a.category,[]);byCategory.get(a.category).push(a)});
 categories.forEach(([id,labels])=>{
   const items=byCategory.get(id);if(!items?.length)return;
   const section=E("section","ut-category-section");section.append(E("h2","ut-section-heading",labels[["en","hi","ur","mr"].indexOf(lang())]));
   const grid=E("div","ut-news-grid");items.forEach(a=>{if(front.slice(0,3).includes(a)){const link=makeButton(displayTitle(a),"open",String(a.id),"ut-index-link");grid.append(link)}else grid.append(makeArticleCard(a))});section.append(grid);groups.append(section);
 });
}
let activeArticleId=null,showOriginal=false;
function renderCoverage(all){
 let box=document.getElementById("ut-sector-coverage");
 if(!box){box=E("details","ut-operations");box.id="ut-sector-coverage";document.getElementById("ut-category-sections")?.after(box);}
 const recent=all.filter(a=>publicNews(a)&&["24h","72h"].includes(np.bucket(a)));
 const content=E("div","ut-operations-detail");
 categories.forEach(([id,names])=>{const count=recent.filter(a=>a.category===id).length;
   content.append(E("p","",names[["en","hi","ur","mr"].indexOf(lang())]+" · "+(count||nl(12))));});
 box.replaceChildren(E("summary","",nl(15)),content);
}
function openArticle(id,original=false) {
  const a = (snapshot.articles || []).find(x => x.id === id);
  if (!a) return;
  const src = sources.find(x => x.id === a.source_id);
  activeArticleId=id; showOriginal=original;
  const title=newsTitle(a,original),summary=newsSummary(a,original);
  document.getElementById("ut-article-title").textContent = title ? title.text+(title.kind==="machine_translation"?" · "+translatedLabel("machine"):"") : displayTitle(a);
  const toggle=document.getElementById("ut-original-toggle");toggle.textContent=translatedLabel(original?"selected":"original");toggle.setAttribute("aria-pressed",String(original));
  document.getElementById("ut-article-meta").textContent = [src?.official_source_name, tr("officialRelease"),
    publicationText(a), tr("measureUnassessed")].filter(Boolean).join(" · ");
  document.getElementById("ut-article-summary").textContent = a.summary ? (summary ? summary.text+(summary.kind==="machine_translation"?" · "+translatedLabel("machine"):"") : translatedLabel("unavailable")) : "";
  const link = document.getElementById("ut-article-source");
  let safe = "";
  try {
    const u = new URL(a.source_url), allowed = [src?.official_url, src?.feed_url].filter(Boolean).map(v => new URL(v).origin);
    if (publicNews(a) && u.protocol === "https:" && src && allowed.includes(u.origin) && !u.username && !u.password && !u.port) safe = u.href;
  } catch (_) {}
  link.hidden = !safe;
  if (!original && title?.sourceUrl) safe=title.sourceUrl;
  if (safe) link.href = safe; else link.removeAttribute("href");
  window.UdyamTimesImpact?.render(a,original);
  const dialog=document.getElementById("ut-dialog");if(!dialog.open)dialog.showModal?.();
}
// Each public snapshot is validated and committed independently.
const snapshotFiles={
 news:["udyam-times.json",v=>v?.schema_version===1&&Array.isArray(v.articles)&&Array.isArray(v.editions)],
 sources:["udyam-times-sources.json",v=>Array.isArray(v?.sources)],
 market:["udyam-times-market.json",v=>v?.schema_version===1&&Array.isArray(v.market_prices?.records)&&Array.isArray(v.msp?.records)]
};
const loads=new Map(),loadStates={news:"loading",sources:"loading",market:"loading"};
const loadCopy={
 en:["Loading…","Showing the last validated snapshot. Refresh failed.","This section could not be loaded."],
 hi:["लोड हो रहा है…","अंतिम सत्यापित स्नैपशॉट दिखाया जा रहा है। अपडेट विफल रहा।","यह भाग लोड नहीं हो सका।"],
 ur:["لوڈ ہو رہا ہے…","آخری تصدیق شدہ اسنیپ شاٹ دکھایا جا رہا ہے۔ تازہ کاری ناکام رہی۔","یہ حصہ لوڈ نہیں ہو سکا۔"],
 mr:["लोड होत आहे…","शेवटचा सत्यापित स्नॅपशॉट दिसत आहे. अद्यतन अयशस्वी झाले.","हा भाग लोड झाला नाही."]
};
function loadNotice(id,state){
 const box=document.getElementById(id);if(!box)return;
 box.hidden=state==="ready";
 if(id==="ut-error")box.classList.toggle("hidden",box.hidden);
 const words=loadCopy[lang()],p=box.querySelector("p"),b=box.querySelector("button");
 if(p)p.textContent=words[state==="loading"?0:state==="stale"?1:2];
 if(b){b.hidden=state==="loading";b.textContent=tr("retry");}
}
function renderArchive(){
 const box=document.getElementById("ut-archives");if(!box)return;
 box.replaceChildren();const groups=new Map();
 const slots=snapshot.publication_editions||[],api=window.UdyamTimesEditions;
 if(api&&slots.length){
  const heading=E("h3","ut-section-heading",api.label(6,lang()));box.append(heading);
  slots.forEach(slot=>{
   const d=E("details","mt-2 rounded-lg border border-slate-200 p-3");
   const stamp=new Intl.DateTimeFormat(lang(),{timeZone:"Asia/Kolkata",dateStyle:"medium"}).format(new Date(slot.scheduled_at));
   d.append(E("summary","cursor-pointer font-semibold",stamp+" · "+api.label(slot.kind==="morning"?0:1,lang())));
   slot.article_ids.map(id=>(snapshot.articles||[]).find(a=>a.id===id)).filter(Boolean).forEach(a=>d.append(makeButton(displayTitle(a),"open",String(a.id),"ut-index-link block")));
   box.append(d);
  });
 }
 np.sorted(snapshot.articles||[]).forEach(a=>{
   const p=np.published(a),key=p===null?nl(14):np.dayKey(p);
   if(!groups.has(key))groups.set(key,[]);groups.get(key).push(a);
 });
 if(!groups.size){box.textContent=nl(12);return;}
 groups.forEach((articles,day)=>{
   const details=E("details","mt-2 rounded-lg border border-slate-200 p-3");
   details.append(E("summary","cursor-pointer font-semibold",day));
   articles.forEach(a=>details.append(makeButton(displayTitle(a),"open",String(a.id),"ut-index-link block")));box.append(details);
 });
}

function refreshSourceOptions(){
 const ss=document.getElementById("ut-source");if(!ss)return;
 const old=ss.value;
 ss.replaceChildren(...[["",tr("allSources")],...sources.map(s=>[s.id,s.official_source_name])].map(([v,l])=>{
   const o=E("option","",l);o.value=v;return o;
 }));
 if(sources.some(s=>s.id===old))ss.value=old;
}
function redrawDataset(kind){
 if(kind==="news"){render();renderArchive();}
 if(kind==="sources"){refreshSourceOptions();renderSources();render();}
 if(kind==="market"){renderMarket();}
}
function loadDataset(kind){
 if(loads.has(kind))return loads.get(kind);
 const [file,valid]=snapshotFiles[kind],key="udyam-times:v1:"+kind;
 const notice=kind==="news"?"ut-error":kind==="sources"?"ut-sources-error":"ut-market-error";
 loadNotice(notice,"loading");
 const task=(async()=>{
   try{
     const response=await fetch(new URL("./frontend/assets/"+file,document.baseURI),{cache:"no-store",credentials:"same-origin"});
     if(!response.ok)throw Error("HTTP");
     const value=JSON.parse((await response.text()).replace(/^\uFEFF/,""));
     if(!valid(value))throw Error("schema");
     if(kind==="news")snapshot=value;
     if(kind==="sources")sources=value.sources;
     if(kind==="market")marketSnapshot=value;
     try{sessionStorage.setItem(key,JSON.stringify(value));}catch(_){}
     loadStates[kind]="ready";
   }catch(_){
     const existing=kind==="news"?snapshot.articles?.length:kind==="sources"?sources.length:marketSnapshot?.market_prices;
     if(existing)loadStates[kind]="stale";
     else{
       try{
         const cached=JSON.parse(sessionStorage.getItem(key)||"null");
         if(valid(cached)){
           if(kind==="news")snapshot=cached;
           if(kind==="sources")sources=cached.sources;
           if(kind==="market")marketSnapshot=cached;
           loadStates[kind]="stale";
         }else loadStates[kind]="error";
       }catch(_){loadStates[kind]="error";}
     }
   }
   loadNotice(notice,loadStates[kind]);
   try{redrawDataset(kind);}catch(_){
     // Rendering errors must not be reported as network or snapshot failures.
     const box=document.getElementById("ut-render-error");if(box)box.hidden=false;
   }
 })().finally(()=>loads.delete(kind));
 loads.set(kind,task);return task;
}
async function load(){
 const err=document.getElementById("ut-render-error");if(err)err.hidden=true;
 const jobs=Object.keys(snapshotFiles).map(loadDataset);
 await Promise.allSettled([...jobs,window.UdyamTimesImpact?.load(),localization()?.load()]);
 render();renderArchive();renderMarket();
}
function localize(){const root=document.getElementById("view-times");if(!root)return;root.lang=lang();root.dir=lang()==="ur"?"rtl":"ltr";
 root.querySelectorAll("[data-ut-label]").forEach(n=>n.textContent=tr(n.dataset.utLabel));
 root.querySelectorAll("[data-ut-category]").forEach(n=>{const c=categories.find(x=>x[0]===n.dataset.utCategory);n.textContent=c?c[1][["en","hi","ur","mr"].indexOf(lang())]:tr("all");});
 ["nav-times","mobile-times"].forEach(id=>{const n=document.getElementById(id);if(n)n.textContent=tr("nav");});
 const editionLabels={
 en:["From Farms to Factories — Empowering Bharat.","Verified updates"],
 hi:["खेतों से कारखानों तक — भारत को सशक्त बनाना।","सत्यापित अपडेट"],
 ur:["کھیتوں سے کارخانوں تک — بھارت کو بااختیار بنانا۔","تصدیق شدہ اپ ڈیٹس"],
 mr:["शेतांपासून कारखान्यांपर्यंत — भारताचे सक्षमीकरण.","सत्यापित अद्यतने"]};
 document.getElementById("ut-tagline").textContent=editionLabels[lang()][0];
 document.getElementById("ut-verified-label").textContent=editionLabels[lang()][1];
 const df=document.getElementById("ut-date-filter"),gf=document.getElementById("ut-geo");
 [[df,[["recent",2],["24h",3],["today",4],["yesterday",5],["week",6],["archive",7]]],[gf,[["",8],["national",9],["madhya_pradesh",10]]]].forEach(([el,opts])=>{
   if(!el)return;const old=el.value;el.replaceChildren(...opts.map(([v,i])=>{const o=E("option","",nl(i));o.value=v;return o;}));el.value=old;
   if(el.parentElement?.firstElementChild)el.parentElement.firstElementChild.textContent=nl(el===df?0:1);
 });
 const allSources=document.getElementById("ut-source")?.querySelector('option[value=""]');if(allSources)allSources.textContent=tr("allSources");
 const lastLabel=document.getElementById("ut-update")?.previousElementSibling;if(lastLabel)lastLabel.textContent=tr("last")+": ";
 document.getElementById("ut-search").setAttribute("aria-label",tr("search"));document.getElementById("ut-date").textContent=new Intl.DateTimeFormat(lang(),{dateStyle:"full",timeZone:"Asia/Kolkata"}).format(new Date());document.getElementById("ut-search").placeholder=tr("search");const c=document.getElementById("ut-category"),old=c.value;c.replaceChildren();[["",tr("all")],...categories.map(x=>[x[0],x[1][["en","hi","ur","mr"].indexOf(lang())]])].forEach(([v,l])=>{const o=E("option","",l);o.value=v;c.append(o)});c.value=old;render();renderMarket();renderArchive();renderSources();Object.keys(loadStates).forEach(k=>{if(loadStates[k]!=="ready")loadNotice(k==="news"?"ut-error":k==="sources"?"ut-sources-error":"ut-market-error",loadStates[k])});window.UdyamTimesImpact?.refresh();if(activeArticleId&&document.getElementById("ut-dialog")?.open)openArticle(activeArticleId,showOriginal)}
function init(){const sv=document.getElementById("view-schemes"),nav=document.querySelector("header nav"),drawer=document.getElementById("mobileNavDrawer");if(!sv||!nav||!drawer)return;const n=E("button","nav-link whitespace-nowrap rounded-lg px-2.5 py-1.5 text-slate-700 transition-colors hover:bg-[#EAF5EC] hover:text-[#14532D] xl:px-3",tr("nav"));n.id="nav-times";n.type="button";n.addEventListener("click",()=>window.switchView?.("times"));nav.insertBefore(n,document.getElementById("nav-assistant"));const m=E("button","block w-full rounded-lg px-3 py-2 text-left text-xs font-semibold text-slate-700 hover:bg-[#EAF5EC] hover:text-[#14532D]",tr("nav"));m.id="mobile-times";m.type="button";m.addEventListener("click",()=>{window.switchView?.("times");window.toggleMobileMenu?.(false)});drawer.insertBefore(m,drawer.querySelector("button[onclick*='assistant']"));sv.before(build());document.addEventListener("click",e=>{const b=e.target.closest("[data-ut-action]");if(!b)return;switch(b.dataset.utAction){case"category":document.getElementById("ut-category").value=b.dataset.utValue||"";render();break;case"retry":load();break;case"retry-data":loadDataset(b.dataset.utValue);break;case"open":openArticle(b.dataset.utValue);break;case"original":if(activeArticleId)openArticle(activeArticleId,!showOriginal);break;case"close":document.getElementById("ut-dialog").close();break;case"view":document.getElementById("ut-dialog").close();window.switchView?.(b.dataset.utValue);break}});["ut-search","ut-category","ut-source","ut-date-filter","ut-geo"].forEach(id=>document.getElementById(id).addEventListener(id==="ut-search"?"input":"change",render));["ut-market-commodity","ut-market-variety","ut-market-name","ut-market-state","ut-market-district","ut-msp-crop"].forEach(id=>document.getElementById(id).addEventListener("input",()=>{marketPage=0;renderMarket()}));["ut-msp-season","ut-msp-year","ut-market-sort"].forEach(id=>document.getElementById(id).addEventListener("change",()=>{marketPage=0;renderMarket()}));document.getElementById("ut-dialog").addEventListener("click",e=>{if(e.target===e.currentTarget)e.currentTarget.close()});new MutationObserver(localize).observe(document.documentElement,{attributes:true,attributeFilter:["lang"]});localize();load()}
// Static markup guarantees navigation and a fallback view. Keep initialization idempotent
// so a reload or future markup change cannot insert duplicate navigation/view IDs.
init=function(){
 const nav=document.getElementById("mainNavigation"),drawer=document.getElementById("mobileNavDrawer");
 let n=document.getElementById("nav-times");
 if(!n&&nav){n=E("button","nav-link whitespace-nowrap rounded-lg px-2.5 py-1.5 text-slate-700 transition-colors hover:bg-[#EAF5EC] hover:text-[#14532D] xl:px-3",tr("nav"));n.id="nav-times";n.type="button";n.addEventListener("click",()=>window.switchView?.("times"));nav.insertBefore(n,document.getElementById("nav-assistant"));}
 let m=document.getElementById("mobile-times");
 if(!m&&drawer){m=E("button","block w-full rounded-lg px-3 py-2 text-left text-xs font-semibold text-slate-700 hover:bg-[#EAF5EC] hover:text-[#14532D]",tr("nav"));m.id="mobile-times";m.type="button";m.addEventListener("click",()=>{window.switchView?.("times");window.toggleMobileMenu?.(false)});drawer.insertBefore(m,drawer.querySelector("button[onclick*='assistant']"));}
 const existing=document.getElementById("view-times");if(existing&&!existing.querySelector("#ut-search"))existing.replaceWith(build());
 if(!document.getElementById("view-times"))document.getElementById("view-schemes")?.before(build());
 if(!document.getElementById("ut-search"))return;
 document.addEventListener("click",e=>{const b=e.target.closest("[data-ut-action]");if(!b)return;switch(b.dataset.utAction){case"category":document.getElementById("ut-category").value=b.dataset.utValue||"";render();break;case"retry":load();break;case"retry-data":loadDataset(b.dataset.utValue);break;case"open":openArticle(b.dataset.utValue);break;case"original":if(activeArticleId)openArticle(activeArticleId,!showOriginal);break;case"close":document.getElementById("ut-dialog").close();break;case"view":document.getElementById("ut-dialog").close();window.switchView?.(b.dataset.utValue);break}});
 ["ut-search","ut-category","ut-source","ut-date-filter","ut-geo"].forEach(id=>document.getElementById(id)?.addEventListener(id==="ut-search"?"input":"change",render));
 ["ut-market-commodity","ut-market-variety","ut-market-name","ut-market-state","ut-market-district","ut-msp-crop"].forEach(id=>document.getElementById(id)?.addEventListener("input",()=>{marketPage=0;renderMarket()}));
 ["ut-msp-season","ut-msp-year","ut-market-sort"].forEach(id=>document.getElementById(id)?.addEventListener("change",()=>{marketPage=0;renderMarket()}));
 document.getElementById("ut-dialog")?.addEventListener("click",e=>{if(e.target===e.currentTarget)e.currentTarget.close()});
 new MutationObserver(localize).observe(document.documentElement,{attributes:true,attributeFilter:["lang"]});localize();load()
};
window.udyamTimes={retry:load,refreshLanguage:localize,marketDataIsStale};if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init,{once:true});else init()
})();

}

/* Budget editions use a reviewed local snapshot. No external fetch or writes. */
(function(root,factory){
  const api=factory(root);
  if(typeof module==="object"&&module.exports) module.exports.budget=api;
  else { root.UdyamTimesBudget=api; if(root.document.readyState==="loading") root.document.addEventListener("DOMContentLoaded",api.init,{once:true}); else api.init(); }
})(typeof globalThis!=="undefined"?globalThis:this,function(root){
  "use strict";
  const hosts=new Set(["www.indiabudget.gov.in","www.pib.gov.in","finance.mp.gov.in"]);
  const sectors=["agriculture","dairy","fisheries","msme","food","rural","credit","storage","energy","infrastructure","tax","trade"];
  const sectorNames=["Agriculture and farmers","Dairy and livestock","Poultry and fisheries","MSME and manufacturing","Food processing","Rural development and entrepreneurship","Banking and agricultural credit","Warehousing and cold storage","Renewable energy","Infrastructure and logistics","Taxation","Exports and trade"];
  const labels={
    en:["Budget special editions","Edition","Union Budget","State Budget","Financial year","State","Sector","All sectors","Madhya Pradesh","Official documents","Budget estimates","Previous year","Selected year","Change","No comparable figures available.","Source review required before publishing details.","Publication date","Reviewed","Source","Proposed","Official facts","Editorial interpretation","Why it matters","Who may be affected","Potential opportunity","Risks and limitations","Next steps","Related business ideas","Related schemes","Investment calculator","Profit calculator","Create a business plan","Topic links do not confirm eligibility.","Figures are departmental totals in ₹ crore. BE = Budget Estimate, RE = Revised Estimate, Actual = expenditure. These are not individual subsidies.","English source summaries","Loading budget editions…","Budget editions could not be loaded.","Retry","No announcements match this selection.","Historical estimates","No verified edition for this selection."],
    hi:["बजट विशेष संस्करण","संस्करण","केंद्रीय बजट","राज्य बजट","वित्तीय वर्ष","राज्य","क्षेत्र","सभी क्षेत्र","मध्य प्रदेश","आधिकारिक दस्तावेज़","बजट अनुमान","पिछला वर्ष","चयनित वर्ष","बदलाव","तुलनीय आंकड़े उपलब्ध नहीं।","विवरण प्रकाशित करने से पहले स्रोत की समीक्षा आवश्यक है।","प्रकाशन तिथि","समीक्षित","स्रोत","प्रस्तावित","आधिकारिक तथ्य","संपादकीय व्याख्या","यह क्यों महत्वपूर्ण है","कौन प्रभावित हो सकता है","संभावित अवसर","जोखिम और सीमाएं","अगले कदम","संबंधित व्यवसाय विचार","संबंधित योजनाएं","निवेश कैलकुलेटर","लाभ कैलकुलेटर","व्यवसाय योजना बनाएं","विषय संबंध से पात्रता की पुष्टि नहीं होती।","आंकड़े करोड़ रुपये में विभागीय कुल हैं। BE = बजट अनुमान, RE = संशोधित अनुमान, Actual = वास्तविक व्यय। ये व्यक्तिगत सब्सिडी नहीं हैं।","अंग्रेज़ी स्रोत सारांश","बजट संस्करण लोड हो रहे हैं…","बजट संस्करण लोड नहीं हो सके।","पुनः प्रयास करें","इस चयन में कोई घोषणा नहीं मिली।","ऐतिहासिक अनुमान","इस चयन के लिए सत्यापित संस्करण नहीं है।"],
    ur:["بجٹ کے خصوصی ایڈیشن","ایڈیشن","مرکزی بجٹ","ریاستی بجٹ","مالی سال","ریاست","شعبہ","تمام شعبے","مدھیہ پردیش","سرکاری دستاویزات","بجٹ تخمینے","گزشتہ سال","منتخب سال","تبدیلی","قابل موازنہ اعداد دستیاب نہیں۔","تفصیلات کی اشاعت سے پہلے ماخذ کا جائزہ ضروری ہے۔","اشاعت کی تاریخ","جائزہ لیا گیا","ماخذ","مجوزہ","سرکاری حقائق","ادارتی تشریح","یہ کیوں اہم ہے","کون متاثر ہو سکتا ہے","ممکنہ موقع","خطرات اور حدود","اگلے اقدامات","متعلقہ کاروباری خیالات","متعلقہ اسکیمیں","سرمایہ کاری کیلکولیٹر","منافع کیلکولیٹر","کاروباری منصوبہ بنائیں","موضوعی روابط اہلیت کی تصدیق نہیں کرتے۔","اعداد کروڑ روپے میں محکمانہ مجموعے ہیں۔ BE = بجٹ تخمینہ، RE = نظر ثانی شدہ تخمینہ، Actual = حقیقی خرچ۔ یہ انفرادی سبسڈی نہیں۔","انگریزی ماخذ کے خلاصے","بجٹ ایڈیشن لوڈ ہو رہے ہیں…","بجٹ ایڈیشن لوڈ نہیں ہو سکے۔","دوبارہ کوشش کریں","اس انتخاب میں کوئی اعلان نہیں ملا۔","تاریخی تخمینے","اس انتخاب کے لیے تصدیق شدہ ایڈیشن نہیں۔"],
    mr:["अर्थसंकल्प विशेष आवृत्त्या","आवृत्ती","केंद्रीय अर्थसंकल्प","राज्य अर्थसंकल्प","आर्थिक वर्ष","राज्य","क्षेत्र","सर्व क्षेत्रे","मध्य प्रदेश","अधिकृत दस्तऐवज","अर्थसंकल्पीय अंदाज","मागील वर्ष","निवडलेले वर्ष","बदल","तुलना करण्यायोग्य आकडे उपलब्ध नाहीत.","तपशील प्रकाशित करण्यापूर्वी स्रोताचे पुनरावलोकन आवश्यक आहे.","प्रकाशन तारीख","पुनरावलोकन केले","स्रोत","प्रस्तावित","अधिकृत तथ्ये","संपादकीय स्पष्टीकरण","हे महत्त्वाचे का","कोण प्रभावित होऊ शकते","संभाव्य संधी","धोके आणि मर्यादा","पुढील पावले","संबंधित व्यवसाय कल्पना","संबंधित योजना","गुंतवणूक कॅल्क्युलेटर","नफा कॅल्क्युलेटर","व्यवसाय योजना तयार करा","विषयाशी संबंधित दुवे पात्रतेची खात्री देत नाहीत.","आकडे कोटी रुपयांतील विभागीय एकूण आहेत. BE = अर्थसंकल्पीय अंदाज, RE = सुधारित अंदाज, Actual = प्रत्यक्ष खर्च. हे वैयक्तिक अनुदान नाही.","इंग्रजी स्रोत सारांश","अर्थसंकल्प आवृत्त्या लोड होत आहेत…","आवृत्त्या लोड झाल्या नाहीत.","पुन्हा प्रयत्न करा","या निवडीत घोषणा नाहीत.","ऐतिहासिक अंदाज","या निवडीसाठी सत्यापित आवृत्ती नाही."]
  };
  const keys=["title","edition","union","state","year","region","sector","all","mp","docs","estimates","previous","current","change","noCompare","metadata","published","reviewed","source","proposed","facts","editorial","why","who","opportunity","risk","steps","ideas","schemes","investment","profit","plan","topical","units","english","loading","error","retry","empty","historical","unavailable"];
  const policyLabels={en:{approved:"Approved",notified:"Notified",operational:"Operational"},hi:{approved:"स्वीकृत",notified:"अधिसूचित",operational:"संचालित"},ur:{approved:"منظور شدہ",notified:"اطلاع شدہ",operational:"فعال"},mr:{approved:"मंजूर",notified:"अधिसूचित",operational:"कार्यरत"}};
  const translatedSectors={
    hi:["कृषि और किसान","डेयरी और पशुधन","पोल्ट्री और मत्स्य","एमएसएमई और विनिर्माण","खाद्य प्रसंस्करण","ग्रामीण विकास और उद्यमिता","बैंकिंग और कृषि ऋण","भंडारण और शीत भंडारण","नवीकरणीय ऊर्जा","बुनियादी ढांचा और परिवहन","कराधान","निर्यात और व्यापार"],
    ur:["زراعت اور کسان","ڈیری اور مویشی","پولٹری اور ماہی گیری","ایم ایس ایم ای اور صنعت","غذائی پروسیسنگ","دیہی ترقی اور کاروبار","بینکاری اور زرعی قرض","گودام اور سرد ذخیرہ","قابل تجدید توانائی","بنیادی ڈھانچہ اور نقل و حمل","ٹیکس","برآمدات اور تجارت"],
    mr:["शेती आणि शेतकरी","दुग्धव्यवसाय आणि पशुधन","कुक्कुटपालन आणि मत्स्यव्यवसाय","एमएसएमई आणि उत्पादन","अन्न प्रक्रिया","ग्रामीण विकास आणि उद्योजकता","बँकिंग आणि कृषी कर्ज","गोदाम आणि शीतगृह","अक्षय ऊर्जा","पायाभूत सुविधा आणि वाहतूक","कर","निर्यात आणि व्यापार"]};
  const policyLabel=(key,lang)=>policyLabels[lang]?.[key]||policyLabels.en[key]||tr(key,lang);
  const tr=(key,lang)=>((labels[lang]||labels.en)[keys.indexOf(key)]||labels.en[keys.indexOf(key)]||"");
  function safeUrl(value){
    try{const u=new URL(value);return u.protocol==="https:"&&hosts.has(u.hostname)&&!u.username&&!u.password&&!u.port?u.href:"";}catch(_){return "";}
  }
  function validYear(y){return typeof y==="string"&&/^\d{4}-\d{2}$/.test(y)&&((Number(y.slice(0,4))+1)%100===Number(y.slice(5)));}
  function allocation(a,year){
    if(!a||!sectors.includes(a.sector)||typeof a.category!=="string"||!a.category.trim()||a.unit!=="INR_crore"||!["BE","RE","Actual"].includes(a.estimate)||
       !validYear(year)||!Number.isFinite(a.current)||a.current<0||!safeUrl(a.source_url))return null;
    const comparable=a.previous_estimate===a.estimate&&validYear(a.previous_year)&&Number(a.previous_year.slice(0,4))+1===Number(year.slice(0,4))&&Number.isFinite(a.previous)&&a.previous>=0;
    return {...a,comparable,percent:comparable&&a.previous>0?(a.current-a.previous)/a.previous*100:null};
  }
  function edition(e){
    if(!e||!["union","state"].includes(e.kind)||!validYear(e.year)||!["reviewed","historical_estimates","metadata_only"].includes(e.status)||
       !["union","mp"].includes(e.source_id)||typeof e.publication_date!=="string"||!/^\d{4}-\d{2}-\d{2}$/.test(e.publication_date))return null;
    if(e.kind==="state"&&(e.state!=="Madhya Pradesh"||e.source_id!=="mp"||e.status!=="metadata_only"))return null;
    if(e.kind==="union"&&(e.state||e.source_id!=="union"))return null;
    const docs=(Array.isArray(e.documents)?e.documents:[]).filter(d=>d&&typeof d.label==="string"&&safeUrl(d.url));
    const rows=e.status==="metadata_only"?[]:(Array.isArray(e.allocations)?e.allocations:[]).map(a=>allocation(a,e.year)).filter(Boolean);
    const announcements=e.status==="reviewed"?(Array.isArray(e.announcements)?e.announcements:[]).filter(a=>a&&sectors.includes(a.sector)&&["proposed","approved","notified","operational"].includes(a.status)&&typeof a.title==="string"&&typeof a.summary==="string"&&safeUrl(a.source_url)&&(a.status==="proposed"||(a.status_evidence&&safeUrl(a.status_evidence.url)&&typeof a.status_evidence.reference==="string"&&a.status_evidence.reference.trim()))):[];
    return {...e,documents:docs,allocations:rows,announcements};
  }
  function init(){
    const box=root.document.getElementById("ut-budget-edition"); if(!box)return;
    let data=null,selection={kind:"union",state:"Madhya Pradesh",year:"2026-27",sector:""},pending=false;
    const doc=root.document;
    const language=()=>doc.documentElement.lang||"en";
    const t=k=>tr(k,language());
    const local=value=>{const l=root.UdyamTimesLocalization,v=l?.text(value,"en",language());return v?.text||l?.label("unavailable",language())||"";};
    function el(tag,cls="",value=""){const n=doc.createElement(tag);if(cls)n.className=cls;if(value)n.textContent=value;return n;}
    function link(label,url){const href=safeUrl(url);if(!href)return null;const a=el("a","inline-flex min-h-10 items-center rounded-lg border border-emerald-200 px-3 py-2 text-sm font-semibold text-[#14532D] underline",label);a.href=href;a.target="_blank";a.rel="noopener noreferrer";return a;}
    function button(label,fn){const b=el("button","min-h-10 rounded-lg border border-emerald-300 bg-white px-3 py-2 text-sm font-semibold text-[#14532D] hover:bg-emerald-50",label);b.type="button";b.addEventListener("click",fn);return b;}
    function select(label,options,value,change){
      const l=el("label","grid min-w-0 gap-1 text-xs font-semibold text-slate-700");l.append(el("span","",label));
      const s=el("select","w-full min-w-0 rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-sm");s.setAttribute("aria-label",label);
      options.forEach(([v,name])=>{const o=el("option","",name);o.value=v;s.append(o)});s.value=value;
      s.addEventListener("change",()=>{change(s.value);render()});l.append(s);return l;
    }
    function go(view,focus){root.switchView?.(view);if(focus)doc.getElementById(focus)?.focus();}
    function references(parent,a){
      const actions=el("div","mt-3 flex flex-wrap gap-2");
      actions.append(button(t("investment"),()=>go("planner","inpEquipmentCost")),button(t("profit"),()=>go("planner","inpRevenue")),button(t("plan"),()=>{go("plans");const p=doc.getElementById("manualPlanDetails");if(p)p.open=true;}));
      function lookup(kind,wanted){
        if(!Array.isArray(wanted)||!wanted.length)return;
        const output=el("div","w-full space-y-2"),b=button(t(kind==="business"?"ideas":"schemes"),async()=>{
          b.disabled=true;output.replaceChildren(el("p","text-xs text-slate-600",t("loading")));
          try{
            const result=await root.UdyamAPI.get(kind==="business"?"businesses?limit=100&offset=0":"schemes?limit=100&offset=0");
            const items=kind==="business"?root.UdyamTimesImpact.resolveBusinesses(result?.data?.items,wanted):root.UdyamTimesImpact.resolveSchemes(result?.data?.items,wanted);
            output.replaceChildren();
            if(!items.length)output.append(el("p","text-xs text-slate-600",t("unavailable")));
            if(items.length)output.append(el("p","text-xs text-slate-600",t("topical")));
            items.forEach(item=>output.append(button(item.name,async()=>{
              if(kind==="scheme"){
                const id=result?.data?.items?.find(r=>r.slug===item.slug)?.id;
                go("schemes");
                if(typeof id==="string"&&/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(id))await root.openSchemeDetail?.(id);
                return;
              }
              go("recommendations");const q=doc.getElementById("recSearchInput"),cat=doc.getElementById("recCatSelect");
              if(q)q.value=item.name;if(cat)cat.value="All";
              ["recMinInvestment","recMaxInvestment"].forEach(id=>{const n=doc.getElementById(id);if(n)n.value=""});root.applyRecFilters?.();
            })));
          }catch(_){output.replaceChildren(el("p","text-xs text-rose-800",t("error")));}finally{b.disabled=false;}
        });actions.append(b,output);
      }
      lookup("business",a.business_slugs);lookup("scheme",a.scheme_slugs);parent.append(actions);
    }
    function render(){
      box.replaceChildren(el("p","text-[10px] font-black uppercase tracking-widest text-[#228B45]","UDYAM TIMES"),el("h2","mt-1 font-serif text-xl font-bold text-[#14532D] sm:text-2xl",t("title")));
      if(!data){box.append(el("p","mt-3 text-sm text-slate-600",t(pending?"loading":"error")));if(!pending)box.append(button(t("retry"),load));return;}
      const list=data.editions.map(edition).filter(Boolean);
      const available=list.filter(e=>e.kind===selection.kind&&(e.kind==="union"||e.state===selection.state));
      const years=[...new Set(available.map(e=>e.year))].sort().reverse();
      if(years.length&&!years.includes(selection.year))selection.year=years[0];
      const controls=el("div","mt-4 grid min-w-0 gap-3 sm:grid-cols-2 lg:grid-cols-4");
      controls.append(select(t("edition"),[["union",t("union")],["state",t("state")]],selection.kind,v=>{selection.kind=v;selection.sector="";}),
        select(t("year"),years.map(y=>[y,y]),selection.year,v=>selection.year=v));
      if(selection.kind==="state")controls.append(select(t("region"),[["Madhya Pradesh",t("mp")]],selection.state,v=>selection.state=v));
      controls.append(select(t("sector"),[["",t("all")],...sectors.map((s,i)=>[s,(translatedSectors[language()]||sectorNames)[i]])],selection.sector,v=>selection.sector=v));
      box.append(controls);
      const e=available.find(x=>x.year===selection.year);if(!e){box.append(el("p","mt-3 text-sm",t("unavailable")));return;}
      const source=data.sources.find(s=>s.id===e.source_id);
      box.append(el("p","mt-3 text-xs leading-5 text-slate-600",[source?.name,t("published")+": "+e.publication_date,t("reviewed")+": "+data.review_date].filter(Boolean).join(" · ")));
      const docs=el("div","mt-3 flex flex-wrap gap-2");e.documents.forEach(d=>{const a=link(d.label,d.url);if(a)docs.append(a)});if(source){const a=link(t("source"),source.policy_url);if(a)docs.append(a);}box.append(docs);
      if(e.status==="metadata_only"){box.append(el("p","mt-4 rounded-xl bg-amber-50 p-3 text-sm text-amber-950",t("metadata")+" "+(source?.permission||"")));return;}
      if(e.status==="historical_estimates")box.append(el("p","mt-3 text-sm text-slate-600",t("historical")));
      const rows=e.allocations.filter(a=>!selection.sector||a.sector===selection.sector);
      box.append(el("h3","mt-5 font-serif text-lg font-bold text-[#14532D]",t("estimates")),el("p","mt-1 text-xs text-slate-600",t("units")));
      if(!rows.length)box.append(el("p","mt-2 text-sm text-slate-600",t("noCompare")));
      if(rows.length){
        const table=el("table","mt-3 w-full border-collapse text-start text-sm md:table"),head=el("thead","hidden bg-emerald-50 text-[#14532D] md:table-header-group"),hr=el("tr");
        [t("sector"),t("current"),t("previous"),t("change"),t("source")].forEach(label=>{const h=el("th","p-2 text-start text-xs font-bold",label);h.scope="col";hr.append(h)});head.append(hr);table.append(head);
        const body=el("tbody");
        rows.forEach(a=>{
          const row=el("tr","mb-3 block rounded-xl border border-emerald-100 bg-[#F8FBF8] p-2 md:table-row md:border-0 md:border-b");
          const cell=(label,value)=>{const c=el("td","block px-2 py-1.5 align-top md:table-cell");c.append(el("span","me-2 text-xs font-bold text-slate-600 md:hidden",label),el("span","",value));row.append(c);return c};
          cell(t("sector"),local(a.category)).classList.add("font-bold","text-[#14532D]");
          const money=n=>"₹"+n.toLocaleString("en-IN",{maximumFractionDigits:2})+" crore";
          cell(t("current"),e.year+" · "+a.estimate+" · "+money(a.current));
          cell(t("previous"),a.comparable?a.previous_year+" · "+a.previous_estimate+" · "+money(a.previous):t("noCompare"));
          cell(t("change"),a.percent===null?t("noCompare"):a.percent.toFixed(2)+"%");
          const c=cell(t("source"),"");const aLink=link(t("source"),a.source_url);if(aLink)c.append(aLink);body.append(row);
        });table.append(body);box.append(table);
      }
      const anns=e.announcements.filter(a=>!selection.sector||a.sector===selection.sector);
      if(language()!=="en")box.append(el("p","mt-4 text-xs text-slate-600",root.UdyamTimesLocalization?.label("machine",language())||""));
      if(!anns.length)box.append(el("p","mt-2 text-sm text-slate-600",t("empty")));
      anns.forEach(a=>{
        const c=el("article","mt-4 min-w-0 rounded-xl border border-amber-200 bg-amber-50 p-4");
        const sectorLabel=(translatedSectors[language()]||sectorNames)[sectors.indexOf(a.sector)];
        c.append(el("p","text-xs font-bold text-amber-900",policyLabel(a.status,language())+(a.status_as_of?" · "+a.status_as_of:"")),el("h4","mt-1 font-serif text-lg font-bold text-[#14532D]",local(a.title)),el("p","mt-1 text-xs text-slate-600",t("sector")+" · "+sectorLabel),el("p","mt-2 text-xs font-bold",t("facts")),el("p","mt-1 text-sm leading-6",local(a.summary)));
        const sourceLink=link(a.reference||t("source"),a.source_url);if(sourceLink)c.append(sourceLink);if(a.status_evidence){const evidence=link(a.status_evidence.reference,a.status_evidence.url);if(evidence)c.append(evidence);}
        if(a.impact){c.append(el("h5","mt-3 text-sm font-bold",t("editorial")));const dl=el("dl","mt-2 grid gap-2 sm:grid-cols-2");
          ["why","who","opportunity","risk","steps"].forEach(k=>{if(!a.impact[k])return;const row=el("div","rounded-lg bg-white p-3");row.append(el("dt","text-xs font-bold text-[#14532D]",t(k)),el("dd","mt-1 text-sm",local(a.impact[k])));dl.append(row)});c.append(dl);}
        if(language()!=="en"){const original=el("details","mt-3 text-sm");original.append(el("summary","cursor-pointer font-bold",root.UdyamTimesLocalization?.label("original",language())),el("p","mt-2",a.title),el("p","mt-1",a.summary));if(a.impact)Object.values(a.impact).forEach(v=>original.append(el("p","mt-1",v)));c.append(original);}
        references(c,a);box.append(c);
      });
    }
    async function load(){
      if(pending)return;pending=true;render();
      try{const response=await root.fetch(new URL("./frontend/assets/udyam-times-budget.json",doc.baseURI),{credentials:"same-origin",cache:"no-store"});if(!response.ok)throw Error();
        const parsed=JSON.parse((await response.text()).replace(/^\uFEFF/,""));if(parsed.schema_version!==1||!Array.isArray(parsed.editions)||!Array.isArray(parsed.sources))throw Error();data=parsed;
      }catch(_){/* Retain the last validated budget snapshot. */}finally{pending=false;render();}
    }
    doc.addEventListener("udyam-times-localization-ready",render);new MutationObserver(render).observe(doc.documentElement,{attributes:true,attributeFilter:["lang"]});load();
  }
  return {init,edition,allocation,validYear,safeUrl,tr,sectors};
});

