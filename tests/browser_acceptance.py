"""Optional: python tests/browser_acceptance.py. Requires Playwright + Chromium.
Uses a temporary synthetic database. Never edits personal learning records.
"""
import sys,threading,tempfile,json,os,shutil
from pathlib import Path
from http.server import ThreadingHTTPServer
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'));sys.path.insert(0,str(ROOT/'dashboard'))
from server import handler
from storage import Store
from demo import seed
from playwright.sync_api import sync_playwright

def main():
    with tempfile.TemporaryDirectory() as d:
        db=Path(d)/'demo.db';store=Store(db);seed(store)
        server=ThreadingHTTPServer(('127.0.0.1',0),handler(db));thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            with sync_playwright() as p:
                executable=os.environ.get('ALS_CHROMIUM') or shutil.which('chromium')
                browser=p.chromium.launch(headless=True,**({'executable_path':executable} if executable else {}))
                page=browser.new_page(viewport={'width':1500,'height':1100});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(f'http://127.0.0.1:{server.server_port}');page.wait_for_selector('.cards')
                page.screenshot(path=str(ROOT/'assets/dashboard-overview.png'),full_page=True)
                for tab in ['知识图谱','自适应路径','学习诊断','测评记录','复习中心','学习档案']:
                    page.get_by_role('button',name=tab,exact=True).click();assert page.locator('#view .panel').count()
                page.get_by_role('button',name='知识图谱',exact=True).click()
                assert page.locator('svg.graph line').count()==3
                transform=page.locator('svg.graph > g').get_attribute('transform')
                page.get_by_role('button',name='＋',exact=True).click()
                assert page.locator('svg.graph > g').get_attribute('transform')!=transform
                page.locator('svg .node').first.click();page.get_by_role('button',name='设为学习目标').click()
                page.wait_for_function("document.querySelector('#target').value==='arithmetic'")
                page.locator('#minutes').fill('5');page.locator('#minutes').dispatch_event('change')
                page.get_by_role('button',name='自适应路径',exact=True).click();page.wait_for_function("document.querySelector('#view').textContent.includes('5/5')")
                # Skill-equivalent persistence -> auto-refresh without clicking refresh.
                store.record('demo-beginner','determinants','arithmetic',1,question='Live linked assessment: 2*5-3?',answer='7',feedback='合成联动测试：计算正确',kind='calculation')
                page.get_by_role('button',name='测评记录',exact=True).click()
                page.wait_for_function("document.querySelector('#view').textContent.includes('Live linked assessment')",timeout=12000)
                page.locator('#course').fill('quantum-v1');page.locator('#learner').fill('demo-qm-advanced');page.locator('#minutes').fill('90');page.locator('#course').dispatch_event('change')
                page.wait_for_function("document.querySelector('#target').options.length===8")
                page.locator('#target').select_option('stationary');page.get_by_role('button',name='知识图谱',exact=True).click()
                page.wait_for_function("document.querySelectorAll('svg .node').length===7")
                assert page.locator('svg.graph line').count()==8
                page.screenshot(path=str(ROOT/'assets/dashboard-quantum-graph.png'),full_page=True)
                page.get_by_role('button',name='自适应路径',exact=True).click()
                page.wait_for_function("document.querySelector('#view').textContent.includes('波函数与概率')")
                page.screenshot(path=str(ROOT/'assets/dashboard-path.png'),full_page=True)
                page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
                assert not errors,errors
                (ROOT/'docs/browser-report.txt').write_text('PASS: seven views; SVG edges/nodes; zoom; node goal selection; 5-minute budget; automatic SQLite assessment refresh; quantum advanced path; mobile 390px without horizontal overflow; no pageerror events.\nScreenshots use freshly executed synthetic Demo evidence, NOT human learning data.\n',encoding='utf-8')
                browser.close()
        finally:store.close();server.shutdown();server.server_close();thread.join()
if __name__=='__main__':main()
