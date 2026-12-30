// node shoot.js jobs.json : [{html, png|pdf, w, h, scale, mm:[w,h]}]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');(async()=>{
const jobs=JSON.parse(fs.readFileSync(process.argv[2])),b=await chromium.launch();let i=0;
const run=async()=>{while(i<jobs.length){const j=jobs[i++],p=await b.newPage({viewport:{width:j.w,height:j.h},deviceScaleFactor:j.scale||1});
await p.goto('file://'+j.html);await p.evaluate(()=>document.fonts.ready);
if(j.png){fs.mkdirSync(path.dirname(j.png),{recursive:true});await p.screenshot({path:j.png,omitBackground:true,clip:{x:0,y:0,width:j.w,height:j.h}})}
if(j.pdf){fs.mkdirSync(path.dirname(j.pdf),{recursive:true});await p.pdf({path:j.pdf,width:j.mm[0]+'mm',height:j.mm[1]+'mm',printBackground:true,scale:j.mm[0]/25.4*96/j.w*(j.pages?1:1.003),pageRanges:j.pages||'1'})}
await p.close()}};await Promise.all([run(),run(),run(),run()]);await b.close()})()
