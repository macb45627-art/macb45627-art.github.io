(function(){var d=document;function $(s){return d.querySelector(s)}
var tb=$("#theme");if(tb)tb.addEventListener("click",function(){var c=d.documentElement.dataset.theme||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light"),n=c==="dark"?"light":"dark";d.documentElement.dataset.theme=n;try{localStorage.setItem("pyd-theme",n)}catch(e){}});
d.querySelectorAll("[data-copy]").forEach(function(b){b.addEventListener("click",function(){if(navigator.clipboard)navigator.clipboard.writeText(b.dataset.copy).then(function(){b.textContent="Enlace copiado"})})});
function favs(){try{return JSON.parse(localStorage.getItem("pyd-fav")||"[]")}catch(e){return[]}}
var fb=$("#fav");if(fb){var id=fb.dataset.id;var paint=function(){var on=favs().indexOf(id)>-1;fb.setAttribute("aria-pressed",on);fb.textContent=on?"Guardada en favoritos":"Guardar en favoritos"};paint();fb.addEventListener("click",function(){var l=favs(),i=l.indexOf(id);if(i>-1)l.splice(i,1);else l.push(id);try{localStorage.setItem("pyd-fav",JSON.stringify(l))}catch(e){}paint()})}
var res=$("#results");if(!res)return;var base=res.dataset.base,fav=res.dataset.mode==="fav",q=$("#q"),sp=$("#sp"),fr=$("#fr"),to=$("#to"),ix=[];
var p=new URLSearchParams(location.search);if(q&&p.get("q"))q.value=p.get("q");
function fmt(i){return i.length===10?new Date(i+"T12:00:00").toLocaleDateString("es-ES",{day:"numeric",month:"long",year:"numeric"}):new Date(i+"-01T12:00:00").toLocaleDateString("es-ES",{month:"long",year:"numeric"})}
function draw(){var t=(q&&q.value||"").toLowerCase().trim(),s=sp?sp.value:"",a=fr?fr.value:"",b=to?to.value:"",f=favs();res.textContent="";var n=0;
ix.forEach(function(x){if(fav&&f.indexOf(x.id)<0)return;if(s&&x.s!==s)return;if(a&&x.iso.slice(0,10)<a.slice(0,x.iso.length>7?10:7))return;if(b&&x.iso.slice(0,10)>b)return;
if(t&&(x.t+" "+x.l+" "+x.g.join(" ")).toLowerCase().indexOf(t)<0)return;n++;
var h=d.createElement("div");h.className="hit";var m=d.createElement("p");m.className="meta";m.textContent=x.c+" · "+fmt(x.iso);var h3=d.createElement("h3"),l=d.createElement("a");l.href=base+"noticias/"+x.id+"/";l.textContent=x.t;h3.appendChild(l);var pp=d.createElement("p");pp.textContent=x.l;h.appendChild(m);h.appendChild(h3);h.appendChild(pp);res.appendChild(h)});
if(!n){var e=d.createElement("p");e.textContent=fav?"Todavía no has guardado noticias.":"No hay noticias que coincidan.";res.appendChild(e)}}
fetch(base+"search-index.json").then(function(r){return r.json()}).then(function(j){ix=j;draw()}).catch(function(){res.textContent="No se pudo cargar el índice. Si abres el sitio desde un archivo local, usa un servidor (por ejemplo python3 -m http.server)."});
[q,sp,fr,to].forEach(function(el){if(el)el.addEventListener("input",draw)})})();
