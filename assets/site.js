(function(){
 var sf=document.querySelector('.nav-search');
 if(sf){var inp=sf.querySelector('input'),box=sf.querySelector('.search-results'),root=sf.getAttribute('data-root')||'',data=null,loading=false,sel=-1;
  function norm(s){return (s||'').toLowerCase()}
  function load(cb){if(data)return cb();if(loading)return;loading=true;var x=new XMLHttpRequest();x.open('GET',root+'assets/search.json');x.onload=function(){try{data=JSON.parse(x.responseText)}catch(e){data=[]}cb()};x.onerror=function(){data=[];cb()};x.send()}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  function render(){var q=norm(inp.value).trim();sel=-1;if(q.length<2){box.hidden=true;box.innerHTML='';return}
   var tk=q.split(/\s+/),res=[];for(var i=0;i<data.length&&res.length<8;i++){var d=data[i],h=norm(d[0]+' '+d[1]+' '+d[2]);if(tk.every(function(w){return h.indexOf(w)>-1}))res.push(d)}
   box.innerHTML=res.length?res.map(function(d){return '<a href="'+root+d[3]+'">'+esc(d[0])+(d[1]?'<small>'+esc(d[1])+'</small>':'')+'</a>'}).join(''):'<div class="search-empty">Няма намерени продукти.</div>';box.hidden=false}
  inp.addEventListener('input',function(){load(render)});
  inp.addEventListener('focus',function(){if(inp.value.length>1)load(render);else load(function(){})});
  inp.addEventListener('keydown',function(e){var a=box.querySelectorAll('a');
   if(e.key==='ArrowDown'||e.key==='ArrowUp'){if(!a.length)return;e.preventDefault();sel=(sel+(e.key==='ArrowDown'?1:-1)+a.length)%a.length;a.forEach(function(n,i){n.classList.toggle('sel',i===sel)})}
   else if(e.key==='Enter'){var t=a[sel>-1?sel:0];if(t)location.href=t.href}
   else if(e.key==='Escape'){box.hidden=true}});
  document.addEventListener('click',function(e){if(!sf.contains(e.target))box.hidden=true});}
 var cs=document.querySelectorAll('[data-count]');
 function run(e){var n=+e.getAttribute('data-count'),t0=null,d=1400;if(matchMedia('(prefers-reduced-motion:reduce)').matches){e.textContent=n;return}
  function st(ts){if(!t0)t0=ts;var p=Math.min((ts-t0)/d,1),v=Math.round(n*(1-Math.pow(1-p,3)));e.textContent=v;if(p<1)requestAnimationFrame(st)}requestAnimationFrame(st)}
 if(cs.length){if('IntersectionObserver'in window){var io=new IntersectionObserver(function(en){en.forEach(function(x){if(x.isIntersecting){run(x.target);io.unobserve(x.target)}})},{threshold:.4});cs.forEach(function(e){e.textContent='0';io.observe(e)})}else{cs.forEach(function(e){e.textContent=e.getAttribute('data-count')})}}
 var bt=document.getElementById('back-top');
 if(bt){window.addEventListener('scroll',function(){bt.classList.toggle('show',window.scrollY>500)},{passive:true});
  bt.addEventListener('click',function(){window.scrollTo({top:0,behavior:'smooth'})});}
 document.querySelectorAll('.map-consent .btn-map').forEach(function(b){b.addEventListener('click',function(){
  var c=b.closest('.map-consent'),f=document.createElement('iframe');
  f.src=c.getAttribute('data-map');f.title=c.getAttribute('data-title')||'Карта';f.loading='lazy';f.setAttribute('referrerpolicy','no-referrer');f.setAttribute('allowfullscreen','');
  c.parentNode.replaceChild(f,c);});});
 var tg=document.querySelector('.menu-toggle'),nav=document.getElementById('main-nav');
 if(!tg||!nav)return;
 function setOpen(o){nav.classList.toggle('open',o);tg.setAttribute('aria-expanded',o?'true':'false');}
 tg.addEventListener('click',function(){setOpen(!nav.classList.contains('open'));});
 nav.addEventListener('click',function(e){
  if(window.innerWidth>1200)return;
  var ch=e.target.closest('.nav-chevron');
  if(ch){e.preventDefault();ch.closest('.nav-item').classList.toggle('open');return;}
  if(e.target.closest('.dropdown a'))setOpen(false);
 });
 document.addEventListener('keydown',function(e){if(e.key==='Escape')setOpen(false);});
 window.addEventListener('resize',function(){if(window.innerWidth>1200)setOpen(false);});
})();
