import os, subprocess, sys, time, shutil, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ROOT = Path(tempfile.mkdtemp(prefix="fefu-summary-ui-"))
shutil.copytree(PROJECT_ROOT, ROOT, dirs_exist_ok=True,
                ignore=shutil.ignore_patterns(".env", ".pytest_cache", "__pycache__", "*.pyc", "data.db*", "playwright-report", "test-results"))
PORT = 8187
BASE = f'http://127.0.0.1:{PORT}'
DB = '/tmp/fefu-v1011-summary-smoke.db'
for suffix in ('', '-wal', '-shm'):
    try: os.remove(DB + suffix)
    except FileNotFoundError: pass
ADMIN='v1011-smoke-admin-token-32-characters-minimum'
no_proxy=",".join(x for x in (os.environ.get("NO_PROXY", ""), os.environ.get("no_proxy", ""), "127.0.0.1", "localhost") if x)
env=dict(os.environ, DB_FILE=DB, ADMIN_TOKEN=ADMIN, GROQ_API_KEY='', TELEGRAM_BOT_TOKEN='', QUEUE_SECRET='smoke-secret', TZ_NAME='Asia/Vladivostok', WORK_HOURS='00:00-23:59', NO_PROXY=no_proxy, no_proxy=no_proxy)
os.chdir(ROOT); sys.path.insert(0,str(ROOT)); os.environ.update(env)
import app
async def test_admin_summary_ru(text, fallback=''):
    return 'Студент сообщает об угрозе и просит о помощи.'
app.A.admin_summary_ru = test_admin_summary_ru
cid=app.A.get_conv('web','summary-smoke',name='Summary smoke chat')
m1=app.A.add_msg(cid,'user','Hello, I have a general question',level='normal',auto_level='normal',reason='',summary='General student question')
m2=app.A.add_msg(cid,'user','I was threatened and need help',level='danger',auto_level='danger',reason='violence',summary='Student reports a threat and asks for help')
cid2=app.A.get_conv('telegram','summary-smoke-2',name='Second summary chat')
app.A.add_msg(cid2,'user','Please help me with dormitory information',level='normal',auto_level='normal',reason='',summary='Student asks about dormitory information')
proc=subprocess.Popen([sys.executable,'-m','uvicorn','app:app','--host','127.0.0.1','--port',str(PORT),'--log-level','warning'],cwd=ROOT,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
    for _ in range(100):
        try:
            import urllib.request
            urllib.request.urlopen(BASE+'/admin',timeout=1); break
        except Exception: time.sleep(.2)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True, executable_path=shutil.which("chromium") or shutil.which("chromium-browser"), args=["--no-sandbox"])
        page=browser.new_page(viewport={'width':1400,'height':900})
        errs=[]; page.on('pageerror',lambda e: errs.append(str(e)))
        page.goto(BASE+'/admin',wait_until='domcontentloaded',timeout=15000)
        page.fill('#pw',ADMIN); page.click('#lbtn'); page.wait_for_selector('#app:not([hidden])',timeout=10000)
        page.wait_for_timeout(600)
        page.locator('#clist .ci').filter(has_text='Summary smoke chat').click()
        page.wait_for_selector('#ab .chat-summary-card',timeout=5000)
        assert page.locator('#ab .chat-summary-card').count()==1
        assert page.locator('#ab .chat-summary-name').inner_text() == 'Summary smoke chat'
        assert 'Студент сообщает об угрозе' in page.locator('#ab .chat-summary-brief').inner_text()
        ab = page.locator('#ab').bounding_box(); log = page.locator('#log').bounding_box()
        assert ab and log and ab['height'] >= 80 and abs((ab['y'] + ab['height']) - log['y']) < 4
        brief_box = page.locator('#ab .chat-summary-brief').bounding_box()
        actions_box = page.locator('#ab .chat-summary-actions').bounding_box()
        assert brief_box and actions_box and brief_box['y'] + brief_box['height'] <= actions_box['y'] + 2
        # Switching chats must replace the information in the header.
        page.locator('#clist .ci').filter(has_text='Second summary chat').click()
        page.wait_for_function("document.querySelector('#ab .chat-summary-name')?.textContent === 'Second summary chat'")
        assert page.locator('#ab .chat-summary-card').get_attribute('data-chat-id') == str(cid2)
        page.locator('#clist .ci').filter(has_text='Summary smoke chat').click()
        page.wait_for_function("document.querySelector('#ab .chat-summary-name')?.textContent === 'Summary smoke chat'")
        assert page.locator('#log .alert-toolbar').count()==0
        assert page.locator('#log .m.user.lv.danger').count()==1
        assert page.locator('#ab #summaryLevel').input_value()=='danger'
        # Clicking a different message must not change the conversation header summary or level.
        before_summary = page.locator('#ab .chat-summary-brief span').inner_text()
        before_level = page.locator('#ab #summaryLevel').input_value()
        page.locator(f'#log .m.user[data-mid="{m1}"]').click()
        assert page.locator('#ab .chat-summary-brief span').inner_text() == before_summary
        assert page.locator('#ab #summaryLevel').input_value() == before_level
        page.screenshot(path='/mnt/data/FEFU-v10.11-chat-header-smoke.png')
        page.locator('#ab #summaryLevel').select_option('hard')
        page.wait_for_timeout(400)
        assert page.locator('#log .m.user.lv.hard').count()==1
        page.locator('#ab #summaryLevel').select_option('normal')
        page.wait_for_timeout(400)
        assert page.locator('#log .m.user.lv.hard').count()==0
        assert not errs, errs
        print('PASS: header appears on left-chat selection, switches with the chat, ignores message clicks, and controls update the chat control target')
        browser.close()
finally:
    proc.terminate()
    try: proc.wait(timeout=5)
    except subprocess.TimeoutExpired: proc.kill()
    shutil.rmtree(ROOT, ignore_errors=True)
