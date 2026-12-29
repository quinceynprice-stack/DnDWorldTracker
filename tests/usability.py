from pathlib import Path
from playwright.sync_api import sync_playwright
import json, tempfile
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
    ctx=browser.new_context(accept_downloads=True,viewport={'width':1600,'height':1000}); errors=[]
    ctx.route('http**/*',lambda route:route.abort());page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
    try:
        page.goto((root/'Luminar.html').as_uri(),wait_until='load',timeout=10000); mode='local file'
    except Exception:
        page.close();page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept());page.set_content((root/'Luminar.html').read_text());mode='isolated document'
    def button(name):return page.get_by_role('button',name=name,exact=True)
    def loc(sel):return page.locator(sel)
    def tab(name):loc('#tabs').get_by_role('button',name=name,exact=True).click()
    def save():button('Save changes').click();assert not loc('#dialog').is_visible(),loc('#status').inner_text()
    def reason(v='Test edit'):loc('#editReason').fill(v)
    def fresh():loc('#legacyDemo').click();assert 'day 0' in loc('#clock').inner_text()
    assert 'DEMONSTRATION' in loc('#banner').inner_text()
    # Site editor: ledger, numeric stock, validation in modal.
    loc('#editEntity').click();loc('#f_plague_ill').fill('7');assert '72' in loc('#populationTotal').inner_text();loc('#f_stock_food').fill('500');reason('Test site ledger');save();assert '72' in loc('#inspector').inner_text()
    loc('#editEntity').click();loc('#f_stock_food').fill('-1');reason();button('Save changes').click();assert loc('#dialogError').inner_text();button('Close').click();assert '500' in loc('#inspector').inner_text()
    # Formation edit, manual order, stock.
    tab('Formations');loc('#editEntity').click();loc('#f_fit').fill('55');loc('#f_order_type').select_option('hold');loc('#f_order_manual').select_option('true');reason();save();assert '55' in loc('#inspector').inner_text()
    # Route and convoy editor; rerouting planned shipment via route builder.
    tab('Routes');loc('#editEntity').click();loc('#f_risk').fill('.25');reason();save();assert '0.25' in loc('#inspector').inner_text()
    tab('Convoys');loc('#editEntity').click();loc('#f_destination').select_option('obelisk_town');button('Find open path').click();assert 'Connected route' in loc('#pathHint').inner_text();loc('#f_departDay').fill('2');reason();save();assert 'Demo obelisk town' in loc('#inspector').inner_text()
    tab('Obelisks');loc('#editEntity').click();loc('#f_status').select_option('damaged');reason();save();assert 'damaged' in loc('#inspector').inner_text()
    tab('Factions');loc('#editEntity').click();loc('#f_autonomous').select_option('false');reason();save()
    tab('Regions');loc('#editEntity').click();loc('#f_name').fill('Test region');reason();save();assert 'Test region' in loc('#inspector').inner_text()
    tab('Sites');loc('#add').click();loc('#f_name').fill('New test depot');loc('#f_type').select_option('depot');save();assert 'New test depot' in loc('#inspector').inner_text()
    loc('#partyNote').click();loc('#partyLoc').select_option('fort');loc('#partyActivity').fill('Resting');button('Save party position').click();assert 'Resting' in loc('#partySummary').inner_text();assert 'Party' in loc('#map').text_content()
    loc('#settings').click();button('Edit simulation rules').click();loc('#f_formationSpeed').fill('1.1');reason();button('Save rules').click();assert not loc('#dialog').is_visible()
    print('Structured forms: sites, ledger, invalid values, formations, routes, convoy path, obelisk, factions, regions, add site, party marker, rules: PASS')
    # Real workflow, compare with same seed, inspect evidence; use original and seed 2.
    for seed in [12018,2]:
        fresh()
        if seed==2:
            loc('#settings').click();button('World clock & seed').click();loc('#worldSeed').fill('2');reason('Test demo seed');button('Save clock / seed').click();assert 'seed 2' in loc('#branch').inner_text()
        tab('Convoys');loc('#quickEscort').click();assert loc('#mamount').input_value()=='100';loc('#mduration').fill('7');reason('Party escorted the relief convoy');button('Schedule').click();assert not loc('#dialog').is_visible(),loc('#status').inner_text()
        tab('Sites');loc('#entities').get_by_role('button',name='Demo plague settlement',exact=False).click();loc('#quickContain').click();
        if seed==12018:page.screenshot(path=str(root/'docs/intervention.png'),full_page=True)
        assert loc('#mtarget').input_value()=='village';assert loc('#mamount').input_value()=='50';loc('#mduration').fill('7');reason('Party contained the outbreak');button('Schedule').click();assert 'Party contained' in loc('#interventionSummary').inner_text();assert '0.5' in loc('#inspector').inner_text()
        loc('#pause').uncheck();loc('#duration').fill('7');loc('#preview').click();loc('#compareEffects').click();res=loc('#comparisonResult').inner_text();assert '168 hours' in res and 'exposure pressure' in res and '0.0% risk' in res,res
        row=loc('#comparisonResult tr').filter(has_text='Demo plague settlement · currently ill');assert '38' in row.inner_text() if seed==12018 else '36' in row.inner_text(),row.inner_text()
        delay=loc('#comparisonResult tr').filter(has_text='Demo scheduled relief shipment · random delays');print('seed',seed, 'comparison:',row.inner_text().replace('\n',' | '),delay.inner_text().replace('\n',' | '))
        if seed==2:assert '1' in delay.inner_text();page.screenshot(path=str(root/'docs/comparison.png'),full_page=True)
        button('Close').click();loc('#cancel').click();assert 'day 0' in loc('#clock').inner_text();loc('#preview').click();loc('#commit').click();assert 'day 7' in loc('#clock').inner_text()
    # Branch source selection, save portability.
    loc('#history').click();loc('#cp').select_option('0');loc('#newBranch').fill('test fork');button('Fork / restore checkpoint').click();assert 'day 0' in loc('#clock').inner_text()
    loc('#history').click();loc('#branchSelect').select_option('main');assert loc('#cp option').count()>1;loc('#newBranch').fill('from main');button('Fork / restore checkpoint').click();assert 'day 7' in loc('#clock').inner_text()
    if mode=='local file':
        with page.expect_download(timeout=10000) as dl:loc('#export').click()
        exported=json.loads(Path(dl.value.path()).read_text());assert exported['active']=='from main';page.reload();assert 'from main' in loc('#branch').inner_text();loc('#demo').click();loc('#file').set_input_files(str(dl.value.path()));page.wait_for_function("document.querySelector('#branch').textContent.includes('from main')")
        print('Local file launch, browser download, reload autosave, JSON re-import: PASS')
    else:print('Local file launch blocked; real storage/download not verified in this environment')
    loc('#skeleton').click();assert loc('#preview').is_disabled();tab('Sites');loc('#editEntity').click();reason('No numerical changes');save();assert loc('#preview').is_disabled();assert 'UNSET' in loc('#clock').inner_text()
    print('Skeleton remains blocked; compare/discard/commit/fork: PASS')
    assert not errors,errors
    print('All v0.2 browser checks passed in',mode)
    browser.close()
