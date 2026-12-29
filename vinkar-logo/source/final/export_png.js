// node export_png.js ../../final : every SVG in the folder -> its png subfolder, 2x, transparent where the SVG is
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');(async()=>{
const dir=path.resolve(process.argv[2]),b=await chromium.launch(),files=fs.readdirSync(dir).filter(f=>f.endsWith('.svg'));
await Promise.all(files.map(async f=>{const s=fs.readFileSync(path.join(dir,f),'utf8'),m=s.match(/width="(\d+)" height="(\d+)"/),w=+m[1],h=+m[2];
const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:2});await p.setContent(`<body style="margin:0;background:none"><style>svg{display:block}</style>${s}</body>`);
await p.screenshot({path:path.join(dir,'png',f.replace('.svg','.png')),omitBackground:true});await p.close()}));await b.close()})()
