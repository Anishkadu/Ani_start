// node shoot_film.js shots.json : {html, film, times:[seconds], folder, scale} -> folder/00000.png ... ; four windows share the work
const {chromium}=require('playwright'),fs=require('fs');(async()=>{
const j=JSON.parse(fs.readFileSync(process.argv[2])),b=await chromium.launch();let i=0;
const run=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:j.scale||1});p.on('pageerror',e=>{console.error(String(e));process.exit(1)});await p.goto('file://'+j.html);
while(i<j.times.length){const n=i++;await p.evaluate(([f,t])=>render(f,t),[j.film,j.times[n]]);await p.screenshot({path:`${j.folder}/${String(n).padStart(5,'0')}.png`})}};
await Promise.all([run(),run(),run(),run()]);await b.close()})()
