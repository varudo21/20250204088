(function(){
  'use strict';
  var $=function(s,c){return (c||document).querySelector(s)},$$=function(s,c){return Array.prototype.slice.call((c||document).querySelectorAll(s))};
  var body=document.body,sb=$('#sidebar'),bd=$('#sidebarBackdrop'),tg=$('#sidebarToggle');
  try{if(localStorage.getItem('sbMini')==='1'&&window.innerWidth>=992)body.classList.add('sb-mini')}catch(e){}
  if(tg)tg.addEventListener('click',function(){
    if(window.innerWidth>=992){body.classList.toggle('sb-mini');try{localStorage.setItem('sbMini',body.classList.contains('sb-mini')?'1':'0')}catch(e){}}
    else{sb.classList.toggle('open');bd.classList.toggle('show')}
  });
  if(bd)bd.addEventListener('click',function(){sb.classList.remove('open');bd.classList.remove('show')});

  // Count-up ba numeru stat
  $$('[data-count]').forEach(function(el){
    var end=parseInt(el.dataset.count,10)||0,t0=performance.now(),dur=900;
    if(!end||matchMedia('(prefers-reduced-motion: reduce)').matches){el.textContent=end;return}
    (function step(t){var p=Math.min(1,(t-t0)/dur);el.textContent=Math.round(end*(1-Math.pow(1-p,3)));if(p<1)requestAnimationFrame(step)})(t0);
  });

  // Toast auto-taka
  $$('.toast-msg').forEach(function(t,i){setTimeout(function(){t.classList.add('out');setTimeout(function(){t.remove()},320)},4500+i*400)});

  // Pesquiza iha tabela (client-side)
  var q=$('#tableSearch');
  if(q)q.addEventListener('input',function(){
    var v=q.value.toLowerCase().trim();
    $$('tbody tr[data-row]').forEach(function(tr){tr.style.display=tr.textContent.toLowerCase().indexOf(v)>-1?'':'none'});
  });

  // Login: hatudu/subar password + loading
  var eye=$('#togglePw'),pw=$('#id_password');
  if(eye&&pw)eye.addEventListener('click',function(){var s=pw.type==='password';pw.type=s?'text':'password';eye.innerHTML='<i class="bi bi-eye'+(s?'-slash':'')+'"></i>'});
  var lf=$('#loginForm');
  if(lf)lf.addEventListener('submit',function(){var b=$('.btn-login',lf);b.classList.add('busy');b.setAttribute('aria-busy','true')});
})();
