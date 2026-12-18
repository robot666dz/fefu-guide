"""Chromium regression checks for the admin notification popover layer."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
CHROMIUM = shutil.which("chromium") or shutil.which("chromium-browser")


def test_notification_panel_sits_over_toolbar_without_clipping(tmp_path):
    if not CHROMIUM:
        print("SKIP: Chromium binary not installed")
        return
    css_files = [
        "admin.css", "brand.css", "admin-theme.css", "fefu-bg.css",
        "visual-refresh.css", "admin-layout-fix.css", "admin-login-theme.css",
        "admin-overlays.css",
    ]
    css = "\n".join((ROOT / "static" / name).read_text(encoding="utf-8") for name in css_files)
    html = f"""<!doctype html><html lang="ru"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1"><style>{css}</style></head>
    <body class="admin-page"><div id="app"><header>
      <b>ДВФУ Гид</b><nav id="tabs"><button>Чаты</button><button>Очередь</button><button>Экран и QR</button><button>Ответы</button><button>Аналитика</button><button>База знаний</button><button>Журнал</button><button>Настройки</button></nav><div class="sp"></div>
      <button class="btn g" id="thm">Светлая</button><button class="btn g" id="bell" aria-expanded="false">🔔</button><button class="btn g" id="onb">Только бот</button><button class="btn g">Выйти</button>
    </header><main style="height:calc(100vh - 68px);background:var(--bg)"></main></div>
    <div id="panel" hidden><h3>Оповещения <span class="muted">непроверенные сообщения</span></h3><div class="empty">Нет тревожных сообщений</div></div>
    <script>
    const p=document.querySelector('#panel'), b=document.querySelector('#bell'), h=document.querySelector('#app>header');
    function positionPanel(){{const hr=h.getBoundingClientRect(),tr=b.getBoundingClientRect(),vw=Math.max(document.documentElement.clientWidth,window.innerWidth||0),vh=Math.max(document.documentElement.clientHeight,window.innerHeight||0),w=Math.min(440,Math.max(220,vw-24)),left=Math.max(12,Math.min(vw-w-12,tr.right-w)),top=Math.max(8,hr.bottom-8);p.style.left=Math.round(left)+'px';p.style.right='auto';p.style.top=Math.round(top)+'px';p.style.maxHeight=Math.max(120,vh-top-12)+'px'}}
    b.addEventListener('click',()=>{{p.hidden=false;b.setAttribute('aria-expanded','true');positionPanel()}});window.addEventListener('resize',positionPanel);h.addEventListener('scroll',positionPanel,{{passive:true}});
    </script></body></html>"""
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, executable_path=CHROMIUM, args=["--no-sandbox"])
        for width, height in [(1920, 900), (1366, 768), (900, 900), (390, 844)]:
            page = browser.new_page(viewport={"width": width, "height": height})
            page.set_content(html, wait_until="load")
            page.locator("#bell").click()
            page.wait_for_function("!document.querySelector('#panel').hidden")
            metrics = page.evaluate("""() => {
              const p=document.querySelector('#panel'),h=document.querySelector('#app>header'),b=document.querySelector('#bell'),title=p.querySelector('h3');
              const pr=p.getBoundingClientRect(),hr=h.getBoundingClientRect(),br=b.getBoundingClientRect(),tr=title.getBoundingClientRect();
              const pc=getComputedStyle(p),hc=getComputedStyle(h),hit=document.elementFromPoint(tr.left+Math.min(20,tr.width/2),tr.top+Math.min(8,tr.height/2));
              return {p:{left:pr.left,right:pr.right,top:pr.top,bottom:pr.bottom},h:{bottom:hr.bottom,z:hc.zIndex},b:{right:br.right},title:{top:tr.top,bottom:tr.bottom},pz:pc.zIndex,hit:!!hit&&(hit===p||p.contains(hit)),visible:!!(pr.width&&pr.height),gap:hr.bottom-pr.top,portal:p.parentElement===document.body};
            }""")
            assert metrics["visible"], (width, metrics)
            assert metrics["portal"], (width, metrics)
            assert metrics["hit"], (width, metrics)
            assert int(metrics["pz"]) > int(metrics["h"]["z"]), (width, metrics)
            assert 2 <= metrics["gap"] <= 12, (width, metrics)
            assert metrics["title"]["top"] >= metrics["h"]["bottom"] - 2, (width, metrics)
            assert metrics["p"]["right"] <= width - 10, (width, metrics)
            if width >= 480:
                assert abs(metrics["p"]["right"] - metrics["b"]["right"]) <= 14, (width, metrics)
            else:
                # On a narrow viewport the popover expands to the viewport edge
                # instead of being clipped to the trigger's right edge.
                assert metrics["p"]["left"] >= 8, (width, metrics)
            page.screenshot(path=str(tmp_path / f"panel-{width}.png"))
            page.close()
        browser.close()
