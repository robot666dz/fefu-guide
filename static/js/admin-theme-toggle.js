(function(){var b=document.getElementById("thm"),r=document.documentElement;
function paint(){var d=r.dataset.theme==="dark";b.textContent=d?"☀ Светлая":"☾ Тёмная";b.setAttribute("aria-label",d?"Включить светлую тему":"Включить тёмную тему")}
b.onclick=function(){r.dataset.theme=r.dataset.theme==="dark"?"light":"dark";try{localStorage.admTheme=r.dataset.theme}catch(e){}paint()};paint()})();
