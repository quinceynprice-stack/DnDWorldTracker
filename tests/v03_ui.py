from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
    ctx=browser.new_context(accept_downloads=True,viewport={'width':1550,'height':1000});ctx.route('**/*',lambda r:r.abort());page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
    page.set_content((root/'Luminar.html').read_text())
    loc=page.locator
    def button(name):return page.get_by_role('button',name=name,exact=True)
    def schedule():button('Schedule').click();assert not loc('#dialog').is_visible(),loc('#status').inner_text()
    def tab(name):loc('#tabs').get_by_role('button',name=name,exact=True).click()
    assert 'Balanced supply network' in loc('#banner').inner_text()
    loc('#partyNote').click();loc('#partyLoc').select_option('fort');loc('#partyActivity').fill('Escorting relief convoy');button('Save party position').click();assert loc('#map path[fill="#58b982"]').count()==1
    tab('Convoys');loc('#quickEscort').click();loc('#mduration').fill('7');loc('#editReason').fill('Party escorts relief');schedule()
    loc('#externalEvent').click();loc('#msource').select_option('npc');loc('#mactor').fill('Local healers');loc('#preset').select_option('pressure');loc('#mtarget').select_option('village');loc('#mduration').fill('7');loc('#editReason').fill('Local healers contain the outbreak');page.screenshot(path=str(root/'docs/v03-external-event.png'),full_page=True);schedule()
    loc('#externalEvent').click();loc('#msource').select_option('environment');loc('#mactor').fill('Storm');loc('#preset').select_option('importDisruption');loc('#mtarget').select_option('camp');loc('#mduration').fill('3');loc('#editReason').fill('Storm interrupts imports');schedule()
    loc('#externalEvent').click();loc('#msource').select_option('npc');loc('#mactor').fill('Local healers');loc('#preset').select_option('note');loc('#mtarget').select_option('village');loc('#editReason').fill('Healers establish a clinic');schedule()
    assert 'NPC / individual · Local healers' in loc('#interventionSummary').inner_text()
    loc('#pause').uncheck();loc('#duration').fill('7');loc('#preview').click();loc('#compareEffects').click();checks=loc('[data-compare]');assert checks.count()==3 and sum(checks.nth(i).is_checked() for i in range(checks.count()))==1;assert '168 hours' in loc('#comparisonResult').inner_text();assert 'Local healers' in loc('#dialogBody').inner_text();checks.nth(1).check();button('Compare').click();assert 'exposure pressure' in loc('#comparisonResult').inner_text();page.screenshot(path=str(root/'docs/v03-comparison.png'),full_page=True);button('Close').click();loc('#commit').click();assert 'day 7' in loc('#clock').inner_text();assert 'Local healers' in loc('#events').inner_text();assert 'Healers establish a clinic' in loc('#events').inner_text()
    loc('#economy').click();assert loc('[data-econ="imports.0.enabled"]').is_checked();loc('[data-econ="imports.0.enabled"]').uncheck();loc('[data-econ="treatmentFraction"]').fill('.3');page.screenshot(path=str(root/'docs/v03-supply-editor.png'),full_page=True);button('Save supply policies').click();assert not loc('#dialog').is_visible(),loc('#status').inner_text();loc('#economy').click();assert not loc('[data-econ="imports.0.enabled"]').is_checked();assert loc('[data-econ="treatmentFraction"]').input_value()=='0.3';loc('#addImport').click();assert loc('[data-econ="imports.2.enabled"]').count()==1;loc('[data-rem="imports.2"]').click();loc('#addLane').click();assert loc('[data-econ="lanes.3.enabled"]').count()==1;loc('[data-rem="lanes.3"]').click();button('Save supply policies').click();assert not loc('#dialog').is_visible(),loc('#status').inner_text()
    loc('#duration').fill('23');loc('#preview').click();assert '552 of 552' in loc('#forecast').inner_text();loc('#commit').click();assert 'day 30' in loc('#clock').inner_text();page.screenshot(path=str(root/'docs/v03-dashboard.png'),full_page=True)
    loc('#legacyDemo').click();assert 'Original / legacy' in loc('#banner').inner_text();loc('#demo').click();assert 'Balanced supply network' in loc('#banner').inner_text();loc('#skeleton').click();assert loc('#economy').is_disabled() and loc('#externalEvent').is_disabled()
    assert not errors,errors
    print('v0.3 UI: party green marker, NPC/environment/narrative events, party-only comparison and mixed comparison, commit, editable supply policies, add/remove policies, 30-day preview, legacy reset, skeleton protection: PASS (isolated Chromium, networking blocked)')
    browser.close()
