/* Read-only, same-origin localization cache. No translation API or credentials. */
(function(root,factory){
  const api=factory(root);
  if(typeof module==="object"&&module.exports)module.exports=api;
  else root.UdyamTimesLocalization=api;
})(typeof globalThis!=="undefined"?globalThis:this,function(root){
  "use strict";
  const languages=["en","hi","ur","mr"];
  const labels={
    en:["Translation unavailable","Machine translation · unreviewed","View original","Show selected language","Original source text"],
    hi:["अनुवाद उपलब्ध नहीं","मशीन अनुवाद · समीक्षा नहीं हुई","मूल देखें","चुनी हुई भाषा दिखाएं","मूल स्रोत का पाठ"],
    ur:["ترجمہ دستیاب نہیں","مشینی ترجمہ · غیر جائزہ شدہ","اصل دیکھیں","منتخب زبان دکھائیں","اصل ماخذ کا متن"],
    mr:["अनुवाद उपलब्ध नाही","यंत्रानुवाद · पुनरावलोकन बाकी","मूळ पाहा","निवडलेली भाषा दाखवा","मूळ स्रोत मजकूर"]
  };
  let cache={articles:{},editorial:{}},pending=null;
  const label=(key,lang)=>labels[lang]?.[["unavailable","machine","original","selected","originalText"].indexOf(key)]||labels.en[["unavailable","machine","original","selected","originalText"].indexOf(key)]||"";
  function officialUrl(value){
    try{const u=new URL(value);return u.protocol==="https:"&&["pib.gov.in","www.pib.gov.in"].includes(u.hostname)&&!u.username&&!u.password&&!u.port&&
      ["/pressreleasepage.aspx","/pressreleaseiframepage.aspx"].includes(u.pathname.toLowerCase())&&
      [...u.searchParams.keys()].filter(k=>k.toLowerCase()==="prid").length===1&&
      [...u.searchParams.entries()].some(([k,v])=>k.toLowerCase()==="prid"&&/^\d{1,12}$/.test(v))?u.href:"";}
    catch(_){return "";}
  }
  function plain(s){return typeof s==="string"&&s.length>0&&s.length<=4000&&!/[<>\u0000-\u0008\u000B\u000C\u000E-\u001F]/.test(s);}
  function setCache(data){
    cache=data&&data.schema_version===1&&data.articles&&data.editorial?data:{articles:{},editorial:{}};
  }
  function articleEntry(article){
    const e=cache.articles?.[article?.id];
    return e&&e.original_url===article.source_url&&e.original_title===article.title&&languages.includes(e.original_language)?e:null;
  }
  function text(value,sourceLanguage,language){
    if(!plain(value)||!languages.includes(language))return null;
    if(sourceLanguage===language)return {text:value,kind:"original",language};
    const item=cache.editorial?.[value],v=item?.translations?.[language];
    if(item?.source_language!==sourceLanguage||!plain(v?.text)||v.kind!=="machine_translation")return null;
    return {text:v.text,kind:"machine_translation",language};
  }
  function title(article,language,original=false){
    const e=articleEntry(article);
    if(original)return plain(article?.title)?{text:article.title,kind:"original",language:e?.original_language||article?.source_language||""}:null;
    if(!e&&cache.articles?.[article?.id])return null;
    if(!e)return text(article?.title,article?.source_language,language);
    if(e.original_language===language)return {text:article.title,kind:"original",language};
    const v=e.variants?.[language];
    if(v?.kind==="pib_official"&&plain(v.title)&&officialUrl(v.source_url)&&[...new URL(v.source_url).searchParams.entries()].some(([k,id])=>k.toLowerCase()==="prid"&&id===v.release_id))return {text:v.title,kind:"pib_official",language,sourceUrl:v.source_url};
    return text(article.title,e.original_language,language);
  }
  function summary(article,language,original=false){
    if(!plain(article?.summary))return null;
    const e=articleEntry(article);
    if(original)return {text:article.summary,kind:"original",language:e?.original_language||article?.source_language||""};
    if(!e)return text(article.summary,article?.source_language,language);
    const v=e.variants?.[language];
    if(e.original_summary===article.summary&&v?.kind==="pib_official"&&plain(v.summary)&&officialUrl(v.source_url)&&
       [...new URL(v.source_url).searchParams.entries()].some(([k,id])=>k.toLowerCase()==="prid"&&id===v.release_id))
      return {text:v.summary,kind:"pib_official",language,sourceUrl:v.source_url};
    return text(article.summary,e.original_language,language);
  }
  async function load(){
    if(pending)return pending;
    pending=(async()=>{
      try{
        const response=await root.fetch(new URL("./frontend/assets/udyam-times-localization.json",root.document.baseURI),{credentials:"same-origin",cache:"no-store"});
        if(!response.ok)throw Error();
        setCache(JSON.parse((await response.text()).replace(/^\uFEFF/,"")));
      }catch(_){/* Keep the last validated translations in memory. */}finally{root.document?.dispatchEvent(new Event("udyam-times-localization-ready"));}
    })().finally(()=>{pending=null;});
    return pending;
  }
  return {load,setCache,text,title,summary,label,officialUrl,languages};
});
