"""Optional local browser smoke test with a mock WS backend; not a full HA test.
Run with: python tests/browser_smoke.py
Requires Playwright and Chromium (set CHROMIUM_PATH if necessary).
"""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
js = root / "custom_components/cycle_tracker/frontend/cycle-tracker-card.js"

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH") or ("/usr/bin/chromium" if Path("/usr/bin/chromium").is_file() else None), args=["--no-sandbox"])
    page = browser.new_page(viewport={"width":420,"height":920}, device_scale_factor=1)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("dialog", lambda dialog: dialog.accept())
    page.set_content("""<style>body{margin:0;padding:16px;background:#eff0f4;color:#252830;font-family:system-ui}ha-card{display:block;border-radius:16px;box-shadow:0 2px 9px #20252d19}cycle-tracker-card{max-width:480px;margin:auto}</style><cycle-tracker-card></cycle-tracker-card>""")
    page.add_script_tag(path=str(js))
    page.evaluate("""() => {
      const el=document.querySelector('cycle-tracker-card');
      const empty=()=>({periods:[],logs:{},settings:{cycle_length:28,period_length:5,automations:false,show_fertility:false}});
      const p=empty();p.periods=[{start:'2026-10-15',end:'2026-10-19'},{start:'2026-11-12',end:'2026-11-16'},{start:'2026-12-10',end:'2026-12-14'}];
      p.logs['2026-12-22']={flow:'none',mood:'good',pain:1,temperature:null,symptoms:['fatigue'],note:'Fictional demo'};
      p.settings.show_fertility=true;
      const records={a:{revision:1,profile:p},b:{revision:0,profile:empty()},c:{revision:0,profile:empty()}};
      const grants={a:[],b:[],c:[]};
      function result(u){
        const r=records[u], has=r.profile.periods.length>0;
        return structuredClone({...r,automation_id:'fictional',share_recipients:grants[u].map(id=>({id,name:'Fictional '+id})),shared_forecasts:Object.entries(grants).filter(([owner,recipients])=>recipients.includes(u)).map(([owner])=>({name:'Fictional '+owner,next_period:'2027-01-07',days_until_period:16})),summary:{today:'2026-12-22',cycle_day:has?13:null,cycle_length:28,period_length:5,
         sample_count:has?2:0,cycle_range:has?[28,28]:null,intervals:has?[28,28]:[],durations:has?[5,5,5]:[],
         irregular_estimate:false,next_period:has?'2027-01-07':null,next_period_end:has?'2027-01-11':null,
         days_until_period:has?16:null,ovulation_estimate:has&&r.profile.settings.show_fertility?'2026-12-24':null,
         fertile_start:has&&r.profile.settings.show_fertility?'2026-12-19':null,fertile_end:has&&r.profile.settings.show_fertility?'2026-12-25':null,status:has?'tracking':'no_data'}});
      }
      window.setUser=u=>{el.hass={language:'pl',user:{id:u},callWS:async msg=>{
        if(msg.type==='cycle_tracker/save'){if(msg.save_protocol!==1||typeof msg.reset_sharing!=='boolean')throw {code:'outdated_client'};if(msg.revision!==records[u].revision)throw {code:'conflict'};records[u]={revision:records[u].revision+1,profile:structuredClone(msg.profile)};}
        if(msg.type==='cycle_tracker/share'){
          if(msg.enabled)grants[u].push(msg.recipient_id);else grants[u]=grants[u].filter(id=>id!==msg.recipient_id);
        }
        return result(u);
      }}};
      el.setConfig({type:'custom:cycle-tracker-card'});window.setUser('a');window.records=records;window.grants=grants;
    }""")
    page.get_by_text("Dzień cyklu", exact=True).wait_for()
    hero = page.locator(".hero-info")
    assert hero.locator("strong").inner_text() == "16 dni"
    assert hero.locator(".muted").inner_text() == "7 sty 2027"
    page.evaluate("""() => {
      const card=document.querySelector('cycle-tracker-card');
      window.originalSummary=structuredClone(card.state.summary);
      Object.assign(card.state.summary,{status:'overdue',days_until_period:-3,next_period:'2026-12-19'});
      card.render();
    }""")
    assert hero.locator(".eyebrow").inner_text() == "Szacowane opóźnienie"
    assert hero.locator("strong").inner_text() == "3 dni"
    assert hero.locator(".muted").inner_text() == "Przewidywany termin: 19 gru 2026"
    page.evaluate("""() => {
      const card=document.querySelector('cycle-tracker-card');
      Object.assign(card.state.summary,{status:'period',days_until_period:-1});
      card.render();
    }""")
    assert hero.locator("strong").inner_text() == "Zapisana miesiączka"
    assert hero.locator(".muted").count() == 0
    page.evaluate("""() => {
      const card=document.querySelector('cycle-tracker-card');
      card.state.summary=window.originalSummary;
      card.render();
    }""")
    page.screenshot(path=str(root/"docs/preview-pl.png"), full_page=True)
    # Test journal update and escaped content.
    page.get_by_role("button", name="Otwórz dziennik").click()
    assert page.locator('input[name=weight]').count() == 0
    page.locator("textarea[name=note]").fill("<img src=x onerror=alert(1)>")
    page.locator("input[name=pain]").fill("4")
    page.get_by_role("button",name="Zapisz",exact=True).click()
    page.wait_for_function("window.records.a.profile.logs['2026-12-22'].pain===4")
    page.get_by_text("Zapisano",exact=True).wait_for()
    page.get_by_role("button", name="Otwórz dziennik").click()
    assert page.locator("textarea[name=note]").input_value()=="<img src=x onerror=alert(1)>"
    page.get_by_role("button",name="Anuluj",exact=True).click()
    # Optional weight: enable, save, hide, edit other fields, restore, clear.
    page.get_by_role("button", name="Ustawienia", exact=True).click()
    sensor_box = page.locator("input[name=countdown_sensor]")
    assert not sensor_box.is_checked()
    sensor_box.check()
    page.get_by_role("button", name="Zapisz ustawienia").click()
    page.wait_for_function("window.records.a.profile.settings.countdown_sensor === true")
    page.get_by_text("Cycle Tracker days until period fictiona", exact=True).wait_for()
    sensor_box.uncheck()
    page.get_by_role("button", name="Zapisz ustawienia").click()
    page.wait_for_function("window.records.a.profile.settings.countdown_sensor === false")
    page.locator("input[name=show_weight]").check()
    page.get_by_role("button", name="Zapisz ustawienia").click()
    page.wait_for_function("window.records.a.profile.settings.show_weight === true")
    page.get_by_role("button", name="Kalendarz", exact=True).click()
    page.get_by_role("button", name="Otwórz dziennik").click()
    page.locator("input[name=weight]").fill("64.25")
    page.get_by_role("button", name="Zapisz", exact=True).click()
    page.wait_for_function("window.records.a.profile.logs['2026-12-22'].weight_kg === 64.25")
    page.get_by_text("Waga: 64,25 kg", exact=False).wait_for()
    # Change display units, preserve an exact saved kg value, and save a new lb value.
    page.get_by_role("button", name="Ustawienia", exact=True).click()
    page.locator("select[name=weight_unit]").select_option("lb")
    page.get_by_role("button", name="Zapisz ustawienia").click()
    page.wait_for_function("window.records.a.profile.settings.weight_unit === 'lb'")
    page.get_by_role("button", name="Historia", exact=True).click()
    page.get_by_text("Waga: 141,65 lb", exact=False).wait_for()
    page.get_by_role("button", name="Kalendarz", exact=True).click()
    page.get_by_role("button", name="Otwórz dziennik").click()
    assert page.locator("input[name=weight]").input_value() == "141.65"
    page.locator("input[name=pain]").fill("2")
    page.get_by_role("button", name="Zapisz", exact=True).click()
    page.wait_for_function("window.records.a.profile.logs['2026-12-22'].pain === 2")
    assert page.evaluate("window.records.a.profile.logs['2026-12-22'].weight_kg") == 64.25
    page.get_by_role("button", name="Otwórz dziennik").click()
    page.locator("input[name=weight]").fill("145.25")
    page.get_by_role("button", name="Zapisz", exact=True).click()
    page.wait_for_function("Math.abs(window.records.a.profile.logs['2026-12-22'].weight_kg - 145.25 * 0.45359237) < 0.00001")
    page.get_by_text("Waga: 145,25 lb", exact=False).wait_for()
    page.get_by_role("button", name="Ustawienia", exact=True).click()
    page.locator("select[name=weight_unit]").select_option("kg")
    page.get_by_role("button", name="Zapisz ustawienia").click()
    page.wait_for_function("window.records.a.profile.settings.weight_unit === 'kg'")
    page.get_by_role("button", name="Kalendarz", exact=True).click()
    page.get_by_role("button", name="Otwórz dziennik").click()
    assert page.locator("input[name=weight]").input_value() == "65.88"
    page.locator("input[name=weight]").fill("64.25")
    page.get_by_role("button", name="Zapisz", exact=True).click()
    page.wait_for_function("window.records.a.profile.logs['2026-12-22'].weight_kg === 64.25")
    page.get_by_role("button", name="Ustawienia", exact=True).click()
    page.locator("input[name=show_weight]").uncheck()
    page.get_by_role("button", name="Zapisz ustawienia").click()
    page.wait_for_function("window.records.a.profile.settings.show_weight === false")
    page.get_by_role("button", name="Kalendarz", exact=True).click()
    page.get_by_role("button", name="Otwórz dziennik").click()
    assert page.locator("input[name=weight]").count() == 0
    assert page.get_by_text("Waga: 64,25 kg", exact=False).count() == 0
    page.locator("input[name=pain]").fill("3")
    page.get_by_role("button", name="Zapisz", exact=True).click()
    page.wait_for_function("window.records.a.profile.logs['2026-12-22'].pain === 3")
    assert page.evaluate("window.records.a.profile.logs['2026-12-22'].weight_kg") == 64.25
    page.get_by_role("button", name="Ustawienia", exact=True).click()
    page.locator("input[name=show_weight]").check()
    page.get_by_role("button", name="Zapisz ustawienia").click()
    page.wait_for_function("window.records.a.profile.settings.show_weight === true")
    page.get_by_role("button", name="Kalendarz", exact=True).click()
    page.get_by_role("button", name="Otwórz dziennik").click()
    assert page.locator("input[name=weight]").input_value() == "64.25"
    page.locator("input[name=weight]").fill("")
    page.get_by_role("button", name="Zapisz", exact=True).click()
    page.wait_for_function("window.records.a.profile.logs['2026-12-22'].weight_kg === null")
    # Independent Fahrenheit setting: round trip, edit without loss and clear.
    page.get_by_role("button", name="Otwórz dziennik").click()
    page.locator("input[name=temperature]").fill("36.57")
    page.get_by_role("button", name="Zapisz", exact=True).click()
    page.wait_for_function("window.records.a.profile.logs['2026-12-22'].temperature === 36.57")
    page.get_by_role("button", name="Ustawienia", exact=True).click()
    page.locator("select[name=temperature_unit]").select_option("f")
    assert page.locator("select[name=weight_unit]").input_value() == "kg"
    page.get_by_role("button", name="Zapisz ustawienia").click()
    page.wait_for_function("window.records.a.profile.settings.temperature_unit === 'f'")
    page.get_by_role("button", name="Kalendarz", exact=True).click()
    page.get_by_role("button", name="Otwórz dziennik").click()
    page.get_by_text("Temperatura (°F, opcjonalnie)", exact=True).wait_for()
    assert page.locator("input[name=temperature]").input_value() == "97.83"
    page.locator("textarea[name=note]").fill("Fictional test")
    page.get_by_role("button", name="Zapisz", exact=True).click()
    page.wait_for_function("window.records.a.profile.logs['2026-12-22'].note === 'Fictional test'")
    assert page.evaluate("window.records.a.profile.logs['2026-12-22'].temperature") == 36.57
    page.get_by_role("button", name="Otwórz dziennik").click()
    page.locator("input[name=temperature]").fill("98.17")
    page.get_by_role("button", name="Zapisz", exact=True).click()
    page.wait_for_function("Math.abs(window.records.a.profile.logs['2026-12-22'].temperature-(98.17-32)*5/9) < 0.0001")
    page.get_by_role("button", name="Ustawienia", exact=True).click()
    page.locator("select[name=temperature_unit]").select_option("c")
    page.get_by_role("button", name="Zapisz ustawienia").click()
    page.wait_for_function("window.records.a.profile.settings.temperature_unit === 'c'")
    page.get_by_role("button", name="Kalendarz", exact=True).click()
    page.get_by_role("button", name="Otwórz dziennik").click()
    assert page.locator("input[name=temperature]").input_value() == "36.76"
    page.locator("input[name=temperature]").fill("")
    page.get_by_role("button", name="Zapisz", exact=True).click()
    page.wait_for_function("window.records.a.profile.logs['2026-12-22'].temperature === null")
    # Month navigation, add a period, edit and delete.
    page.get_by_role("button", name="Poprzedni miesiąc").click()
    page.get_by_role("heading",name="listopad 2026").wait_for()
    page.get_by_role("button",name="Dzisiaj").click()
    page.get_by_role("button",name="Zapisz miesiączkę").click()
    page.locator("input[name=start]").fill("2026-12-21")
    page.locator("input[name=end]").fill("2026-12-22")
    page.get_by_role("button",name="Zapisz",exact=True).click()
    page.wait_for_function("window.records.a.profile.periods.length===4")
    page.get_by_role("button",name="Historia",exact=True).click()
    page.get_by_text("Zapisane miesiączki · 4").wait_for()
    page.get_by_role("button",name="Usuń",exact=True).first.click()
    page.wait_for_function("window.records.a.profile.periods.length===3")
    # Settings opt-in, export, and account change.
    page.get_by_role("button",name="Ustawienia",exact=True).click()
    page.locator("input[name=automations]").check()
    page.get_by_role("button",name="Zapisz ustawienia").click()
    page.wait_for_function("window.records.a.profile.settings.automations===true")
    with page.expect_download() as download:
        page.get_by_role("button",name="Eksport JSON").click()
    assert download.value.suggested_filename.startswith("cycle-tracker-private-")
    page.evaluate("window.setUser('b')")
    page.get_by_text("Zapisz miesiączkę, aby śledzić cykl",exact=True).first.wait_for()
    assert page.evaluate("Object.keys(window.records.b.profile.logs).length") == 0
    # Grant from the owner, check the normal and compact shared views, then revoke.
    page.evaluate("window.setUser('a')")
    page.get_by_role("button",name="Ustawienia",exact=True).click()
    page.locator("input[name=recipient]").fill("b")
    page.get_by_role("button",name="Udostępnij prognozę",exact=True).click()
    page.wait_for_function("window.grants.a.includes('b')")
    page.get_by_text("Fictional b",exact=True).wait_for()
    page.evaluate("window.setUser('b')")
    page.locator(".shared-forecast").wait_for()
    assert page.locator(".shared-forecast strong").inner_text() == "16 dni"
    assert page.locator(".shared-forecast").get_by_text("7 sty 2027").count()==1
    page.evaluate("document.querySelector('cycle-tracker-card').setConfig({type:'custom:cycle-tracker-card',view:'shared',title:'Cykl partnerki'})")
    assert page.get_by_role("heading",name="Cykl partnerki").count()==1
    assert page.locator(".shared-forecast strong").inner_text() == "16 dni"
    assert page.locator(".shared-forecast h3").count()==0
    assert page.get_by_text("Tylko odczyt",exact=False).count()==0
    assert page.get_by_role("button",name="Kopiuj identyfikator").count()==0
    gear=page.get_by_role("button",name="Ustawienia",exact=True)
    gear.click()
    assert gear.get_attribute("aria-expanded")=="true"
    assert page.get_by_text("Identyfikator Twojego konta HA",exact=False).count()==1
    assert page.locator("#shared-settings-panel .code").inner_text()=="b"
    assert page.get_by_role("button",name="Kopiuj identyfikator").count()==1
    gear.click()
    assert gear.get_attribute("aria-expanded")=="false"
    assert page.get_by_role("button",name="Kopiuj identyfikator").count()==0
    page.set_viewport_size({"width":320,"height":920})
    assert page.evaluate("document.querySelector('cycle-tracker-card').shadowRoot.querySelector('.shared-shell').scrollWidth <= document.querySelector('cycle-tracker-card').shadowRoot.querySelector('.shared-shell').clientWidth")
    page.set_viewport_size({"width":420,"height":920})
    gear.click()
    assert page.get_by_role("button",name="Otwórz dziennik").count()==0
    assert page.get_by_role("button",name="Zapisz miesiączkę").count()==0
    page.evaluate("window.setUser('c')")
    page.get_by_text("Żadna prognoza nie jest udostępniona temu kontu.").wait_for()
    assert page.get_by_role("button",name="Kopiuj identyfikator").count()==0
    assert page.locator(".shared-forecast").count()==0
    page.evaluate("""() => {document.querySelector('cycle-tracker-card').setConfig({type:'custom:cycle-tracker-card'});window.setUser('a');}""")
    page.get_by_role("button",name="Ustawienia",exact=True).click()
    page.get_by_role("button",name="Cofnij dostęp",exact=True).click()
    page.wait_for_function("window.grants.a.length===0")
    page.evaluate("window.setUser('b')")
    page.get_by_text("Zapisz miesiączkę, aby śledzić cykl",exact=True).first.wait_for()
    assert page.locator(".shared-forecast").count()==0
    assert errors == [], errors
    print("Browser smoke: countdown/delay, calendar, journal, optional weight, kg/lb and °C/°F conversion, period add/delete, settings, export, account switch passed.")
    browser.close()
