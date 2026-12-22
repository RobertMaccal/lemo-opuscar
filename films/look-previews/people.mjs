// Hand-drawn 2D people: painted form shading + pencil strokes -> transparent PNGs
import {createRequire} from 'module'; const {chromium}=createRequire('/home/user/lemo-opuscar/')('playwright'); import fs from 'fs';
fs.mkdirSync('out',{recursive:true});
let sd=5; const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647}, rr=(a,b)=>a+(b-a)*rnd();
const L={ // l lit, m mid, d dark
 A:{sk:['#ffd2a6','#c4805f','#4a3040'],su:['#53617f','#28324b','#131a2c'],sh:['#fff0d8','#8790ab'],ha:['#6b5550','#1c1822'],gl:['#a9cfe8','#0d0f1a'],co:['#4d5b78','#222c44','#0f1524'],pk:['#a8935f','#5f573c','#2c2b27'],lea:['#c98247','#5a3523'],tie:'#1a1e30',rim:'#cfe6f7',pc:'#120d18',pa:.20,ln:null},
 B:{sk:['#fffaf0','#efe6d8','#c9c0b4'],su:['#4a4c54','#303239','#212329'],sh:['#fffdf8','#dcd6cc'],ha:['#4b4c54','#1b1c21'],gl:['#e9e4da','#17181d'],co:['#4a4c54','#303239','#212329'],pk:['#efe8da','#cfc6b6','#a39b8e'],lea:['#d8443a','#a52b24'],tie:'#c8362c',rim:null,pc:'#17181d',pa:.42,ln:'#17181d'},
 C:{sk:['#ffc98e','#b8623f','#16323b'],su:['#1f4d57','#123640','#081d26'],sh:['#ffdfb2','#2f626b'],ha:['#1f4d57','#06151c'],gl:['#ffb067','#051118'],co:['#1c4852','#0f303a','#071a22'],pk:['#2c5f68','#17404a','#0a2029'],lea:['#f08a3c','#9c4a22'],tie:'#081d26',rim:'#ffb671',pc:'#051118',pa:.22,ln:null}};
let id=0; const cp=(d,x)=>{const i='k'+id++;return `<clipPath id="${i}"><path d="${d}"/></clipPath><g clip-path="url(#${i})">${x}</g>`};
const P=(d,f,b=0,o=1)=>`<path d="${d}" fill="${f}" opacity="${o}" ${b?`filter="url(#b${b})"`:''}/>`;
const grad=(a,x1,y1,x2,y2)=>{const i='g'+id++;return [`<linearGradient id="${i}" gradientUnits="userSpaceOnUse" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}">${a.map(([o,c])=>`<stop offset="${o}" stop-color="${c}"/>`).join('')}</linearGradient>`,`url(#${i})`]};
const S=(d,c,w,o=1)=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" opacity="${o}" stroke-linecap="round" stroke-linejoin="round"/>`;
// pencil hatching: tapered short strokes inside a box
function hatch(x0,y0,x1,y1,ang,gap,len,c,o,w=1.6){let s='';const ca=Math.cos(ang),sa=Math.sin(ang),n=(x1-x0)*(y1-y0)/(gap*len);
 for(let i=0;i<n;i++){const x=rr(x0,x1),y=rr(y0,y1),l=len*rr(.5,1.3)/2,b=rr(-5,5);s+=`<path d="M${(x-ca*l).toFixed(1)} ${(y-sa*l).toFixed(1)}Q${(x-sa*b).toFixed(1)} ${(y+ca*b).toFixed(1)} ${(x+ca*l).toFixed(1)} ${(y+sa*l).toFixed(1)}" stroke-width="${(w*rr(.5,1.3)).toFixed(2)}"/>`}
 return `<g fill="none" stroke="${c}" opacity="${o}" stroke-linecap="round">${s}</g>`}
const defs=`<defs>${[3,6,12,24,44].map(v=>`<filter id="b${v}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="${v}"/></filter>`).join('')}
<filter id="hand" x="-3%" y="-3%" width="106%" height="106%"><feTurbulence type="fractalNoise" baseFrequency=".02" numOctaves="2" seed="4"/><feDisplacementMap in="SourceGraphic" scale="4"/></filter>
<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".75" numOctaves="2" seed="7" result="g"/><feColorMatrix in="g" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1.5 0 0 -.62" result="m"/><feComposite in="m" in2="SourceAlpha" operator="in" result="q"/><feComponentTransfer in="q" result="r"><feFuncA type="linear" slope=".22"/></feComponentTransfer><feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="r"/></feMerge></filter></defs>`;
function profile(c){ // faces right, light from the right (the window)
 const face='M600 214 C634 226 654 262 660 300 C664 322 668 334 666 348 C662 360 656 366 660 380 C670 410 694 446 708 474 C714 488 706 498 690 502 C682 504 678 508 680 516 C686 526 694 534 692 544 C690 550 682 553 680 557 C686 563 690 570 686 580 C682 590 674 594 674 604 C678 620 686 640 680 662 C672 686 644 698 616 694 C572 688 528 668 492 640 C470 660 466 700 470 760 L330 760 C338 690 330 640 316 590 C280 540 268 470 276 390 C288 270 400 180 500 180 C540 180 574 200 600 214Z';
 const hair='M664 296 C656 250 640 214 606 186 C566 142 480 122 410 144 C318 172 258 250 254 350 C252 430 274 510 312 580 C330 590 352 590 372 582 C376 552 380 520 392 498 C376 470 372 432 388 412 C404 396 424 402 434 418 L446 404 C446 368 456 330 484 306 C530 276 600 268 664 296Z';
 const ear='M392 418 C404 398 440 402 450 430 C458 456 446 484 438 508 C432 530 416 540 404 528 C392 510 380 450 392 418Z';
 const suit='M-40 1500 C-30 1200 0 960 80 850 C150 770 260 740 338 700 C380 740 440 772 500 760 C560 800 640 850 684 930 C740 1040 760 1240 770 1500Z';
 const arm='M96 1500 C80 1300 90 1050 170 930 C230 860 330 880 372 960 C430 1080 450 1280 470 1500Z';
 const collar='M326 690 C360 668 430 672 476 700 C500 716 520 744 532 780 L500 850 C450 800 380 760 318 744Z';
 const shirt='M476 716 C520 740 560 790 590 850 C620 920 640 1000 648 1100 C590 1000 530 900 492 830Z';
 const lap='M318 736 C380 756 446 800 500 852 L560 930 L520 960 L600 1010 C640 1090 660 1200 668 1320 C560 1180 440 1000 380 900 C340 840 318 790 318 736Z';
 const lens='M584 372 C612 360 648 358 668 366 C674 392 668 424 648 440 C624 450 598 440 588 420 C582 404 580 388 584 372Z';
 const [g1,G1]=grad([[0,c.sk[2]],[.42,c.sk[2]],[.70,c.sk[1]],[.90,c.sk[0]],[1,c.sk[0]]],330,560,700,500), [g2,G2]=grad([[0,c.su[2]],[.55,c.su[1]],[1,c.su[0]]],60,1150,800,1000),[g3,G3]=grad([[0,c.ha[1]],[.65,c.ha[1]],[1,c.ha[0]]],300,420,640,150),[g4,G4]=grad([[0,c.sh[1]],[.5,c.sh[1]],[1,c.sh[0]]],320,760,640,800),[g5,G5]=grad([[0,c.gl[1]],[.45,c.gl[1]],[1,c.gl[0]]],586,440,690,356),[g6,G6]=grad([[0,c.su[2]],[.5,c.su[2]],[1,c.su[1]]],90,1200,480,1080);
 let strands='';for(let i=0;i<70;i++){const t=i/70,y=150+t*250,o=rr(.15,.6);strands+=S(`M${648-t*250+rr(-8,8)} ${270-60*Math.sin(t*2)+t*120+rr(-6,6)} C${540-t*200} ${150+t*110+rr(-10,10)} ${400-t*110} ${150+t*150+rr(-10,10)} ${300-t*24+rr(-10,10)} ${330+t*210+rr(-20,20)}`,i%3?c.ha[1]:c.ha[0],rr(1.4,4),i%3?.8:o)}
 const O=(d,w=1)=>c.ln?S(d,c.ln,4.4*w):'';
 return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-60 80 860 1420" width="1720" height="2840">${defs}<defs>${g1}${g2}${g3}${g4}${g5}${g6}</defs><g filter="url(#grain)"><g filter="url(#hand)">
 ${P(suit,G2)}${cp(suit,P('M560 860 C640 960 690 1200 700 1500 L800 1500 L800 900Z',c.su[0],24,.7)+P('M400 960 C520 1120 600 1300 620 1500 L470 1500Z',c.su[2],24,.8)+hatch(-40,780,760,1500,1.25,17,90,c.pc,c.pa*.9,2.2))}
 ${P(face,G1)}${cp(face,
   P('M470 640 C520 672 580 694 640 698 L600 760 L300 780 L310 560Z',c.sk[2],6,.95)      // cast shadow under the jaw
  +P('M556 520 C580 560 590 610 640 672 C560 680 500 640 480 600 C500 560 530 530 556 520Z',c.sk[2],24,.55) // hollow cheek
  +P('M560 470 C600 452 640 456 668 474 C660 500 620 520 580 512Z',c.sk[0],12,.55)        // cheekbone
  +P('M588 356 C620 340 654 340 672 350 L664 384 L590 390Z',c.sk[2],6,.8)                // brow shadow
  +P('M666 496 C680 484 700 494 708 484 L704 506 L680 512Z',c.sk[2],3,.75)               // under the nose
  +P('M652 474 C646 486 652 500 664 502 C660 490 660 482 652 474Z',c.sk[2],3,.7)          // nostril wing
  +P('M648 542 C664 536 684 540 696 546 L682 560 C670 558 656 552 648 542Z',c.sk[2],3,.62) // upper lip
  +P('M650 590 C664 588 678 592 688 588 L680 606 C666 606 656 602 650 590Z',c.sk[2],6,.6)  // under the lip
  +P('M640 500 C632 520 630 540 636 556 C626 540 624 520 632 502Z',c.sk[2],3,.45)
  +(c.ln?'':P('M560 600 C600 560 650 620 690 590 L700 720 L540 700Z',c.sk[2],12,.22))      // beard shadow
  +hatch(420,430,640,700,-.9,12,34,c.pc,c.pa,1.5)+hatch(300,560,500,760,-.7,9,44,c.pc,c.pa*1.2,1.8))}
 ${S('M646 556 C658 549 674 549 688 550',c.ln||c.sk[2],3.4,.9)}
 ${O(face)}${P(ear,c.sk[2])}${cp(ear,P('M424 408 C450 420 456 460 436 510 L470 510 L470 400Z',c.sk[1],3,.9))}${S('M406 430 C420 416 438 430 436 456 C434 476 420 486 416 506 M410 452 C420 448 424 462 416 474',c.ln||c.pc,3,.6)}
 ${P(hair,G3)}${cp(hair,strands)}
 ${S('M584 346 C606 338 634 340 656 351',c.ha[1],12,.95)}
 ${S('M592 380 C540 384 480 398 424 420',c.gl[1],9)}${P(lens,G5)}${cp(lens,P('M640 350 L664 350 L640 450 L612 450Z',c.gl[0],3,.35)+(GL?`<g transform="translate(${GL} 0)">${P('M600 340 L622 340 L598 460 L576 460Z','#ffffff',3,.75)}${P('M630 340 L637 340 L613 460 L606 460Z','#ffffff',3,.5)}</g>`:''))}${S(lens,c.gl[1],5)}
 ${P(collar,G4)}${P(shirt,G4)}${P('M536 790 L566 800 C610 880 634 980 646 1090 L622 1050 C590 960 560 870 530 822Z',c.tie)}${cp(collar,hatch(318,670,470,850,-.6,14,36,c.pc,c.pa*.8,1.6))}
 ${P(lap,G2)}${cp(lap,P('M500 852 L560 930 L520 960 L600 1010 C640 1090 660 1200 668 1320 L700 1320 L640 960Z',c.su[0],6,.5))}${S('M318 736 C380 756 446 800 500 852 L560 930 L520 960 L600 1010 C640 1090 660 1200 668 1320',c.ln||c.su[0],c.ln?5:3,c.ln?1:.7)}${S('M380 900 C440 1000 560 1180 668 1320',c.ln||c.pc,4,.6)}
 ${P(arm,G6)}${cp(arm,P('M360 940 C430 1080 450 1280 460 1500 L420 1500 C420 1280 390 1100 330 960Z',c.su[0],12,.55)+P('M150 1200 C240 1230 340 1210 420 1160 L420 1190 C340 1250 240 1260 150 1230Z',c.su[2],6,.8)+P('M160 1330 C250 1370 350 1350 440 1290 L440 1320 C350 1390 250 1400 160 1360Z',c.su[2],6,.8)+hatch(80,880,470,1500,1.1,14,80,c.pc,c.pa,2.2))}${S('M170 930 C230 860 330 880 372 960 C430 1080 450 1280 470 1500',c.ln||c.pc,4,c.ln?1:.55)}
 ${O(hair)}${O(ear,.8)}${O(suit)}${O(collar,.9)}${O('M476 716 C520 740 560 790 590 850')}
 ${c.rim?cp(face,S('M664 316 C667 330 668 338 666 348 C662 360 656 366 660 380 C670 410 694 446 708 474 C714 488 706 498 690 502',c.rim,9,.8)+S('M692 540 C690 550 682 553 680 557 C686 563 690 570 686 580 C682 590 674 594 674 604 C678 620 686 640 680 662 C672 686 644 698 616 694',c.rim,8,.7)):''}
 ${c.rim?cp(hair,S('M664 296 C656 250 640 214 606 186 C566 142 480 122 410 144',c.rim,8,.55)):''}${c.rim?cp(suit,S('M600 822 C640 850 664 890 684 930 C740 1040 760 1240 770 1500',c.rim,14,.7)):''}
 </g></g></svg>`}
let PH=0,GL=0;
const wind=d=>d.replace(/(-?\d+(?:\.\d+)?) (-?\d+(?:\.\d+)?)/g,(m,x,y)=>{x=+x;y=+y;const k=Math.max(0,(y-540)/400)**1.5,e=k*(x<330?1.5:.6);return `${(x+e*26*Math.sin(PH-y*.011)).toFixed(1)} ${(y+e*(x<330?30:7)*Math.sin(PH*1+1.1-x*.012)).toFixed(1)}`});
function back(c){ // from behind, coat pulled to the left by the wind, one hand on the rail
 const head='M404 92 C404 58 428 40 456 40 C486 40 510 60 510 96 C510 126 500 144 492 160 L424 160 C414 144 404 124 404 92Z';
 const coat='M424 184 C388 200 330 208 306 236 C288 262 284 330 288 400 C292 470 304 520 300 580 C288 690 240 790 150 880 C120 912 96 926 84 950 C130 948 170 962 214 940 C250 952 290 940 330 958 C380 944 430 966 478 948 C520 960 566 946 604 936 C612 820 590 700 598 580 C596 520 612 470 616 400 C620 330 618 262 600 236 C578 208 524 200 492 184Z';
 const armR='M592 236 C622 262 636 330 644 410 C650 480 658 540 660 612 L622 620 C612 560 602 490 594 420 C586 350 580 300 582 254Z';
 const armL='M310 236 C278 268 268 350 262 430 C256 500 250 560 252 626 L292 632 C298 560 310 490 318 420 C326 350 326 290 320 250Z';
 const lL='M330 930 C334 1040 330 1160 322 1330 C330 1344 372 1346 388 1334 C404 1200 420 1080 436 940Z', lR='M472 940 C482 1080 500 1200 520 1330 C534 1344 572 1342 584 1328 C584 1180 586 1060 586 930Z';
 const pack='M362 244 C404 232 506 232 548 244 C564 310 564 420 550 500 C508 516 404 516 360 500 C346 420 346 310 362 244Z';
 const cs='M150 700 L316 692 C324 692 328 698 328 704 L336 826 C336 834 330 838 324 838 L156 846 C148 846 144 840 144 834 L138 714 C138 706 142 700 150 700Z';
 const [g1,G1]=grad([[0,c.co[2]],[.55,c.co[1]],[.9,c.co[1]],[1,c.co[0]]],250,600,630,560),[g2,G2]=grad([[0,c.pk[2]],[.6,c.pk[1]],[1,c.pk[0]]],340,380,570,360),[g3,G3]=grad([[0,c.lea[1]],[1,c.lea[0]]],150,850,330,680);
 const O=(d,w=1)=>c.ln?S(d,c.ln,5*w):''; const rim=(d,w=9,o=.9)=>c.rim?S(d,c.rim,w,o):'';
 return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="60 20 720 1360" width="1440" height="2720">${defs}<defs>${g1}${g2}${g3}</defs><g filter="url(#grain)"><g filter="url(#hand)">
 ${P(lL,c.co[2])}${P(lR,c.co[1])}${cp(lR,rim('M586 930 C586 1060 584 1180 584 1328',16,.8))}${cp(lL,rim('M436 940 C420 1080 404 1200 388 1334',9,.35))}${P('M316 1322 C300 1344 304 1362 318 1366 L382 1366 C392 1352 392 1340 388 1326Z',c.ha[1])}${P('M518 1322 C514 1344 520 1360 530 1362 L598 1360 C606 1348 596 1330 584 1320Z',c.ha[1])}${O(lL)}${O(lR)}
 ${P(armR,c.co[1])}${cp(armR,rim('M592 236 C622 262 636 330 644 410 C650 480 658 540 660 612',14))}${O(armR)}${P('M624 614 L659 608 C666 626 670 644 668 662 C667 680 662 696 656 704 C650 708 644 706 641 700 C636 704 630 700 629 692 C624 676 622 650 624 614Z',c.sk[1])}${P('M626 630 C618 642 614 658 617 670 C621 676 628 672 630 662Z',c.sk[2])}${S('M643 698 C646 684 646 672 644 662 M654 700 C657 686 657 674 655 664',c.pc,2,.5)}${P('M656 612 C666 640 668 668 662 692 L656 694 C660 668 658 640 650 614Z',c.sk[0])}
 ${wind(P(coat,G1))}${wind(cp(coat,P('M430 560 C400 700 330 840 240 950 L300 960 C380 860 430 700 446 560Z',c.co[2],12,.9)+P('M520 560 C520 700 500 840 470 960 L520 960 C540 820 540 700 536 560Z',c.co[2],12,.8)+P('M350 620 C320 740 240 850 160 930 L190 940 C280 850 350 740 372 620Z',c.co[0],12,.45)+P('M300 560 L610 560 L608 592 L302 592Z',c.co[2],3,.8)+hatch(90,560,610,960,1.95,15,90,c.pc,c.pa,2.4)+hatch(290,200,610,560,1.4,17,60,c.pc,c.pa*.8,2)+rim('M600 236 C618 262 620 330 616 400 C612 470 596 520 598 580 C590 700 612 820 604 936',18)))}${wind(O(coat))}${c.ln?S('M430 600 C400 720 330 850 250 945 M528 600 C530 720 510 850 480 945 M350 640 C320 750 240 860 170 930',c.ln,3.4,.8):''}
 ${P('M366 214 L392 206 L388 520 L356 520Z',c.pk[2])}${P('M522 206 L546 214 L556 520 L526 520Z',c.pk[2])}${P(pack,G2)}${cp(pack,P('M340 340 L570 340 L570 352 L340 352Z',c.pk[2])+P('M340 424 L570 424 L570 436 L340 436Z',c.pk[2])+P('M340 352 L570 352 L570 372 L340 372Z',c.pk[2],6,.5)+hatch(350,240,460,510,1.2,12,40,c.pc,c.pa,1.8)+rim('M548 244 C564 310 564 420 550 500',9,.7))}${O(pack)}${c.ln?S('M352 340 L560 340 M352 436 L558 436',c.ln,3,.8):''}
 ${P(armL,c.co[2])}${O(armL)}${P('M250 622 C244 660 248 690 262 704 L284 700 C296 680 296 652 292 626Z',c.sk[1])}${P(cs,G3)}${cp(cs,P('M130 690 L340 684 L340 716 L130 724Z',c.lea[0],3,.6)+hatch(140,700,335,840,.6,14,40,c.pc,c.pa,2))}${O(cs)}${S('M222 700 C222 676 270 672 270 698',c.ln||c.pc,9)}
 ${P('M430 150 L488 150 L494 192 C474 204 444 204 422 192Z',c.sk[2])}${P('M420 176 C442 188 476 188 498 176 L506 204 C480 220 438 220 412 204Z',c.sh[c.ln?0:1])}${O('M420 176 C442 188 476 188 498 176')}
 ${P('M402 100 C392 94 390 118 402 130Z',c.sk[2])}${P('M512 100 C522 94 524 118 510 130Z',c.sk[0])}${P(head,c.ha[1])}${cp(head,[...Array(26)].map((_,i)=>S(`M${456+rr(-6,6)} 44 C${400+i*4.4} 60 ${398+i*4.6} 110 ${424+i*2.7} 164`,c.ha[0],2,rr(.1,.45))).join('')+rim('M480 44 C506 54 512 84 508 108 C506 132 498 148 492 162',10,.85))}${O(head)}
 </g></g></svg>`}
const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1720,height:2840}});
const shoot=async(svg,name,w,h)=>{await p.setContent(`<body style="margin:0;background:transparent">${svg}</body>`); await p.screenshot({path:`out/${name}.png`,omitBackground:true,clip:{x:0,y:0,width:w,height:h}})};
if(process.argv[2]==='anim'){ // look A: 10 coat drawings (a loop at 12 per second) and 9 of a light passing over the glasses
 for(let i=0;i<10;i++){sd=5;id=0;PH=i/10*2*Math.PI;await shoot(back(L.A),'back_A_'+i,1440,2720)}
 PH=0;for(let i=0;i<9;i++){sd=5;id=0;GL=i?-60+i*18:0;await shoot(profile(L.A),'port_A_'+i,1720,2840)}
}else for(const k of (process.argv[2]||'ABC')) for(const [n,f,w,h] of [['port',profile,1720,2840],['back',back,1440,2720]]){sd=5;await shoot(f(L[k]),n+'_'+k,w,h)}
await b.close();
