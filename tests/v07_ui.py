"""Refinement acceptance tests. Hosted mode mandatory in CI; isolated browser fallback locally."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import os,json
root=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM') or ('/usr/bin/chromium' if Path('/usr/bin/chromium').exists() else pw.chromium.executable_path),args=['--no-sandbox','--disable-dev-shm-usage'])
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root/'dist')));Thread(target=server.serve_forever,daemon=True).start();ctx=browser.new_context(viewport={'width':1500,'height':1000});page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept());hosted=False
 try:
  page.goto(f'http://127.0.0.1:{server.server_port}/',timeout=8000);page.wait_for_selector('.faction-card',timeout=8000);hosted=True
 except Exception as e:
  if os.environ.get('REQUIRE_HOSTED')=='1':raise
  print('Hosted navigation blocked; using isolated HTML:',str(e)[:150]);page.close();page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept());page.set_content((root/'Luminar.html').read_text());page.wait_for_selector('.faction-card')
 loc=page.locator
 def button(n):return page.get_by_role('button',name=n,exact=True)
 def tab(n):loc('#dialogBody').get_by_role('button',name=n,exact=True).click()
 def shot(n):
  path=root/'docs'/'v07-screenshots';path.mkdir(exist_ok=True);page.screenshot(path=str(path/(n+'.png')))
 assert '110' in loc('#factionOverview').inner_text() and '80' in loc('#factionOverview').inner_text();shot('dashboard');loc('#openLedger').click();loc('#ledgerFaction').select_option('covenant');assert 'Demo Covenant force' in loc('#ledgerRows').inner_text() and 'Demo Crown garrison' not in loc('#ledgerRows').inner_text();button('Close').click()
 loc('#military').click();tab('References');fixture={'baseitem':[{'name':'Greatsword','source':'XPHB','type':'M|XPHB','rarity':'none','dmg1':'2d6'},{'name':'Greatsword','source':'PHB','type':'M','rarity':'none'},{'name':'Plate Armor','source':'XPHB','type':'HA|XPHB','rarity':'none'}],'monster':[{'name':'Test aquatic creature','source':'Custom','speed':{'walk':10,'swim':40},'trait':[{'name':'Amphibious','entries':['Synthetic test trait.']}]}]};loc('#milRefFile').set_input_files({'name':'test.json','mimeType':'application/json','buffer':json.dumps(fixture).encode()});page.wait_for_function("document.getElementById('milRefList').innerText.includes('Greatsword')")
 loc('#refKind').select_option('creature');loc('#milSearch').fill('Test aquatic');loc('[data-ref-view]').click();assert 'Swim' in loc('#dialogBody').inner_text() and 'Amphibious' in loc('#dialogBody').inner_text();shot('creature');button('Back').click();tab('Kits');loc('[data-mil-edit="standard"]').click();loc('#kitCategory').select_option('Weapons');loc('#kitEdition').select_option('2024+');loc('#kitSearch').fill('Greatsword');assert loc('[data-kit-add]').count()==1;loc('[data-kit-add]').click();loc('#kitCategory').select_option('Armour');loc('#kitSearch').fill('Plate');loc('[data-kit-add]').click();assert 'Greatsword' in loc('#kitSelected').inner_text() and 'Plate Armor' in loc('#kitSelected').inner_text();shot('kit-editor');button('Save record').click();assert 'Greatsword' in loc('#dialogBody').inner_text();button('Close').click()
 loc('#pause').uncheck();loc('#duration').fill('1');loc('#preview').click();loc('#eventMode').select_option('detail');loc('#eventCategory').select_option('daily_balance');loc('#eventLocation').select_option('covenant_warcamp');assert loc('#events .event').count()==1;assert 'Other net' in loc('#events').inner_text();loc('#events').scroll_into_view_if_needed();loc('#events').screenshot(path=str(root/'docs'/'v07-screenshots'/'journal.png'));loc('#cancel').click();assert 'day 0' in loc('#clock').inner_text();loc('#milDemo').click();loc('#military').click();tab('References');loc('#milSearch').fill('Greatsword');assert 'Greatsword' in loc('#milRefList').inner_text();button('Close').click()
 loc('#intervention').click();loc('#preset').select_option('note');loc('#dialogBody').get_by_text('D&D references (optional)',exact=True).click();loc('#eventRefSearch').fill('Greatsword');loc('[data-attach-ref]').first.click();loc('#editReason').fill('Test reference attachment');button('Schedule').click();loc('#preview').click();loc('#eventLocation').select_option('all');loc('#eventCategory').select_option('world_event');assert 'Test reference attachment' in loc('#events').inner_text();assert 'Greatsword' in loc('#events').inner_text();loc('#cancel').click()
 if hosted:
  page.reload();page.wait_for_selector('.faction-card');loc('#military').click();tab('References');loc('#milSearch').fill('Greatsword');assert 'Greatsword' in loc('#milRefList').inner_text();button('Close').click();print('PASS: shared cache survives reload')
 assert not errors,errors
 print('PASS: faction ledger, rich references, filters, kit selection, saved kit, daily stock journal, discarded preview, shared references across new demo')
 browser.close();server.shutdown()
