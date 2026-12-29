const NV='#0f1b2d',LM='#d4f24a',RD='#ff5a4a',cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),eo=x=>1-Math.pow(1-cl(x),3),eur=p=>'€'+p.toFixed(2);
const g=document.getElementById('c').getContext('2d'),K=D.rackets,I=K.map((k,i)=>{const m=new Image;m.src=`k${i}.png`;return m});
const fs=(w,s)=>{g.font=`${w} ${s}px S`;g.letterSpacing=(-s*.035)+'px'},rr=(x,y,w,h,r)=>{g.beginPath();g.roundRect(x,y,w,h,r)};
const fit=(w,s,t,max)=>{fs(w,s);while(g.measureText(t).width>max&&s>15)fs(w,--s);return s};
const line=(a,w,col)=>{g.strokeStyle=col;g.lineWidth=w;g.lineCap='round';g.beginPath();g.moveTo(a[0],a[1]);g.lineTo(a[2],a[3]);g.stroke()};
function pill(t,x,y,s,bg,fg){fs(800,s);const w=g.measureText(t).width+s*1.1,h=s*1.75;g.fillStyle=bg;rr(x-w/2,y,w,h,s*.5);g.fill();g.fillStyle=fg;g.textAlign='left';g.fillText(t,x-w/2+s*.55,y+s*1.23)}
function racket(i,x,y,a,H,al=1,sx=1){const k=I[i],s=H/k.height;g.save();g.globalAlpha*=al;g.translate(x,y);g.rotate(a);g.scale(sx,1);g.shadowColor='rgba(8,14,40,.4)';g.shadowBlur=H*.06;g.shadowOffsetY=H*.035;g.drawImage(k,-k.width*s/2,-H*.5,k.width*s,H);g.restore()}
function logo(){g.save();fs(800,44);const a=g.measureText('padel').width,b=g.measureText('coupon').width;g.fillStyle=NV;rr(60,196,a+b+52,76,20);g.fill();g.textAlign='left';g.fillStyle='#fff';g.fillText('padel',86,248);g.fillStyle=LM;g.fillText('coupon',86+a,248);
 // loja sempre visível, do primeiro ao último segundo
 const x=60+a+b+52+18,w=1020-x;g.fillStyle='#fff';rr(x,196,w,76,20);g.fill();g.fillStyle=NV;const t='10% off at PadelPROShop';fit(800,40,t,w-44);g.textAlign='center';g.fillText(t,x+w/2,247);g.restore()}
// caixa do código: diz sempre em que loja funciona
function codebox(k,y){const H=270;g.fillStyle=NV;rr(60,y,960,H,44);g.fill();g.fillStyle='#fff';rr(60,y,960,84,[44,44,0,0]);g.fill();g.strokeStyle=NV;g.lineWidth=6;rr(63,y+3,954,H-6,42);g.stroke();
 g.fillStyle=NV;g.textAlign='center';fs(800,46);g.fillText('Only at PadelPROShop',540,y+59);
 g.textAlign='left';g.fillStyle='#c9d3e2';fs(600,36);g.fillText('Exclusive code',108,y+138);g.fillStyle=LM;fs(800,88);g.fillText('PADEL10',104,y+228);g.textAlign='right';
 if(k){g.fillStyle='#c9d3e2';fs(600,42);const p=eur(k.price);g.fillText(p,972,y+138);const w=g.measureText(p).width;line([972-w,y+124,972,y+124],4,'#c9d3e2');g.fillStyle='#fff';fs(800,84);g.fillText(eur(k.code),972,y+228)}
 else{g.fillStyle='#fff';fs(800,84);g.fillText('10% off',972,y+228)}g.textAlign='left'}
function winner(W,u){const k=K[W],e=eo(u/.45);g.save();g.translate(0,1920*(1-e));g.fillStyle=LM;g.fillRect(0,0,1080,1920);logo();g.fillStyle=NV;g.textAlign='left';fs(800,150);g.fillText('Winner!',60,430);
 fit(800,54,k.title,960);g.fillText(k.title,62,510);if(k.by){fs(600,44);g.fillText('by '+k.by,62,574)}
 racket(W,540,892,.12*Math.sin(u*1.6)-.05,570);g.globalAlpha=cl((u-.9)/.3);codebox(k,1205);g.globalAlpha=cl((u-1.7)/.3);g.fillStyle=NV;fs(800,50);g.fillText('Did you pick number '+(W+1)+'?',62,1540);fs(600,30);g.fillText('Price at PadelPROShop, '+D.date+'   padelcoupon.com',62,1594);g.restore()}
window.ready=()=>Promise.all([...[600,800].map(w=>document.fonts.load(w+' 40px S')),...I.map(i=>i.decode())]);
