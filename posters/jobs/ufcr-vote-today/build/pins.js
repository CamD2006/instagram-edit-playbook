// Retro pin-back buttons + die-cut stickers as inline SVG. <div class="pin" data-pin="vote"></div>
const NAVY='#13235B', RED='#C8202F', OR='#FA4616', CREAM='#F4EAD3', BLUE='#0021A5';
let n=0;
function ring(id,r,txt,size,fill,ls){return `<path id="${id}" d="M200,${200+r} A${r},${r} 0 1,1 200.1,${200+r}" fill="none"/>
<text font-family="${'Oswald-700'}" font-size="${size}" fill="${fill}" letter-spacing="${ls||4}"><textPath href="#${id}" startOffset="50%" text-anchor="middle">${txt}</textPath></text>`}
function star(cx,cy,r,f){let p=[];for(let i=0;i<10;i++){const a=-Math.PI/2+i*Math.PI/5,rr=i%2?r*.42:r;p.push((cx+rr*Math.cos(a)).toFixed(1)+','+(cy+rr*Math.sin(a)).toFixed(1))}return `<polygon points="${p.join(' ')}" fill="${f}"/>`}
function button(face){const k='p'+(n++);return `<svg viewBox="0 0 400 400" xmlns="http://www.w3.org/2000/svg">
<defs><radialGradient id="${k}g" cx="35%" cy="28%" r="75%"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".35" stop-color="#fff" stop-opacity=".08"/><stop offset=".8" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".35"/></radialGradient>
<pattern id="${k}h" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="3.5" cy="3.5" r="1.3" fill="#000" opacity=".16"/></pattern>
<clipPath id="${k}c"><circle cx="200" cy="200" r="194"/></clipPath></defs>
<g clip-path="url(#${k}c)">${face(k)}<rect width="400" height="400" fill="url(#${k}h)"/></g>
<circle cx="200" cy="200" r="194" fill="url(#${k}g)"/>
<circle cx="200" cy="200" r="192" fill="none" stroke="#000" stroke-opacity=".28" stroke-width="5"/>
<circle cx="200" cy="200" r="186" fill="none" stroke="#fff" stroke-opacity=".25" stroke-width="2"/>
<ellipse cx="140" cy="95" rx="90" ry="34" transform="rotate(-32 140 95)" fill="#fff" opacity=".22"/></svg>`}
const PINS={
 vote:()=>button(k=>`<rect width="400" height="400" fill="${NAVY}"/><circle cx="200" cy="200" r="132" fill="${RED}"/>
  ${ring(k+'r',160,'★ ELECTION DAY ★ NOV 3 ★ 2026',30,CREAM,6)}
  <text x="200" y="228" text-anchor="middle" font-family="Ultra" font-size="76" fill="${CREAM}">VOTE</text>
  ${star(200,130,20,CREAM)}<rect x="120" y="252" width="160" height="10" fill="${CREAM}"/>`),
 gators:()=>button(k=>`<rect width="400" height="400" fill="${OR}"/>
  ${[0,1,2,3,4].map(i=>`<rect x="0" y="${i*80+40}" width="400" height="40" fill="#fff" opacity=".14"/>`).join('')}
  <text x="200" y="175" text-anchor="middle" font-family="Shrikhand" font-size="74" fill="${BLUE}">Gators</text>
  <text x="200" y="268" text-anchor="middle" font-family="Ultra" font-size="78" fill="#fff" stroke="${BLUE}" stroke-width="7" paint-order="stroke">VOTE</text>`),
 polls:()=>button(k=>`<rect width="400" height="400" fill="${CREAM}"/>
  ${ring(k+'r',158,'★ POLLS OPEN ★ ALL DAY',34,NAVY,6)}
  <circle cx="200" cy="200" r="124" fill="${NAVY}"/>
  <text x="200" y="182" text-anchor="middle" font-family="AlfaSlabOne" font-size="66" fill="${CREAM}">7AM</text>
  <text x="200" y="268" text-anchor="middle" font-family="AlfaSlabOne" font-size="66" fill="${OR}">7PM</text>
  <rect x="160" y="203" width="80" height="7" fill="${CREAM}"/>`),
 ufcr:()=>button(k=>`<rect width="400" height="400" fill="#fff"/>
  ${ring(k+'r',162,'UF COLLEGE REPUBLICANS ★',33,BLUE,5)}
  <circle cx="200" cy="200" r="128" fill="${BLUE}"/>
  <image href="../../../brand/ufcr/shield.png" x="118" y="104" width="164" height="190" preserveAspectRatio="xMidYMid meet"/>`),
 nov3:()=>button(k=>`<rect width="400" height="400" fill="${RED}"/>
  ${[...Array(7)].map((_,i)=>`<rect x="0" y="${i*58}" width="400" height="29" fill="#fff"/>`).join('')}
  <rect width="190" height="200" fill="${NAVY}"/>${[...Array(9)].map((_,i)=>star(32+(i%3)*62,40+Math.floor(i/3)*62,17,'#fff')).join('')}
  <circle cx="200" cy="250" r="96" fill="${CREAM}" stroke="${NAVY}" stroke-width="8"/>
  <text x="200" y="240" text-anchor="middle" font-family="Oswald-700" font-size="44" fill="${NAVY}" letter-spacing="4">NOV</text>
  <text x="200" y="318" text-anchor="middle" font-family="Ultra" font-size="92" fill="${RED}">3</text>`),
};
// die-cut stickers (white border + soft shadow done in CSS)
const STK={
 ivoted:()=>`<svg viewBox="0 0 520 330" xmlns="http://www.w3.org/2000/svg">
  <ellipse cx="260" cy="165" rx="252" ry="157" fill="#fff"/>
  <ellipse cx="260" cy="165" rx="232" ry="138" fill="${NAVY}"/>
  <clipPath id="ivc"><ellipse cx="260" cy="165" rx="218" ry="124"/></clipPath>
  <g clip-path="url(#ivc)"><rect width="520" height="330" fill="#fff"/>${[...Array(7)].map((_,i)=>`<rect x="0" y="${41+i*36}" width="520" height="18" fill="${RED}"/>`).join('')}</g>
  <ellipse cx="260" cy="165" rx="170" ry="70" fill="${NAVY}"/>
  <text x="260" y="188" text-anchor="middle" font-family="Shrikhand" font-size="68" fill="#fff">I Voted</text>
  ${star(118,72,18,'#fff')}${star(402,72,18,'#fff')}${star(118,258,18,'#fff')}${star(402,258,18,'#fff')}</svg>`,
 oval:()=>`<svg viewBox="0 0 520 330" xmlns="http://www.w3.org/2000/svg">
  <ellipse cx="260" cy="165" rx="252" ry="157" fill="#fff"/>
  <ellipse cx="260" cy="165" rx="232" ry="138" fill="${OR}"/>
  <ellipse cx="260" cy="165" rx="214" ry="120" fill="none" stroke="#fff" stroke-width="5" stroke-dasharray="2 12" stroke-linecap="round"/>
  <text x="260" y="150" text-anchor="middle" font-family="Oswald-700" font-size="40" fill="#fff" letter-spacing="10">GO GATORS</text>
  <text x="260" y="226" text-anchor="middle" font-family="Ultra" font-size="68" fill="${BLUE}">GO VOTE</text></svg>`,
};
document.querySelectorAll('[data-pin]').forEach(e=>e.innerHTML=PINS[e.dataset.pin]());
document.querySelectorAll('[data-stk]').forEach(e=>e.innerHTML=STK[e.dataset.stk]());
