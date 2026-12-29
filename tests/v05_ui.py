"""Browser workflow and screenshot evidence. Requires Playwright and Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import os,json
root=Path(__file__).resolve().parents[1]
shots=root/'docs'/'screenshots';shots.mkdir(parents=True,exist_ok=True)
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM') or ('/usr/bin/chromium' if Path('/usr/bin/chromium').exists() else pw.chromium.executable_path),args=['--no-sandbox','--disable-dev-shm-usage'])
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(root/'dist')))
    thread=Thread(target=server.serve_forever,daemon=True);thread.start();url=f'http://127.0.0.1:{server.server_port}/'
    ctx=browser.new_context(viewport={'width':1500,'height':1000},accept_downloads=True);page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
    hosted=False
    try:
        page.goto(url,wait_until='load',timeout=8000);page.wait_for_function("document.getElementById('banner').textContent.includes('DEMONSTRATION')",timeout=8000);hosted=True
    except Exception as e:
        if os.environ.get('REQUIRE_HOSTED')=='1':raise
        print('Hosted navigation blocked:',str(e)[:200]);page.close();page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept());page.set_content((root/'Luminar.html').read_text());page.wait_for_function("document.getElementById('banner').textContent.includes('DEMONSTRATION')")
    loc=page.locator
    def button(name):return page.get_by_role('button',name=name,exact=True)
    def snap(name,modal=True):
        if modal:loc('#dialog').screenshot(path=str(shots/f'{name}.png'))
        else:page.screenshot(path=str(shots/f'{name}.png'),full_page=False)
    def tab(name):loc("#dialogBody").get_by_role("button",name=name,exact=True).click()
    snap('01-dashboard',False);loc('#military').click();snap('02-overview');tab('Formations');loc('[data-mil-formation="crown_reserve"]').click();snap('03-composition');loc('[data-weight="scout"]').fill('2');loc('#milKit').select_option('light');button('Save composition').click();assert 'light' in loc('#dialogBody').inner_text();tab('Commanders');loc('[data-mil-edit="demo_commander"]').click();snap('04-commander');loc('#f_moraleBonus').fill('0.12');button('Save record').click();assert '0.12' in loc('#dialogBody').inner_text()
    tab('Objectives');snap('05-objectives');loc('[data-mil-edit="cov_siege"]').click();loc('#f_priority').fill('75');button('Save record').click();assert '75' in loc('#dialogBody').inner_text()
    tab('Recruitment policies');snap('06-policies');tab('Recruitment queue');button('+ Recruit / reinforce').click();loc('#f_targetId').select_option('crown_garrison');loc('#f_locationId').select_option('camp');loc('#f_count').fill('10');loc('#f_trainingDays').fill('2');snap('07-recruit');button('Schedule recruitment').click();assert 'training' in loc('#dialogBody').inner_text();tab('References');loc('#milRefFile').set_input_files({'name':'test-compendium.json','mimeType':'application/json','buffer':json.dumps({'monster':[{'name':'Custom test guard','source':'LocalTest','cr':'1/8'}],'spell':[{'name':'Custom spell','source':'LocalTest','level':1}]}).encode()});page.wait_for_function("document.getElementById('dialogBody').innerText.includes('Custom test guard')");snap('08-references');tab('Types');button('+ Add type').click();loc('#refPick').select_option(label='Custom test guard');assert loc('#f_name').input_value()=='Custom test guard';loc('#f_power').fill('1.2');button('Save record').click();assert 'Custom test guard' in loc('#dialogBody').inner_text();button('Close').click()
    loc('#pause').uncheck();loc('#duration').fill('2');loc('#preview').click();assert 'recruits graduated' in loc('#events').inner_text();snap('09-forecast',False);loc('#commit').click();loc('#duration').fill('5');loc('#preview').click();assert 'reinforcements joined' in loc('#events').inner_text();loc('#commit').click();loc('#military').click();tab('Recruitment queue');assert 'joined' in loc('#dialogBody').inner_text();snap('10-joined');button('Close').click();
    if hosted:
        page.wait_for_function("document.getElementById('branch').textContent.includes('IndexedDB')",timeout=5000)
        page.reload();page.wait_for_function("document.getElementById('clock').textContent.includes('day 7')",timeout=5000);print('PASS: IndexedDB reload preserved day 7')
        with page.expect_download() as info:loc('#export').click()
        downloaded=info.value;assert json.loads(Path(downloaded.path()).read_text())['branches']['main']['state']['day']==7;print('PASS: downloadable JSON backup')
        page.evaluate('navigator.serviceWorker.ready');page.reload();page.wait_for_function('!!navigator.serviceWorker.controller',timeout=5000);ctx.set_offline(True);page.reload();page.wait_for_function("document.getElementById('clock').textContent.includes('day 7')",timeout=5000);print('PASS: service worker offline reload and saved state');ctx.set_offline(False)
    assert not errors,errors
    print('PASS: military forms, commanders, objectives, policies, recruitment, references, forecast, commit, physical reinforcement and join')
    browser.close();server.shutdown()
