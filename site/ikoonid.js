const IKOON={auto:'<path d="M4 26v-7l5-2 4-7h13l5 7 5 2v7H4z"/><circle cx="12" cy="27" r="3.5"/><circle cx="29" cy="27" r="3.5"/>',
park:'<path d="M14 33V7h8a7.5 7.5 0 0 1 0 15h-8"/>',
viga:'<path d="M15 6h10v9h9v10h-9v9H15v-9H6V15h9z"/>',
jala:'<circle cx="22" cy="6.500" r="3"/><path d="M21 13l-3 10 6 5 1 7M18 23l-3 6-6 5M21 13l-7 3-2 6M21 13l4 6 6 2"/>',
ratas:'<circle cx="9" cy="27" r="6.500"/><circle cx="31" cy="27" r="6.500"/><path d="M9 27l6-13h11l5 13M15 14l5 13 6-13M9 27h11M12 11h6M24 9h4"/>',
andmed:'<path d="M9 5h16l7 7v23H9zM14 18h13M14 24h13M14 30h8"/>',
kontroll:'<path d="M7 21l9 9L34 10"/>',
ruhmad:'<path d="M6 6h11v11H6zM23 6h11v11H23zM6 23h11v11H6zM23 23h11v11H23z"/>',
vordlus:'<circle cx="9" cy="20" r="4.500"/><circle cx="31" cy="20" r="4.500"/><path d="M13.500 20h13"/>'};
const ikoon=(n,x)=>`<span class="ik${x?' x':''}"><svg viewBox="0 0 40 40" aria-hidden="true">${IKOON[n]}</svg></span>`;
/* Parkla: 200 kohta, iga koht = 0,5% juhtumitest */
function parkla(pr,v,veerge=25,ridu=8){const n=Math.round(pr*veerge*ridu/100),w=20,h=34,g=12;let s='',k=0;
for(let r=0;r<ridu;r++){const p=r>>1,y=p*(2*h+g)+(r%2)*h;for(let c=0;c<=veerge;c++)s+=`<path d="M${c*w+1} ${y}v${h}" stroke="#fff" stroke-opacity=".5" stroke-width="1.5"/>`;
if(r%2)s+=`<path d="M1 ${y}h${veerge*w}" stroke="#fff" stroke-opacity=".5" stroke-width="1.5"/>`;
for(let c=0;c<veerge;c++)if(k++<n){const x=c*w+4.5,t=y+4;s+=`<rect x="${x}" y="${t}" width="13" height="${h-8}" rx="4" fill="${v}"/><path d="M${x+2.5} ${t+8}h8M${x+2.500} ${t+19}h8" stroke="#2C3136" stroke-width="2.500"/>`}}
const H=(ridu/2)*(2*h+g)-g;return `<svg viewBox="0 0 ${veerge*w+2} ${H}" width="100%" role="img" aria-label="${n} täidetud kohta ${veerge*ridu}-st">${s}</svg>`}
