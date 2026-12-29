from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    ctx=browser.new_context(accept_downloads=True,viewport={'width':1600,'height':1000})
    ctx.route('**/*',lambda route: route.abort())
    page=ctx.new_page(); errors=[]; page.on('pageerror',lambda e:errors.append(str(e))); page.on('dialog',lambda d:d.accept())
    page.set_content((root/'Luminar.html').read_text());page.locator('#banner').wait_for(); assert 'DEMONSTRATION' in page.locator('#banner').inner_text()
    page.screenshot(path=str(root/'docs/dashboard.png'),full_page=True)
    page.locator('#stockEntity').click();page.locator('#amount').fill('100');page.locator('#editReason').fill('Test supply');page.get_by_role('button',name='Apply stock transaction').click();assert 'Test supply' in page.locator('#status').inner_text()
    page.locator('#tabs').get_by_role('button',name='Formations').click();page.locator('#orderEntity').click();page.locator('#otype').select_option('hold');page.locator('#editReason').fill('Test order');page.get_by_role('button',name='Save order').click()
    page.locator('#pause').uncheck();page.locator('#duration').fill('3');page.locator('#preview').click();assert '72 of 72' in page.locator('#forecast').inner_text();page.locator('#cancel').click();assert 'day 0' in page.locator('#clock').inner_text()
    page.locator('#intervention').click();page.locator('#preset').select_option('risk');page.locator('#editReason').fill('Party escorts relief');page.get_by_role('button',name='Schedule',exact=True).click();assert 'Party escorts relief' in page.locator('#status').inner_text()
    page.locator('#preview').click();page.screenshot(path=str(root/'docs/forecast.png'),full_page=True);page.locator('#commit').click();assert 'day 3' in page.locator('#clock').inner_text()
    page.locator('#history').click();page.locator('#cp').select_option('0');page.locator('#newBranch').fill('rollback');page.get_by_role('button',name='Fork / restore checkpoint').click();assert 'day 0' in page.locator('#clock').inner_text();assert 'rollback' in page.locator('#branch').inner_text()
    page.locator('#file').set_input_files(str(root/'data/demo-scenario.json'));assert 'day 0' in page.locator('#clock').inner_text()
    page.locator('#skeleton').click();assert page.locator('#preview').is_disabled();assert 'UNSET' in page.locator('#clock').inner_text()
    assert not errors,errors
    print('T21 PARTIAL: Chromium rendered bundled HTML in blank document with network blocked. Stock/order edits, preview/cancel, party modifier, commit, JSON fixture import, branch restoration, skeleton blocking; no uncaught page errors. Local file navigation, localStorage reload and browser download blocked/not exercised.')
    browser.close()
