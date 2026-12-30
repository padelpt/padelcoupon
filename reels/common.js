const NV='#0f1b2d',LM='#d4f24a',RD='#ff5a4a',cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),eo=x=>1-Math.pow(1-cl(x),3),eur=p=>'€'+p.toFixed(2);
const g=document.getElementById('c').getContext('2d'),K=D.rackets,I=K.map((k,i)=>{const m=new Image;m.src=`k${i}.png`;return m});
const fs=(w,s)=>{g.font=`${w} ${s}px S`;g.letterSpacing=(-s*.035)+'px'},rr=(x,y,w,h,r)=>{g.beginPath();g.roundRect(x,y,w,h,r)};
const fit=(w,s,t,max)=>{fs(w,s);while(g.measureText(t).width>max&&s>15)fs(w,--s);return s};
const line=(a,w,col)=>{g.strokeStyle=col;g.lineWidth=w;g.lineCap='round';g.beginPath();g.moveTo(a[0],a[1]);g.lineTo(a[2],a[3]);g.stroke()};
function pill(t,x,y,s,bg,fg){fs(800,s);const w=g.measureText(t).width+s*1.1,h=s*1.75;g.fillStyle=bg;rr(x-w/2,y,w,h,s*.5);g.fill();g.fillStyle=fg;g.textAlign='left';g.fillText(t,x-w/2+s*.55,y+s*1.23)}
function racket(i,x,y,a,H,al=1,sx=1){const k=I[i],s=H/k.height;g.save();g.globalAlpha*=al;g.translate(x,y);g.rotate(a);g.scale(sx,1);g.shadowColor='rgba(8,14,40,.4)';g.shadowBlur=H*.06;g.shadowOffsetY=H*.035;g.drawImage(k,-k.width*s/2,-H*.5,k.width*s,H);g.restore()}
// talão do cupão: o código é PADEL10 e a loja é a PadelPROShop (a marca padelcoupon só aparece no rodapé final)
function ticket(){const X=60,Y=186,W=960,H=104,C=470,n=15;g.save();g.shadowColor='rgba(8,14,40,.35)';g.shadowBlur=18;g.shadowOffsetY=6;g.beginPath();g.roundRect(X,Y,W,H,24);g.fillStyle='#fff';g.fill();g.shadowColor='transparent';
 g.save();g.beginPath();g.roundRect(X,Y,W,H,24);g.clip();g.fillStyle=NV;g.fillRect(X,Y,C,H);g.restore();
 g.textAlign='left';g.fillStyle='#fff';fs(600,34);g.fillText('Code',X+30,Y+65);const w=g.measureText('Code').width;g.fillStyle=LM;fit(800,70,'PADEL10',C-w-78);g.fillText('PADEL10',X+44+w,Y+76);
 g.strokeStyle='#c9d3e2';g.lineWidth=5;g.lineCap='round';g.setLineDash([1,14]);g.beginPath();g.moveTo(X+C+4,Y+22);g.lineTo(X+C+4,Y+H-18);g.stroke();g.setLineDash([]);
 g.fillStyle=NV;g.textAlign='center';const m=X+C+(W-C)/2+6;fs(800,42);g.fillText('10% off',m,Y+48);fs(800,34);g.fillText('at PadelPROShop',m,Y+86);g.restore()}
// caixa do código: diz sempre em que loja funciona
function codebox(k,y){const H=270;g.fillStyle=NV;rr(60,y,960,H,44);g.fill();g.fillStyle='#fff';rr(60,y,960,84,[44,44,0,0]);g.fill();g.strokeStyle=NV;g.lineWidth=6;rr(63,y+3,954,H-6,42);g.stroke();
 g.fillStyle=NV;g.textAlign='center';fs(800,46);g.fillText('Use it at padelproshop.com',540,y+59);
 g.textAlign='left';g.fillStyle='#c9d3e2';fs(600,36);g.fillText('Discount code',108,y+138);g.fillStyle=LM;fs(800,88);g.fillText('PADEL10',104,y+228);g.textAlign='right';
 if(k){g.fillStyle='#c9d3e2';fs(600,42);const p=eur(k.price);g.fillText(p,972,y+138);const w=g.measureText(p).width;line([972-w,y+124,972,y+124],4,'#c9d3e2');g.fillStyle='#fff';fs(800,84);g.fillText(eur(k.code),972,y+228)}
 else{g.fillStyle='#fff';fs(800,84);g.fillText('10% off',972,y+228)}g.textAlign='left'}
function winner(W,u){const k=K[W],e=eo(u/.45);g.save();g.translate(0,1920*(1-e));g.fillStyle=LM;g.fillRect(0,0,1080,1920);ticket();g.fillStyle=NV;g.textAlign='left';fs(800,150);g.fillText('Winner!',60,430);
 fit(800,54,k.title,960);g.fillText(k.title,62,510);if(k.by){fs(600,44);g.fillText('by '+k.by,62,574)}
 racket(W,540,892,.12*Math.sin(u*1.6)-.05,570);g.globalAlpha=cl((u-.9)/.3);codebox(k,1205);g.globalAlpha=cl((u-1.7)/.3);g.fillStyle=NV;fs(800,50);g.fillText('Did you pick number '+(W+1)+'?',62,1540);fs(600,30);g.fillText('Price at PadelPROShop, '+D.date+'   padelcoupon.com',62,1594);g.restore()}
window.ready=()=>Promise.all([...[600,800].map(w=>document.fonts.load(w+' 40px S')),...I.map(i=>i.decode())]);
