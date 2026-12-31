{
const $=id=>document.getElementById(id), fill=(id,list,f)=>{$(id).innerHTML=list.map(f).join('')};
const save=(path,label='Save',as='',line=0)=>`<button${line?' class="line"':''} data-save="files/${path}"${as?` data-as="${as}"`:''}>${label}</button>`;
/* a picture that opens large: small picture, the file itself, its name, name to save it under, ground behind it */
const pic=(small,file,name,as='',ground='',w=4,h=5)=>`<button class="pic" data-big="files/${file}" data-as="${as}" data-t="${name}" data-g="${ground}"${ground?` style="background:${ground}"`:''} aria-label="${name}, see it large"><img src="${small}" width="${w*100}" height="${h*100}" loading="lazy" alt=""></button>`;
const LILAC='#DCCBFF',VIOLET='#4F20BC',BUTTER='#FFD45C',PINK='#FF3385';

/* logos: one dot for every colour that can stand behind them. The picture shown is always the file that Save gives.
   file ending, name of the colour, background, letters, the version of the logo that has these letters but no background */
const GROUNDS=[['on-lilac','On lilac',LILAC,VIOLET,''],['on-violet','On violet',VIOLET,'#fff','-for-dark'],['on-pink','On pink',PINK,'#fff','-white'],['on-butter','On butter',BUTTER,VIOLET,''],['on-white','On white','#fff',VIOLET,''],['black-on-white','Black on white','#fff','#000','-black']];
const dress=(card,k)=>{
 const [ground,colour,,,clear]=GROUNDS[k],n=card.dataset.logo,f=`logos/viinkar-${n}-${ground}`,p=card.querySelector('.pic'),[own,svg,none]=card.querySelectorAll('[data-save]');
 p.firstChild.src=`t/${f}.webp`; p.dataset.big=own.dataset.save=`files/${f}.png`; p.setAttribute('aria-label',`${p.dataset.t}, ${colour.toLowerCase()}, see it large`);
 none.dataset.save=`files/logos/no-background/viinkar-${n}${clear}.png`; none.dataset.as=`viinkar-${n}${clear}-no-background.png`; svg.dataset.save=`files/logos/svg/viinkar-${n}${clear}.svg`;
 card.querySelectorAll('[data-dot]').forEach((d,i)=>d.setAttribute('aria-pressed',i===k));
};
const LOGOS=[
 ['logo',0,'Main logo','Use this one first: parcels, website, shop sign.',15,8],
 ['marathi',3,'Marathi logo','For Marathi posts and festivals.',15,8],
 ['vi',1,'Short logo','For profile pictures.',1,1],
 ['monogram',2,'Ring','For a stamp or a seal.',1,1],
 ['logo-no-tagline',3,'No tagline','For very small prints.',15,8],
 ['marathi-no-tagline',0,'Marathi, no tagline','For very small prints.',15,8],
];
fill('L',LOGOS,([n,,name,use,w,h],i)=>`<article class="${i<2?'l':'s'}" data-logo="${n}">${pic('',`logos/viinkar-${n}-on-lilac.png`,name,'','',w,h)}<div class="cap"><h3>${name}</h3><p>${use}</p><div class="dots" role="group" aria-label="Colour behind it">${GROUNDS.map(([,colour,bg,ink],k)=>`<button data-dot="${k}" style="--g:${bg};--i:${ink}" aria-label="${colour}" title="${colour}"></button>`).join('')}</div><div class="row">${save('')}${save('','SVG','',1)}${save('','No background','',1)}</div></div></article>`);
[...$('L').children].forEach((card,i)=>dress(card,LOGOS[i][1]));

const item=(path,name,as,w,h,own,more='')=>`<article>${pic(own?`files/${path}.png`:`t/${path}.webp`,`${path}.png`,name,as,'',w,h)}<p class="cap">${name}</p>${save(`${path}.png`,'Save',as)}${more}</article>`;
fill('O',[['profile-picture','Profile picture',1,1],['story','Story',9,16]],([n,name,w,h])=>item('instagram/'+n,name,`viinkar-${n}.png`,w,h));
/* texts.js: TEXTS and POSTS, each in Marathi (mr) and English (en). Marathi is shown first; the switch draws everything with words again.
   Every text that can be copied gets a number */
let lang='mr'; const SAY=[], copier=(text,label='Copy',line=0)=>`<button${line?' class="line"':''} data-copy="${SAY.push(text)-1}">${label}</button>`, words=t=>`<p lang="${lang}">${t[lang]}</p>`;
const where={'Instagram name':['Name'],'Instagram bio':['Bio'],'WhatsApp link':['Link','Tap Links, then Add external link.']};   // the field in Instagram, and how to get there
const field=t=>{const [title,how]=where[t.name]||[t.name]; return `<article class="it"><h4>${title}</h4>${how?`<span>${how}</span>`:''}${words(t)}${copier(t[lang])}</article>`};
const reel=POSTS.findIndex(p=>/mp4$/.test(p.file));
const paint=()=>{
 const en=lang==='en', tail=en?'-in-english':''; SAY.length=0;
 document.querySelectorAll('[data-lang]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.lang===lang));
 $('M').innerHTML=`<article class="face">${pic('t/instagram/profile-picture.webp','instagram/profile-picture.png','Profile picture','viinkar-profile-picture.png','',1,1)}${save('instagram/profile-picture.png','Save picture','viinkar-profile-picture.png')}</article>`+TEXTS.filter(t=>t.profile).map(field).join('');
 fill('E',TEXTS.filter(t=>t.contact),field);
 fill('F',POSTS,(t,i)=>{const {file,cover,name,when}=t,own=en&&t.en_file||file,film=i===reel,p=cover||own,as=`viinkar-${i+1}-${file.split('/').pop().replace(/^post-\d-/,'').replace(/(?=\.\w+$)/,own===file?'':tail)}`;
  return `<li class="it"><div class="shot${film?' tall':''}">${pic(`t/${p.replace('.png','.webp')}`,p,name,cover?`viinkar-${i+1}-reel-cover.png`:as,'',4,5)}</div><div><span class="when">${when}</span><h3>${i+1}. ${name}</h3>${words(t)}<div class="row">${save(own,film?'Save video':'Save picture',as)}${film?save(cover,'Save cover',`viinkar-${i+1}-reel-cover.png`,1):''}${copier(t[lang],'Copy caption',1)}</div></div></li>`});
 fill('S',TEXTS.filter(t=>!t.profile&&!t.contact),t=>`<article class="it"><h3>${t.name}</h3>${words(t)}${copier(t[lang])}</article>`);
 fill('I',[['post-1-logo','Hello'],['post-2-meaning','What it means'],['post-3-look-closer','Look closer'],['post-4-care','Care'],['announcements/new','New'],['announcements/coming-soon','Coming soon'],['announcements/coming-soon-dadar','Soon in Dadar'],['announcements/offer','Offer'],['announcements/thank-you','Thank you'],['announcements/happy-new-year','New Year'],['announcements/happy-diwali','Diwali'],['photo-frame','Photo frame']],
  ([n,name])=>{const post=/^post/.test(n),[,word]=n.split('announcements/'); return item(`instagram/${en&&post?'in-english/':''}${n}`,name,`viinkar-${n.replace('announcements/','post-')}${post?tail:''}.png`,4,5,0,
   word?save(word==='coming-soon-dadar'?'video/coming-soon-dadar-cover.png':`instagram/reel-size/${word}.png`,'Reel size',`viinkar-reel-size-${word}.png`,1):'')});
 fill('H',[['New','नवीन'],['Shop','दुकान'],['Orders','ऑर्डर'],['Love','प्रेम'],['Care','निगा'],['Making','विणकाम']],([n,mr])=>item('instagram/highlights/'+n.toLowerCase(),en?n:mr,`viinkar-cover-${n.toLowerCase()}.png`,1,1,1));
};
paint();

const film=(f,name,use)=>`<article><video src="files/video/${f}.mp4" poster="t/video/${f}.webp" controls playsinline preload="none" aria-label="${name}"></video><div class="cap"><h3>${name}</h3><p>${use}</p>${save(`video/${f}.mp4`,'Save video')}</div></article>`;
$('V').innerHTML=film('coming-soon-dadar-reel','Coming soon to Dadar','A reel of 11 seconds, with music and sounds.')+film('viinkar-outro','Outro','Put it at the end of every reel. It has sounds, but no music.')+`<article class="cover">${pic('t/video/coming-soon-dadar-cover.webp','video/coming-soon-dadar-cover.png','Cover of the Dadar reel','','',9,16)}<div class="cap"><h3>Cover of the reel</h3><p>For your profile grid.</p>${save('video/coming-soon-dadar-cover.png')}</div></article><article class="how"><h3>How to post the reel</h3><ol><li>Save the video and the cover on your phone.</li><li>In Instagram, tap + and Reel, and pick the video. The music is already in it.</li><li>Tap Edit cover and choose the cover picture.</li><li>Paste the caption.</li></ol><button data-copy="reel">Copy the caption</button></article>`;
/* one film at a time, because they have sound. Some phones refuse to play straight from the link: then the whole film is fetched first */
document.querySelectorAll('video').forEach((v,_,all)=>{
 v.addEventListener('play',()=>all.forEach(o=>o===v||o.pause()));
 v.addEventListener('error',async()=>{if(v.src.startsWith('blob:'))return;tell('One moment, the video is loading.');try{v.src=URL.createObjectURL(await load(v.src));await v.play().catch(()=>tell('The video is ready. Tap play once more.'))}catch{tell('The video did not load. Check your internet and try again.')}});
});

fill('A',[['1-big-package-sticker','One big sticker','Fills the whole A4 page.'],['2-package-sticker-with-address','With space for the address','Fills the whole A4 page.'],['3-round-stickers','12 round stickers','60 mm each, to cut out.'],['4-small-stickers','8 small stickers','92 × 64 mm each, to cut out.']],
 ([n,name,use])=>`<article>${pic(`files/print-at-home/pictures/${n}.png`,`print-at-home/pictures/${n}.png`,name,`viinkar-${n.slice(2)}.png`,'',2.1,2.97)}<div class="cap"><h3>${name}</h3><p>${use}</p></div>${save(`print-at-home/${n}.pdf`,'Save PDF',`viinkar-${n.slice(2)}.pdf`)}</article>`);

fill('P',[
 ['thank-you-card',148,105,'Thank-you card','148 × 105 mm (A6)',2],
 ['business-card',89,51,'Business card','89 × 51 mm, with your WhatsApp, Instagram and email',2],
 ['hang-tag',50,90,'Hang tag','50 × 90 mm, 5 mm hole',2,'calc(3.6*var(--mm))'],
 ['round-sticker',50,50,'Sticker','50 mm, round',1,'50%'],
 ['sew-on-label',60,25,'Sewn label','60 × 25 mm',1],
 ['folded-label',60,30,'Folded label','60 × 30 mm, folded in half',1],
],([n,w,h,name,size,sides,r=0])=>`<article><div class="row" style="--w:${w};--r:${r}">${(sides>1?['-front','-back']:['']).map(s=>pic(`t/print/pictures/${n}${s}.webp`,`print/pictures/${n}${s}.png`,name,`viinkar-${n}${s}.png`,'',w/10,h/10)).join('')}</div><div class="cap"><h3>${name}</h3><p>${size}</p>${save(`print/${n}.pdf`,'Save PDF',`viinkar-${n}.pdf`)}</div></article>`);

const N='#3A1490';
fill('C',[['Lilac',LILAC,'15 / 20 / 0 / 0',N],['Violet',VIOLET,'85 / 100 / 0 / 0','#fff'],['Hot pink','#FF3385','0 / 90 / 20 / 0','#fff'],['Butter',BUTTER,'0 / 15 / 75 / 0',N],['White','#FFFFFF','0 / 0 / 0 / 0',N],['Rose','#FF8FC1','0 / 55 / 0 / 0',N]],
 ([n,c,mix,ink])=>`<button data-code="${c}" style="background:${c};color:${ink};--c:${ink}"><b>${n}</b><span>${c}</span><span>${mix}</span></button>`);

fill('G',[['','On lilac'],['-violet','On violet'],['-pink','On pink']],([n,name],i)=>`<div style="background-image:url(files/pattern/granny-pattern${n}.svg)"><article><h3>${name}</h3><div class="row">${save(`pattern/granny-pattern${n}.png`,'Save',`viinkar-pattern${n}.png`)}${save(`pattern/granny-pattern${n}.svg`,'SVG',`viinkar-pattern${n}.svg`,1)}${i?'':save('print/wrapping-paper-a4.pdf','A4 PDF','viinkar-wrapping-paper-a4.pdf',1)}</div></article></div>`);

/* words and drawings: on a colour, exactly as they are shown, or without one to lay over a photo */
const LOOKS=[['On lilac','',LILAC],['On violet','violet/',VIOLET],['No background','no-background/',''],['No background, for dark photos','no-background/for-dark/','']];
const over=k=>{
 const [,dir,ground]=LOOKS[k],dark=k%2,end=dir&&'-'+dir.slice(0,-1).replace('/','-');
 const tile=(kind,w,h)=>([f,name])=>{const file=`${kind}s/${dir}${f}.png`,as=`viinkar-${kind}-${f}${end}.png`;return `<article>${pic(`files/${kind}s/no-background/${dark?'for-dark/':''}${f}.png`,file,name,as,ground||`var(--clear${dark?'-dark':''})`,w,h)}<p class="cap">${name}</p>${save(file,'Save',as)}</article>`};
 fill('W',[['new','New'],['coming-soon','Coming soon'],['offer','Offer'],['thank-you','Thank you'],['happy-new-year','New Year'],['happy-diwali','Diwali']],tile('word',3,2));
 fill('D',[['new','New'],['shop','Shop'],['orders','Orders'],['love','Love'],['gift','Gift'],['making','Making'],['hand-wash','Hand wash'],['dont-wring','Don’t wring'],['dry-flat','Dry flat'],['dont-hang','Don’t hang']],tile('icon',2,2));
 document.querySelectorAll('[data-look]').forEach((b,i)=>b.setAttribute('aria-pressed',i===k));
};
fill('K',LOOKS,([name],k)=>`<button data-look="${k}">${name}</button>`); over(0);

/* the yarn runs from every heading to the edge of the screen */
document.documentElement.classList.add('js');
const seen=new IntersectionObserver(l=>l.forEach(e=>e.isIntersecting&&e.target.classList.add('on')),{rootMargin:'0px 0px -8% 0px'});
document.querySelectorAll('h2').forEach(h=>{h.insertAdjacentHTML('beforeend','<svg viewBox="0 0 1700 60" preserveAspectRatio="xMinYMid slice" aria-hidden="true"><path pathLength="1" d="M4 40C34 46 72 50 94 38C116 25 112 6 95 7C76 8 78 38 108 43C158 51 230 35 330 36C640 40 980 30 1700 34"/></svg>');seen.observe(h)});

let timer; const tell=t=>{$('tell').textContent=t;clearTimeout(timer);timer=setTimeout(()=>$('tell').textContent='',6000)};
const flash=(b,t)=>{b.dataset.was??=b.textContent;b.textContent=t;setTimeout(()=>b.textContent=b.dataset.was,2200)};
const box=$('big'), show=(file,name,as,g,hint)=>{const i=box.querySelector('img');i.src=file;i.alt=name;i.style.setProperty('--g',g||'none');box.querySelector('h3').textContent=hint||name;$('bigsave').dataset.save=file;$('bigsave').dataset.as=as||'';$('bigsave').hidden=!!hint;if(!box.open)box.showModal()};
$('close').onclick=()=>box.close(); box.onclick=e=>{if(e.target===box)box.close()};

/* a file that does not load gets two more tries, so one weak moment in the network does not stop everything */
const load=async(file,tries=3)=>{for(;;)try{const r=await fetch(file);if(!r.ok)throw{code:'fetch'};return await r.blob()}catch(e){if(!--tries)throw e;await new Promise(r=>setTimeout(r,900))}};
let busy=false;
/* claude */
const LOST='Files can’t be saved in this view. Open the page in your browser, signed in to Claude.';
const ready=window.claude?.use?window.claude.use('downloads').catch(()=>null):Promise.resolve(null);
const cannot=(file,as)=>{/* no saving in this view: a picture can still be kept by pressing on it */
 if(/\.(png|svg)$/.test(file)) show(file,as,as,/no-background.*(for-dark|-white)/.test(file)?VIOLET:'','Press and hold the picture to save it.');
 else{if(box.open)box.close();tell('This file can’t be saved here. Open the page in your browser, signed in to Claude.')}
};
async function keep(b){
 if(busy) return; busy=true;
 const file=b.dataset.save, as=b.dataset.as||file.split('/').pop(), was=b.textContent; b.textContent='One moment…';
 try{
  const d=await Promise.race([ready,new Promise(r=>setTimeout(r,12000,null))]);
  if(!d){b.textContent=was;cannot(file,as);return}
  await d.save({filename:as,data:await load(file)}); b.textContent=was; flash(b,'Saved');
 }catch(e){
  b.textContent=was;
  if(e.code==='declined') return;
  if(e.code==='rate_limited') tell('Finish the save that is already open, then try again.');
  else if(e.code==='fetch'||e instanceof TypeError) tell('The file did not load. Check your internet and try again.');
  else cannot(file,as);
 }finally{busy=false}
}
/* website */
/* the browser saves the files itself. On an iPhone or iPad, pictures and films go through its own menu, so they can be kept in Photos */
const LOST='That did not work. Open the page in Chrome or Safari and try again.';
const APPLE=/iP(hone|ad|od)/.test(navigator.userAgent)||navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1;
const give=(href,as)=>{const a=document.createElement('a');a.href=href;a.download=as;document.body.append(a);a.click();a.remove();tell(APPLE?'You will find it in the Files app, in Downloads.':'You will find it in your Downloads.')};
const ready=Promise.resolve({save:async({filename,data})=>{const u=URL.createObjectURL(data);give(u,filename);setTimeout(()=>URL.revokeObjectURL(u),6e4)}});
const here=new Map;                                                             // files that are already on the phone
async function keep(b){
 if(busy) return;
 const file=b.dataset.save, as=b.dataset.as||file.split('/').pop(), was=b.dataset.was||b.textContent;
 if(!(APPLE&&navigator.canShare&&/\.(png|mp4)$/.test(as))){give(file,as);flash(b,'Saving…');return}
 busy=true;
 try{
  let f=here.get(file+as);
  if(!f){b.textContent='One moment…';const d=await load(file);f=new File([d],as,{type:d.type});here.set(file+as,f);b.textContent=was}
  if(navigator.canShare({files:[f]})) await navigator.share({files:[f]}); else give(file,as);
 }catch(e){
  b.textContent=was;
  if(e.name==='NotAllowedError') flash(b,'Tap once more');                       // the file took so long that the phone wants a new tap: now it is here
  else if(e.name!=='AbortError') tell('The file did not load. Check your internet and try again.');
 }finally{busy=false}
}
/* Chrome and Edge on a computer can put everything straight into a folder that the person picks: no zip, nothing to extract.
   Files of the same name are replaced by the new ones, everything else in the folder stays as it is */
$('into').hidden=!(window.showDirectoryPicker&&matchMedia('(hover:hover) and (pointer:fine)').matches);
async function intoFolder(b){
 if(busy) return; busy=true; const was=b.textContent;
 try{
  const picked=await showDirectoryPicker({id:'viinkar',mode:'readwrite',startIn:'desktop'}), top=await picked.getDirectoryHandle('viinkar-branding',{create:true}), dirs=new Map([['',top]]);
  b.textContent='One moment…'; const list=JSON.parse(await(await load('files.json')).text()); let next=0,done=0,stop;
  const dir=async p=>{if(!dirs.has(p)){const k=p.lastIndexOf('/');dirs.set(p,dir(p.slice(0,Math.max(k,0))).then(d=>d.getDirectoryHandle(p.slice(k+1),{create:true})))} return dirs.get(p)};
  await Promise.all(Array.from({length:6},async()=>{while(!stop&&next<list.length)try{
   const path=list[next++],k=path.lastIndexOf('/'),data=await load('files/'+path),to=await(await(await dir(path.slice(0,Math.max(k,0)))).getFileHandle(path.slice(k+1),{create:true})).createWritable();
   await to.write(data); await to.close(); b.textContent=`${++done} of ${list.length}`}catch(e){stop=1;throw e}}));
  tell(`Done. Everything is in ${picked.name}, in the folder viinkar-branding.`);
 }catch(e){
  if(e.name==='AbortError') return;
  tell(e.code==='fetch'||e instanceof TypeError?'The files did not load. Check your internet and try again.':e.name==='NotAllowedError'?'Your browser needs your OK for this folder. Press the button again and allow it.':'That folder did not work. Pick another one, or press Save everything.');
 }finally{busy=false;b.textContent=was}
}
/* both */
/* every file in one zip, made here in the page: the pictures and films are packed small already, so they only need to be put together */
const table=[...Array(256).keys()].map(n=>{for(let k=8;k--;)n=n&1?0xEDB88320^n>>>1:n>>>1;return n>>>0});
const crc=a=>{let c=-1;for(const x of a)c=c>>>8^table[(c^x)&255];return(c^-1)>>>0};
const head=(sig,list)=>{const b=new DataView(new ArrayBuffer(list.reduce((s,[n])=>s+n,4)));b.setUint32(0,sig,true);let p=4;for(const[n,v]of list){n===2?b.setUint16(p,v,true):b.setUint32(p,v,true);p+=n}return b.buffer};
function pack(files){/* [{name, data}] -> zip */
 const out=[],end=[]; let at=0,size=0; const d=new Date(),time=d.getHours()<<11|d.getMinutes()<<5|d.getSeconds()>>1,day=d.getFullYear()-1980<<9|d.getMonth()+1<<5|d.getDate();
 for(const{name,data}of files){const n=new TextEncoder().encode(name),same=[[2,20],[2,2048],[2,0],[2,time],[2,day],[4,crc(data)],[4,data.length],[4,data.length],[2,n.length],[2,0]];
  out.push(head(0x04034b50,same),n,data); end.push(head(0x02014b50,[[2,20],...same,[2,0],[2,0],[2,0],[4,0],[4,at]]),n); at+=30+n.length+data.length; size+=46+n.length}
 return new Blob([...out,...end,head(0x06054b50,[[2,0],[2,0],[2,files.length],[2,files.length],[4,size],[4,at],[2,0]])],{type:'application/zip'});
}
let zip;
async function everything(b){
 if(busy) return; busy=true; const was=b.textContent; b.textContent='One moment…';
 try{
  const d=await Promise.race([ready,new Promise(r=>setTimeout(r,12000,null))]);
  if(!d){tell(LOST);return}
  if(!zip){const list=JSON.parse(await(await load('files.json')).text()),all=[]; let next=0,done=0,stop;
   await Promise.all(Array.from({length:6},async()=>{while(!stop&&next<list.length){const i=next++,f=await load('files/'+list[i]).catch(e=>{stop=1;throw e}); all[i]={name:'viinkar-branding/'+list[i],data:new Uint8Array(await f.arrayBuffer())}; if(!stop) b.textContent=`${++done} of ${list.length}`}}));
   zip=pack(all)}
  b.textContent='Ready'; await d.save({filename:'viinkar-branding.zip',data:zip}); tell('Saved. On your computer: right-click viinkar-branding.zip, choose Extract All and pick your folder.');
 }catch(e){
  if(e.code==='declined') return;
  tell(e.code==='rate_limited'?'Finish the save that is already open, then try again.':e.code==='fetch'||e instanceof TypeError?'The files did not load. Check your internet and try again.':LOST);
 }finally{busy=false;b.textContent=was}
}
async function copy(b,text,el){
 try{await navigator.clipboard.writeText(text);flash(el||b,'Copied')}
 catch{const r=document.createRange(),p=el||(b.closest('.it')||b.closest('article'))?.querySelector('p')||document.querySelectorAll('#F p')[reel];r.selectNodeContents(p);getSelection().removeAllRanges();getSelection().addRange(r);tell('Marked for you: now press copy.')}
}
document.addEventListener('click',e=>{
 const b=e.target.closest('button'); if(!b) return; const s=b.dataset;
 if(b.id==='all') everything(b);
/* website */
 else if(b.id==='into') intoFolder(b);
/* both */
 else if(s.dot) dress(b.closest('article'),+s.dot);
 else if(s.look) over(+s.look);
 else if(s.save) keep(b);
 else if(s.big) show(s.big,s.t,s.as,s.g);
 else if(s.copy) copy(b,s.copy==='reel'?POSTS[reel][lang]:SAY[s.copy]);
 else if(s.lang){const y=b.getBoundingClientRect().top; lang=s.lang; paint(); scrollBy({top:b.getBoundingClientRect().top-y,behavior:'instant'})}   // what stands above gets longer or shorter: the switch stays under the finger
 else if(s.code) copy(b,s.code,b.querySelector('span'));
});
}
