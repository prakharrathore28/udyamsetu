/* Publication-age and sector controls for Udyam Times only. */
(function(root,factory){
  const api=factory();
  if(typeof module==="object"&&module.exports)module.exports=api;
  else root.UdyamTimesNewsPolicy=api;
})(typeof globalThis!=="undefined"?globalThis:this,function(){
  "use strict";
  const sectors={
    fisheries:["Fisheries & Aquaculture","मत्स्य एवं जलीय कृषि","ماہی گیری اور آبی زراعت","मत्स्यव्यवसाय व जलसंवर्धन"],
    tax:["Taxation & GST","कर और जीएसटी","ٹیکس اور جی ایس ٹی","कर व जीएसटी"],
    schemes:["Government Schemes & Subsidies","सरकारी योजनाएं और सब्सिडी","سرکاری اسکیمیں اور سبسڈی","सरकारी योजना व अनुदान"],
    startups:["Technology & Startups","तकनीक और स्टार्टअप","ٹیکنالوجی اور اسٹارٹ اپ","तंत्रज्ञान व स्टार्टअप"],
    energy:["Renewable Energy","नवीकरणीय ऊर्जा","قابل تجدید توانائی","नवीकरणीय ऊर्जा"],
    logistics:["Transport & Logistics","परिवहन और लॉजिस्टिक्स","نقل و حمل اور لاجسٹکس","वाहतूक व लॉजिस्टिक्स"],
    commerce:["Retail & E-commerce","खुदरा और ई-कॉमर्स","ریٹیل اور ای کامرس","किरकोळ व ई-कॉमर्स"],
    skills:["Employment & Skills","रोजगार और कौशल","روزگار اور مہارتیں","रोजगार व कौशल्ये"],
    mp:["Madhya Pradesh Economy","मध्य प्रदेश की अर्थव्यवस्था","مدھیہ پردیش کی معیشت","मध्य प्रदेश अर्थव्यवस्था"]
  };
  const copy={
    en:["Publication date","Geography","Last 72 hours","Last 24 hours","Today","Yesterday","Last 7 days","Archive","All regions","National","Madhya Pradesh","Earlier this week","No recent verified news","Publication time assumes IST; source omitted timezone","Undated source headlines","Sector coverage","72-hour fallback"],
    hi:["प्रकाशन तिथि","भौगोलिक क्षेत्र","पिछले 72 घंटे","पिछले 24 घंटे","आज","कल","पिछले 7 दिन","अभिलेख","सभी क्षेत्र","राष्ट्रीय","मध्य प्रदेश","इस सप्ताह पहले","हाल का सत्यापित समाचार नहीं","स्रोत में समय क्षेत्र नहीं है, IST माना गया है","बिना तिथि के स्रोत शीर्षक","क्षेत्र कवरेज","72 घंटे का विकल्प"],
    ur:["اشاعت کی تاریخ","جغرافیہ","گزشتہ 72 گھنٹے","گزشتہ 24 گھنٹے","آج","گزشتہ روز","گزشتہ 7 دن","محفوظات","تمام علاقے","قومی","مدھیہ پردیش","اس ہفتے پہلے","حالیہ تصدیق شدہ خبر نہیں","ماخذ میں ٹائم زون نہیں، IST فرض کیا گیا ہے","بغیر تاریخ کی سرخیاں","شعبہ وار خبریں","72 گھنٹے کا متبادل"],
    mr:["प्रकाशन तारीख","भौगोलिक क्षेत्र","मागील 72 तास","मागील 24 तास","आज","काल","मागील 7 दिवस","संग्रह","सर्व प्रदेश","राष्ट्रीय","मध्य प्रदेश","या आठवड्यात आधी","अलीकडील सत्यापित बातमी नाही","स्रोतात वेळ क्षेत्र नाही, IST गृहीत धरले आहे","तारीख नसलेली शीर्षके","क्षेत्रनिहाय बातम्या","72 तासांचा पर्याय"]
  };
  const languages=["en","hi","ur","mr"];
  const label=(index,lang)=>copy[lang]?.[index]||copy.en[index]||"";
  const sectorLabel=(id,lang)=>sectors[id]?.[languages.indexOf(lang)]||sectors[id]?.[0]||"";
  const dayKey=ms=>new Intl.DateTimeFormat("en-CA",{timeZone:"Asia/Kolkata",year:"numeric",month:"2-digit",day:"2-digit"}).format(new Date(ms));
  function published(a,now=Date.now()){
    if(!a||!["provided_in_feed","provided_by_publisher"].includes(a.publication_date_status)||typeof a.published_at!=="string"||!/(Z|[+-]\d\d:\d\d)$/.test(a.published_at))return null;
    const ms=Date.parse(a.published_at);
    return Number.isFinite(ms)&&ms<=now?ms:null;
  }
  function bucket(a,now=Date.now()){
    const p=published(a,now);if(p===null)return "undated";
    const hours=Math.max(0,now-p)/3600000;
    return hours<=24?"24h":hours<=72?"72h":hours<=168?"week":"archive";
  }
  function sorted(items,now=Date.now()){
    return items.slice().sort((a,b)=>(published(b,now)??-Infinity)-(published(a,now)??-Infinity)||String(a.id).localeCompare(String(b.id)));
  }
  function matches(a,range,geo,now=Date.now()){
    if(geo&&a.geography!==geo)return false;
    const p=published(a,now),b=bucket(a,now);
    if(range==="today")return p!==null&&dayKey(p)===dayKey(now);
    if(range==="yesterday")return p!==null&&dayKey(p)===dayKey(now-86400000);
    if(range==="24h")return b==="24h";
    if(range==="72h")return ["24h","72h"].includes(b);
    if(range==="week")return ["24h","72h","week"].includes(b);
    if(range==="archive")return b==="archive";
    return b!=="undated";
  }
  function front(items,now=Date.now()){
    const ordered=sorted(items,now),recent=ordered.filter(a=>bucket(a,now)==="24h");
    return recent.length?recent:ordered.filter(a=>bucket(a,now)==="72h");
  }
  function relative(a,lang,now=Date.now()){
    const p=published(a,now);if(p===null)return "";
    if(dayKey(p)===dayKey(now))return label(4,lang);
    if(dayKey(p)===dayKey(now-86400000))return label(5,lang);
    const days=Math.max(1,Math.floor((now-p)/86400000));
    return new Intl.RelativeTimeFormat(lang,{numeric:"auto"}).format(-days,"day");
  }
  return {sectors,label,sectorLabel,published,bucket,sorted,matches,front,relative,dayKey};
});
