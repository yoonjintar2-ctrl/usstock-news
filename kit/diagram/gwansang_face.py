import subprocess
W=900
H='<svg xmlns="http://www.w3.org/2000/svg" width="900" height="900" viewBox="0 0 900 900">'
INK='#2b2320';F='font-family="Pretendard ExtraBold,Pretendard" font-weight="800"'
def eye(cx,sd):   # 초승달 눈웃음 눈
    return f'''<path d="M{cx-52} 440 Q{cx} 392 {cx+52} 438 Q{cx} 428 {cx-52} 440Z" fill="#fff" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>
<path d="M{cx-52} 440 Q{cx} 462 {cx+52} 438 Q{cx} 390 {cx-52} 440Z" fill="#fff" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>
<circle cx="{cx+16}" cy="428" r="19" fill="{INK}"/><circle cx="{cx+22}" cy="421" r="6" fill="#fff"/>
<path d="M{cx-44} 468 Q{cx} 484 {cx+42} 466" fill="none" stroke="{INK}" stroke-width="4" opacity=".6"/>
<path d="M{cx-62} 372 Q{cx} 338 {cx+62} 368" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'''
def wr(x,s): return ''.join(f'<path d="M{x} {430+k*13} q{s*16} {-6+k*6} {s*34} {-14+k*14}" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>' for k in range(3))
paper=f'''<defs><linearGradient id="p" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f8ecd0"/><stop offset="1" stop-color="#ecd7aa"/></linearGradient>
<filter id="r"><feTurbulence type="fractalNoise" baseFrequency=".035 .2" numOctaves="3" seed="4"/><feColorMatrix values="0 0 0 0 .55  0 0 0 0 .42  0 0 0 0 .22  0 0 0 .32 -.06"/><feComposite in2="SourceGraphic" operator="in"/></filter></defs>
<rect x="70" y="20" width="760" height="860" rx="26" fill="url(#p)"/><rect x="70" y="20" width="760" height="860" rx="26" fill="#000" filter="url(#r)"/>
<rect x="92" y="42" width="716" height="816" rx="14" fill="none" stroke="#a8322a" stroke-width="5"/>'''
face=f'''<path d="M255 400 Q240 190 450 180 Q660 190 645 400 Q650 560 590 660 Q530 750 450 752 Q370 750 310 660 Q250 560 255 400Z" fill="#fbe3c4" stroke="{INK}" stroke-width="9"/>
<path d="M255 410 Q212 392 218 460 Q226 526 264 516" fill="#fbe3c4" stroke="{INK}" stroke-width="8"/><path d="M645 410 Q688 392 682 460 Q674 526 636 516" fill="#fbe3c4" stroke="{INK}" stroke-width="8"/>
<path d="M250 390 Q236 210 330 170 Q450 96 578 166 Q668 220 650 392 Q632 300 590 262 Q470 300 330 256 Q268 300 250 390Z" fill="#6b625c" stroke="{INK}" stroke-width="7"/>
<path d="M300 210 Q440 130 590 212" stroke="#b9b2aa" stroke-width="7" fill="none"/>
<path d="M436 452 Q418 530 412 552 Q430 578 452 572 Q476 578 488 552" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>
<path d="M366 632 Q450 690 536 624 Q450 652 366 632Z" fill="#c2574b" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>
<ellipse cx="318" cy="548" rx="40" ry="24" fill="#e98b72" opacity=".45"/><ellipse cx="584" cy="548" rx="40" ry="24" fill="#e98b72" opacity=".45"/>'''+eye(352,-1)+eye(546,1)
R='#d8281f'
def lab(x,y,t,w): return f'<rect x="{x-w/2}" y="{y-46}" width="{w}" height="84" rx="42" fill="{R}" stroke="#fff" stroke-width="6"/><text x="{x}" y="{y+15}" text-anchor="middle" font-size="50" {F} fill="#fff">{t}</text>'
S={'gw0':paper+face+wr(612,1).replace('q16','q14')+wr(288,-1),
'gw1':f'<ellipse cx="352" cy="430" rx="78" ry="58" fill="none" stroke="{R}" stroke-width="10"/><ellipse cx="546" cy="430" rx="78" ry="58" fill="none" stroke="{R}" stroke-width="10"/><path d="M326 478 q-13 26 0 32 q15 -5 0 -32Z M572 478 q-13 26 0 32 q15 -5 0 -32Z" fill="#4aa3e0" stroke="{INK}" stroke-width="4"/>'+lab(268,112,'촉촉한 눈',250),
'gw2':f'<path d="M284 520 Q352 562 420 520 M478 520 Q546 562 614 520" fill="none" stroke="{R}" stroke-width="12" stroke-linecap="round"/>'+lab(640,112,'눈웃음',210),
'gw3':f'<path d="M640 330 L760 330 M728 300 L762 330 L728 360" fill="none" stroke="{R}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>'+lab(450,808,'곁눈질까지 = 도화안',470),
'gw4':f'<circle cx="270" cy="436" r="50" fill="{R}" fill-opacity=".22" stroke="{R}" stroke-width="11"/><circle cx="634" cy="436" r="50" fill="{R}" fill-opacity=".22" stroke="{R}" stroke-width="11"/>'+lab(450,808,'배우자 자리',300)}
for k,v in S.items():
    open(k+'.svg','w').write(H+v+'</svg>');subprocess.run(['rsvg-convert','-o',k+'.png',k+'.svg'],check=True)
