/* Twice-daily edition schedule in India Standard Time (no daylight saving). */
(function(root,factory){const api=factory();if(typeof module==="object"&&module.exports)module.exports=api;else root.UdyamTimesEditions=api;})(typeof globalThis!=="undefined"?globalThis:this,function(){
 "use strict";
 const offset=330*60000,day=86400000;
 const labels={
 en:["Morning Edition","Evening Edition","Next scheduled edition","Time remaining","Update delayed","Edition archive","Scheduled editions","IST","Edition candidate"],
 hi:["सुबह का संस्करण","शाम का संस्करण","अगला निर्धारित संस्करण","शेष समय","अपडेट में देरी","संस्करण अभिलेख","निर्धारित संस्करण","IST","संस्करण उम्मीदवार"],
 ur:["صبح کا ایڈیشن","شام کا ایڈیشن","اگلا طے شدہ ایڈیشن","باقی وقت","تازہ کاری میں تاخیر","ایڈیشن محفوظات","طے شدہ ایڈیشن","IST","ایڈیشن امیدوار"],
 mr:["सकाळची आवृत्ती","संध्याकाळची आवृत्ती","पुढील नियोजित आवृत्ती","उर्वरित वेळ","अद्यतनास विलंब","आवृत्ती संग्रह","नियोजित आवृत्त्या","IST","आवृत्ती उमेदवार"]
 };
 function next(now=Date.now()){
  const localDay=Math.floor((now+offset)/day)*day;
  const morning=localDay+7*3600000-offset,evening=localDay+19*3600000-offset;
  return now<morning?{at:morning,kind:"morning"}:now<evening?{at:evening,kind:"evening"}:{at:morning+day,kind:"morning"};
 }
 function remaining(at,now=Date.now()){
  const s=Math.max(0,Math.ceil((at-now)/1000));
  return [Math.floor(s/3600),Math.floor(s/60)%60,s%60].map(x=>String(x).padStart(2,"0")).join(":");
 }
 function label(i,lang){return (labels[lang]||labels.en)[i]||"";}
 function delayed(last,now=Date.now()){
  if(!last)return true;
  const t=Date.parse(last);if(!Number.isFinite(t)||t>now)return true;
  const localDay=Math.floor((now+offset)/day)*day;
  let prev=localDay+19*3600000-offset;
  if(now<prev)prev=localDay+7*3600000-offset;
  if(now<prev)prev=localDay-day+19*3600000-offset;
  return now>prev+30*60000&&t<prev;
 }
 return {next,remaining,label,delayed};
});
