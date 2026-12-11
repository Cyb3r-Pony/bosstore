(function(){
 var sf=document.querySelector('.nav-search');
 if(sf){var inp=sf.querySelector('input'),box=sf.querySelector('.search-results'),root=sf.getAttribute('data-root')||'',EN=document.documentElement.lang==='en',data=null,loading=false,sel=-1;
  function norm(s){return (s||'').toLowerCase()}
  function load(cb){if(data)return cb();if(loading)return;loading=true;var s=document.createElement('script');s.src=(sf.getAttribute('data-assets')||root)+'assets/'+(EN?'search-en.js':'search.js');s.onload=function(){data=window.BOSS_SEARCH||[];cb()};s.onerror=function(){data=[];cb()};document.head.appendChild(s)}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  function render(){var q=norm(inp.value).trim();sel=-1;if(q.length<2){box.hidden=true;box.innerHTML='';return}
   var tk=q.split(/\s+/),res=[];for(var i=0;i<data.length&&res.length<8;i++){var d=data[i],h=norm(d[0]+' '+d[1]+' '+d[2]+' '+(d[4]||''));if(tk.every(function(w){return h.indexOf(w)>-1}))res.push(d)}
   box.innerHTML=res.length?res.map(function(d){return '<a href="'+root+d[3]+'">'+esc(d[0])+(d[1]?'<small>'+esc(d[1])+'</small>':'')+'</a>'}).join(''):'<div class="search-empty">'+(EN?'No products found.':'Няма намерени продукти.')+'</div>';box.hidden=false}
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
 var root_=document.documentElement,raf_;
 function sc(y){cancelAnimationFrame(raf_);var from=window.pageYOffset,d=y-from;if(Math.abs(d)<2)return;
  if(matchMedia('(prefers-reduced-motion:reduce)').matches){window.scrollTo(0,y);return}
  var dur=Math.min(900,Math.max(450,Math.abs(d)*.3)),t0=null;root_.style.scrollBehavior='auto';
  function off(){window.removeEventListener('wheel',stop);window.removeEventListener('touchstart',stop);root_.style.scrollBehavior=''}
  function stop(){cancelAnimationFrame(raf_);off()}
  window.addEventListener('wheel',stop,{passive:true});window.addEventListener('touchstart',stop,{passive:true});
  function step(ts){if(!t0)t0=ts;var p=Math.min((ts-t0)/dur,1),e=p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;window.scrollTo(0,from+d*e);if(p<1)raf_=requestAnimationFrame(step);else off()}
  raf_=requestAnimationFrame(step)}
 var bt=document.getElementById('back-top'),hd=document.getElementById('header'),tk_=false;
 function onScroll(){tk_=false;var y=window.pageYOffset;if(bt)bt.classList.toggle('show',y>400);if(hd)hd.classList.toggle('scrolled',y>8)}
 window.addEventListener('scroll',function(){if(!tk_){tk_=true;requestAnimationFrame(onScroll)}},{passive:true});onScroll();
 if(bt){var tt=0;
  bt.addEventListener('touchend',function(e){if(e.cancelable)e.preventDefault();tt=Date.now();sc(0)});
  bt.addEventListener('click',function(){if(Date.now()-tt<700)return;sc(0)})}
 function normp(p){return p.replace(/index\.html$/,'')}
 document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');
  if(!a||e.defaultPrevented||e.metaKey||e.ctrlKey||e.shiftKey||e.button>0||a.target==='_blank'||a.hasAttribute('download'))return;
  var u;try{u=new URL(a.href,location.href)}catch(x){return}
  if(u.origin!==location.origin||normp(u.pathname)!==normp(location.pathname))return;
  var nv=document.getElementById('main-nav');if(nv&&nv.contains(a)&&nv.classList.contains('open')){nv.classList.remove('open');var tb=document.querySelector('.menu-toggle');if(tb)tb.setAttribute('aria-expanded','false')}
  if(!u.hash||u.hash==='#'){e.preventDefault();sc(0);if(location.hash)history.replaceState(null,'',location.pathname+location.search);return}
  var el=document.getElementById(decodeURIComponent(u.hash.slice(1)));if(!el)return;
  e.preventDefault();sc(el.getBoundingClientRect().top+window.pageYOffset-(parseInt(getComputedStyle(el).scrollMarginTop)||0));history.pushState(null,'',u.hash)});
 if('IntersectionObserver'in window&&!matchMedia('(prefers-reduced-motion:reduce)').matches){
  var rv=[].slice.call(document.querySelectorAll('.cat-card,.pop-card,.why-card,.loc-card,.product-card,.section-hd')).filter(function(n){return n.getBoundingClientRect().top>window.innerHeight*.92});
  var ro=new IntersectionObserver(function(en){en.forEach(function(x){if(x.isIntersecting){var n=x.target;n.classList.add('in');ro.unobserve(n);setTimeout(function(){n.classList.remove('reveal','in');n.style.transitionDelay=''},950)}})},{rootMargin:'0px 0px -6% 0px'});
  rv.forEach(function(n,i){n.classList.add('reveal');n.style.transitionDelay=(i%4)*70+'ms';ro.observe(n)})}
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
 document.addEventListener('click',function(e){if(nav.classList.contains('open')&&!nav.contains(e.target)&&!tg.contains(e.target))setOpen(false)});
 window.addEventListener('resize',function(){if(window.innerWidth>1200)setOpen(false);});
 var hs=document.querySelectorAll('.hero-slide');
 if(hs.length>1){var cur=0,tm=null,rm=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  function show(n){hs[cur].classList.remove('is-on');cur=n%hs.length;hs[cur].classList.add('is-on')}
  function next(){var n=(cur+1)%hs.length;hs[n].classList.add('ld');setTimeout(function(){show(n)},60)}
  function start(){if(!tm&&!rm)tm=setInterval(next,6500)}
  function stop(){clearInterval(tm);tm=null}
  function init(){for(var i=1;i<hs.length;i++)hs[i].classList.add('ld');start()}
  if(document.readyState==='complete')setTimeout(init,800);else window.addEventListener('load',function(){setTimeout(init,800)});
  document.addEventListener('visibilitychange',function(){document.hidden?stop():start()});
 }
})();
