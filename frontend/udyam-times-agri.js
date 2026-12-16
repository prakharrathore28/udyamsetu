/* Same-origin snapshots only. No external requests or HTML insertion. */
(function(root,factory){
  const api=factory();
  if(typeof module==="object"&&module.exports)module.exports=api;
  else root.UdyamTimesAgri=api;
})(typeof globalThis!=="undefined"?globalThis:this,function(){
  "use strict";
  const keys=["variety","sort","newest","commodityAZ","priceLow","priceHigh","districtAZ","forecast","location","current","next","temperature","humidity","wind","rain","precip","min","max","at","updated","stale","unavailable","model","historical","cooperative","period","milk","unknown","advisory","fisheries","source","license","clear","cloud","fog","drizzle","rainy","snow","storm","unknownWeather","observed","search","notice"];
  const copy={
    en:["Variety","Sort by","Newest observation","Commodity A–Z","Lowest modal price","Highest modal price","District A–Z","Weather forecast","Forecast location","Current model conditions","Seven-day forecast","Temperature","Humidity","Wind","Rain probability","Precipitation","Min","Max","Forecast time","Last fetched","Stale snapshot","Unavailable","Model forecast from Open-Meteo. IMD warnings and agricultural advisories are separate.","Historical procurement average","Cooperative","Reporting period","Milk type / fat / SNF","Not specified","Livestock advisories","Fisheries information","Source","License","Clear","Cloudy","Fog","Drizzle","Rain","Snow","Thunderstorm","Unknown conditions","Observed prices","Search","Official information; confirm current conditions locally."],
    hi:["किस्म","क्रम","नवीनतम अवलोकन","फसल अ–ज्ञ","सबसे कम मॉडल भाव","सबसे अधिक मॉडल भाव","जिला अ–ज्ञ","मौसम पूर्वानुमान","पूर्वानुमान स्थान","वर्तमान मॉडल स्थितियाँ","सात दिन का पूर्वानुमान","तापमान","नमी","हवा","बारिश की संभावना","वर्षण","न्यूनतम","अधिकतम","पूर्वानुमान समय","अंतिम प्राप्ति","पुराना स्नैपशॉट","अनुपलब्ध","Open-Meteo का मॉडल पूर्वानुमान। IMD चेतावनियाँ और कृषि सलाह अलग हैं।","ऐतिहासिक खरीद औसत","सहकारी संस्था","रिपोर्ट अवधि","दूध प्रकार / वसा / SNF","निर्दिष्ट नहीं","पशुधन सलाह","मत्स्य जानकारी","स्रोत","लाइसेंस","साफ","बादल","कोहरा","बूँदाबाँदी","बारिश","बर्फ","आंधी","अज्ञात स्थिति","देखे गए भाव","खोज","आधिकारिक जानकारी; वर्तमान स्थानीय शर्तें जाँचें।"],
    ur:["قسم","ترتیب","تازہ مشاہدہ","فصل الف–ی","کم ترین موڈل قیمت","زیادہ ترین موڈل قیمت","ضلع الف–ی","موسم کی پیش گوئی","پیش گوئی کا مقام","موجودہ ماڈل حالات","سات دن کی پیش گوئی","درجہ حرارت","نمی","ہوا","بارش کا امکان","بارش کی مقدار","کم از کم","زیادہ سے زیادہ","پیش گوئی کا وقت","آخری وصولی","پرانا اسنیپ شاٹ","دستیاب نہیں","Open-Meteo کی ماڈل پیش گوئی۔ IMD کی تنبیہات اور زرعی مشورے الگ ہیں۔","تاریخی خرید اوسط","کوآپریٹو","رپورٹ کی مدت","دودھ کی قسم / چکنائی / SNF","درج نہیں","مویشیوں کے مشورے","ماہی گیری کی معلومات","ماخذ","لائسنس","صاف","ابر آلود","دھند","ہلکی بوندا باندی","بارش","برف","گرج چمک","نامعلوم حالات","مشاہدہ شدہ قیمتیں","تلاش","سرکاری معلومات؛ موجودہ مقامی شرائط کی تصدیق کریں۔"],
    mr:["वाण","क्रम","नवीनतम निरीक्षण","पीक अ–ज्ञ","किमान मोडल भाव","कमाल मोडल भाव","जिल्हा अ–ज्ञ","हवामान अंदाज","अंदाजाचे ठिकाण","सध्याची मॉडेल स्थिती","सात दिवसांचा अंदाज","तापमान","आर्द्रता","वारा","पावसाची शक्यता","पर्जन्य","किमान","कमाल","अंदाजाची वेळ","शेवटची प्राप्ती","जुना स्नॅपशॉट","अनुपलब्ध","Open-Meteo चा मॉडेल अंदाज. IMD इशारे व कृषी सल्ले स्वतंत्र आहेत.","ऐतिहासिक खरेदी सरासरी","सहकारी संस्था","अहवाल कालावधी","दुधाचा प्रकार / फॅट / SNF","नमूद नाही","पशुधन सल्ले","मत्स्य माहिती","स्रोत","परवाना","निरभ्र","ढगाळ","धुके","रिमझिम","पाऊस","बर्फ","वादळ","अज्ञात स्थिती","निरीक्षित भाव","शोध","अधिकृत माहिती, सध्याच्या स्थानिक अटी तपासा."]
  };
  const extra={
    en:{previous:"Previous",nextPage:"Next",rows:"Rows",retrySnapshot:"Reload snapshot"},
    hi:{previous:"पिछला",nextPage:"अगला",rows:"पंक्तियाँ",retrySnapshot:"स्नैपशॉट फिर लोड करें"},
    ur:{previous:"پچھلا",nextPage:"اگلا",rows:"قطاریں",retrySnapshot:"اسنیپ شاٹ دوبارہ لوڈ کریں"},
    mr:{previous:"मागील",nextPage:"पुढील",rows:"ओळी",retrySnapshot:"स्नॅपशॉट पुन्हा लोड करा"}
  };
  const dairyPortalNote={
    en:"Sanchi publishes a purchase-rate table. Its page shows a last-updated date of 24 August 2023. Effective dates and reuse permission are unconfirmed; check the official page before relying on a rate.",
    hi:"सांची खरीद दर तालिका प्रकाशित करता है। पृष्ठ पर अंतिम अपडेट 24 अगस्त 2023 है। प्रभावी तिथियाँ और पुनः उपयोग की अनुमति अपुष्ट हैं। दर के लिए आधिकारिक पृष्ठ जाँचें।",
    ur:"سانچی خریداری کی شرحوں کی جدول شائع کرتا ہے۔ صفحے کی آخری تازہ کاری 24 اگست 2023 ہے۔ مؤثر تاریخیں اور دوبارہ استعمال کی اجازت غیر مصدقہ ہیں۔ سرکاری صفحہ دیکھیں۔",
    mr:"सांची खरेदी दरांचे तक्ते प्रकाशित करते. पृष्ठाचे शेवटचे अद्यतन २४ ऑगस्ट २०२३ आहे. लागू तारखा व पुनर्वापराची परवानगी अपुष्ट आहे. अधिकृत पृष्ठ तपासा."
  };
  function label(key,lang){return (key==="dairyPortalNote"?dairyPortalNote[lang]:null)||extra[lang]?.[key]||(copy[lang]||copy.en)[keys.indexOf(key)]||"";}
  // Display aliases preserve the original source values and observation keys.
  const names={
    "Paddy (Common)":["धान (सामान्य)","دھان (عام)","भात (सामान्य)"],
    "Paddy (Grade A)":["धान (ग्रेड ए)","دھان (گریڈ اے)","भात (श्रेणी ए)"],
    "Jowar (Hybrid)":["ज्वार (संकर)","جوار (ہائبرڈ)","ज्वारी (संकरित)"],
    "Jowar (Maldandi)":["ज्वार (मालदांडी)","جوار (مالڈانڈی)","ज्वारी (मालदांडी)"],
    "Bajra":["बाजरा","باجرا","बाजरी"],"Ragi":["रागी","راگی","नाचणी"],
    "Tur / Arhar":["तूर / अरहर","تور / ارہر","तूर / अरहर"],
    "Moong":["मूंग","مونگ","मूग"],"Urad":["उड़द","اڑد","उडीद"],
    "Groundnut":["मूंगफली","مونگ پھلی","भुईमूग"],
    "Sunflower Seed":["सूरजमुखी बीज","سورج مکھی کے بیج","सूर्यफूल बियाणे"],
    "Soybean (Yellow)":["सोयाबीन (पीला)","سویا بین (پیلا)","सोयाबीन (पिवळे)"],
    "Sesamum":["तिल","تل","तीळ"],"Nigerseed":["रामतिल","رام تل","कारळे"],
    "Cotton (Medium Staple)":["कपास (मध्यम रेशा)","کپاس (درمیانہ ریشہ)","कापूस (मध्यम धागा)"],
    "Cotton (Long Staple)":["कपास (लंबा रेशा)","کپاس (لمبا ریشہ)","कापूस (लांब धागा)"],
    "Barley":["जौ","جو","जव"],"Gram":["चना","چنا","हरभरा"],
    "Lentil (Masur)":["मसूर","مسور","मसूर"],
    "Rapeseed & Mustard":["तोरिया और सरसों","ریپ سیڈ اور سرسوں","रेपसीड व मोहरी"],
    "Safflower":["कुसुम","کسُم","करडई"],
    "Kharif":["खरीफ","خریف","खरीप"],"Rabi":["रबी","ربیع","रब्बी"],

    "Madhya Pradesh":["मध्य प्रदेश","مدھیہ پردیش","मध्य प्रदेश"],
    "India":["भारत","بھارت","भारत"],
    "Indore":["इंदौर","اندور","इंदूर"],"Ujjain":["उज्जैन","اجین","उज्जैन"],
    "Dewas":["देवास","دیواس","देवास"],"Dhar":["धार","دھار","धार"],
    "Sehore":["सीहोर","سیہور","सीहोर"],"Bhopal":["भोपाल","بھوپال","भोपाळ"],
    "Wheat":["गेहूँ","گندم","गहू"],"Soyabean":["सोयाबीन","سویا بین","सोयाबीन"],
    "Mustard":["सरसों","سرسوں","मोहरी"],"Maize":["मक्का","مکئی","मका"],
    "Bengal Gram(Gram)(Whole)":["साबुत चना","ثابت چنا","अख्खा हरभरा"],
    "Onion":["प्याज","پیاز","कांदा"],"Potato":["आलू","آلو","बटाटा"],
    "Cotton":["कपास","کپاس","कापूस"],"INR/quintal":["₹/क्विंटल","₹/کوئنٹل","₹/क्विंटल"]
  };
  function displayName(value,lang){
    if(typeof value!=="string")return value;
    const i=["hi","ur","mr"].indexOf(lang);
    if(i<0)return value;
    const key=Object.keys(names).find(k=>value.toLocaleLowerCase()===k.toLocaleLowerCase()||
      value.toLocaleLowerCase().startsWith(k.toLocaleLowerCase()+"("));
    return key?names[key][i]+value.slice(key.length):value;
  }
  function matchesName(value,query){
    const q=String(query||"").trim().toLocaleLowerCase();
    return !q||["en","hi","ur","mr"].some(l=>String(displayName(value,l)||"").toLocaleLowerCase().includes(q));
  }
  function icon(code){
    if(code===0)return ["☀","clear"];
    if([1,2,3].includes(code))return ["☁","cloud"];
    if([45,48].includes(code))return ["≋","fog"];
    if([51,53,55,56,57].includes(code))return ["☂","drizzle"];
    if([61,63,65,66,67,80,81,82].includes(code))return ["☔","rainy"];
    if([71,73,75,77,85,86].includes(code))return ["❄","snow"];
    if([95,96,99].includes(code))return ["⛈","storm"];
    return ["?","unknownWeather"];
  }
  function stale(value,now=Date.now(),hours=6){const t=Date.parse(value);return !Number.isFinite(t)||t>now||now-t>hours*3600000;}
  function safeUrl(value){
    try{const u=new URL(value);return u.protocol==="https:"&&!u.username&&!u.password&&!u.port&&
      ["www.sanchidairy.com","open-meteo.com","creativecommons.org","beta.nddb.coop","www.nddb.coop","www.pib.gov.in","pib.gov.in","cmhelpline.mp.gov.in","nfdp.dof.gov.in","www.data.gov.in","data.gov.in","creativecommons.org"].includes(u.hostname)?u.href:"";}
    catch(_){return "";}
  }
  function render(data,lang,format){
    const box=document.getElementById("ut-agri-desk");if(!box)return;
    const t=k=>label(k,lang), el=(tag,cls="",v="")=>{const n=document.createElement(tag);n.className=cls;if(v!==""&&v!=null)n.textContent=String(v);return n;};
    const translationNote={hi:"सार का अनुवाद। मूल स्रोत देखें।",ur:"خلاصے کا ترجمہ۔ اصل ماخذ دیکھیں۔",mr:"सारांशाचे भाषांतर. मूळ स्रोत पाहा."};
    const link=(name,url)=>{const href=safeUrl(url);if(!href)return el("span","",t("unavailable"));
      const a=el("a","ut-agri-link",name);a.href=href;a.target="_blank";a.rel="noopener noreferrer";return a;};
    const card=title=>{const c=el("article","ut-agri-card");c.append(el("h3","",title));return c;};
    const previous=document.getElementById("ut-weather-location")?.value;
    box.replaceChildren();
    const weather=card(t("forecast")),records=Array.isArray(data?.weather?.records)?data.weather.records:[];
    if(!records.length){
      weather.append(el("p","",t("unavailable")));
      const retry=el("button","ut-agri-button",t("retrySnapshot"));retry.type="button";
      retry.addEventListener("click",()=>window.udyamTimes?.retry());weather.append(retry);
    }
    else{
      const select=el("select","ut-agri-select");select.id="ut-weather-location";select.setAttribute("aria-label",t("location"));
      records.forEach(r=>{const o=el("option","",displayName(r.location,lang)+" · "+displayName(r.state,lang));o.value=r.location;select.append(o);});
      if(records.some(r=>r.location===previous))select.value=previous;
      const labelNode=el("label","ut-agri-label",t("location"));labelNode.append(select);weather.append(labelNode);
      const body=el("div","ut-weather-body");weather.append(body);
      const draw=()=>{
        const r=records.find(x=>x.location===select.value);if(!r)return;
        body.replaceChildren(el("p","ut-agri-muted",displayName(r.location,lang)+" · "+r.latitude+", "+r.longitude+" · "+r.timezone));
        if(stale(r.fetched_at))body.append(el("p","ut-agri-stale",t("stale")));
        const [symbol,condition]=icon(r.current?.weather_code);
        body.append(el("h4","",t("current")+" · "+symbol+" "+t(condition)),
          el("p","",t("temperature")+": "+r.current.temperature_2m+" °C · "+t("humidity")+": "+r.current.relative_humidity_2m+"% · "+t("wind")+": "+r.current.wind_speed_10m+" km/h"),
          el("p","ut-agri-muted",t("at")+": "+r.current.time+" · "+t("updated")+": "+format(r.fetched_at)),
          el("h4","",t("next")));
        const grid=el("div","ut-forecast-grid");
        (r.days||[]).forEach(d=>{const [s,c]=icon(d.weather_code),day=el("div","ut-forecast-day");
          day.append(el("strong","",d.time+" · "+s+" "+t(c)),
            el("p","",t("min")+" "+d.temperature_2m_min+"° / "+t("max")+" "+d.temperature_2m_max+"°C"),
            el("p","",t("rain")+": "+(d.precipitation_probability_max??"—")+"%"),
            el("p","",t("precip")+": "+d.precipitation_sum+" mm"),
            el("p","",t("wind")+": "+d.wind_speed_10m_max+" km/h"));grid.append(day);});
        body.append(grid);
      };
      select.addEventListener("change",draw);draw();
    }
    weather.append(el("p","ut-agri-muted",t("model")),link("Open-Meteo", "https://open-meteo.com/en/docs"),
      link("CC BY 4.0","https://creativecommons.org/licenses/by/4.0/"));
    box.append(weather);
    const dairy=card(t("historical"));
    (data?.dairy_livestock?.records||[]).forEach(r=>{
      dairy.append(el("h4","",r.cooperative+" · "+r.geography),el("p","ut-agri-price", "₹"+r.price+" / kg"),
        el("p","",t("period")+": "+r.reporting_period),el("p","",t("milk")+": "+t("unknown")),link(t("source")+" · NDDB",r.source_url));
    });
    dairy.append(el("p","ut-agri-muted",t("dairyPortalNote")),
      link("Sanchi · "+t("source"),"https://www.sanchidairy.com/milk_purchase_rate.aspx"));
    box.append(dairy);
    for(const [name,rows] of [["advisory",data?.dairy_livestock?.advisories],["fisheries",data?.fisheries?.records]]){
      const c=card(t(name));
      (rows||[]).forEach(r=>{const i=["en","hi","ur","mr"].indexOf(lang),j=i<0?0:i, item=el("section","ut-advisory");
        item.append(el("h4","",r.titles[j]||r.titles[0]),el("p","",r.summaries[j]||r.summaries[0]),
          el("p","ut-agri-muted",displayName(r.scope,lang)+" · "+(r.date||t("unknown"))+" · "+r.source),link(t("source"),r.url));c.append(item);});
      if(translationNote[lang])c.append(el("p","ut-agri-muted",translationNote[lang]));
      c.append(el("p","ut-agri-muted",t("notice")));box.append(c);
    }
  }
  return {label,icon,stale,safeUrl,displayName,matchesName,render};
});
