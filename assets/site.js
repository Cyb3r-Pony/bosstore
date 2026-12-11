(function(){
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
  if(window.innerWidth>1024)return;
  var ch=e.target.closest('.nav-chevron');
  if(ch){e.preventDefault();ch.closest('.nav-item').classList.toggle('open');return;}
  if(e.target.closest('.dropdown a'))setOpen(false);
 });
 document.addEventListener('keydown',function(e){if(e.key==='Escape')setOpen(false);});
 window.addEventListener('resize',function(){if(window.innerWidth>1024)setOpen(false);});
})();
