from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
    ctx=browser.new_context(viewport={'width':1550,'height':1000});ctx.route('**/*',lambda r:r.abort());page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
    page.set_content((root/'Luminar.html').read_text());loc=page.locator
    def button(name):return page.get_by_role('button',name=name,exact=True)
    def schedule():button('Schedule').click();assert not loc('#dialog').is_visible(),loc('#status').inner_text()
    for t in ['warcamp','fort','town','village']:assert loc(f'[data-site-icon="{t}"]').count()>0,t
    assert loc('[data-obelisk-icon="active"]').count()==1
    loc('#partyNote').click();loc('#partyLoc').select_option('camp');button('Save party position').click()
    loc('#tabs').get_by_role('button',name='Convoys',exact=True).click();loc('#quickEscort').click();assert loc('#trackEscort').is_checked();loc('#mduration').fill('7');loc('#editReason').fill('Party escorts relief');schedule()
    loc('#externalEvent').click();loc('#msource').select_option('npc');loc('#mactor').fill('Local healers');loc('#preset').select_option('pressure');loc('#mtarget').select_option('village');loc('#editReason').fill('Local healers contain outbreak');schedule()
    loc('#pause').uncheck();loc('#duration').fill('1');loc('#preview').click();assert 'Destination:' in loc('#partySummary').inner_text() and 'road days' in loc('#partySummary').inner_text();assert loc('#map path[fill="#58b982"]').count()==1;page.screenshot(path=str(root/'docs/v04-party-travel.png'),full_page=True)
    loc('#compareEffects').click();assert loc('label.party-source [data-compare]').is_checked();assert not loc('label.external-source [data-compare]').is_checked();assert loc('label.party-source').evaluate('(el)=>getComputedStyle(el).color')!=loc('label.external-source').evaluate('(el)=>getComputedStyle(el).color');page.screenshot(path=str(root/'docs/v04-compare.png'),full_page=True);button('Close').click();loc('#commit').click();loc('#preview').click();loc('#commit').click();assert 'Demo southern fort' in loc('#partySummary').inner_text() and 'Escort completed' in loc('#partySummary').inner_text()
    loc('#partyNote').click();loc('#partyLoc').select_option('fort');loc('#partyDestination').select_option('camp');loc('#partySpeed').fill('1');button('Save party position').click();loc('#duration').fill('2');loc('#preview').click();assert 'Southern Warcamp' in loc('#partySummary').inner_text();loc('#cancel').click();assert 'Destination: Southern Warcamp' in loc('#partySummary').inner_text()
    loc('#strategy').click();assert loc('#f_enabled').input_value()=='true';loc('#f_assaultRatio').fill('1.7');page.screenshot(path=str(root/'docs/v04-strategy-editor.png'),full_page=True);button('Save strategy').click();assert not loc('#dialog').is_visible(),loc('#status').inner_text();loc('#strategy').click();assert loc('#f_assaultRatio').input_value()=='1.7';button('Close').click()
    loc('#demo').click();loc('#duration').fill('3');loc('#preview').click();assert 'siege aborted' in loc('#events').inner_text();page.screenshot(path=str(root/'docs/v04-siege.png'),full_page=True);loc('#commit').click();loc('#duration').fill('1');loc('#preview').click();assert 'marching' in loc('#events').inner_text() or 'retreat' in loc('#events').inner_text();loc('#cancel').click();assert not errors,errors
    print('PASS: site icons, tracked convoy movement, source colors, independent NPC effect, commit, explicit travel, discard, strategy editor, siege planning and withdrawal (isolated offline Chromium)')
    browser.close()
