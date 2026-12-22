"""Capture the real Cycle Tracker card with fictional sample data.

Install playwright and pillow, then run: python docs/generate_screenshots.py
Use CHROMIUM_PATH to select a system Chromium/Chrome. Otherwise uses Playwright Chromium.
The images represent the card in a simulated HA theme, not a live HA profile.
"""
import importlib.util
import io
import os
from datetime import date
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
js = root / "custom_components/cycle_tracker/frontend/cycle-tracker-card.js"
spec = importlib.util.spec_from_file_location("cycle_model", root / "custom_components/cycle_tracker/model.py")
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)
today = date(2026, 9, 21)
profile = model.empty_profile()
profile["periods"] = [
    {"start": "2026-06-05", "end": "2026-06-09"},
    {"start": "2026-07-03", "end": "2026-07-06"},
    {"start": "2026-08-02", "end": "2026-08-06"},
    {"start": "2026-08-29", "end": "2026-09-02"},
]
profile["settings"]["show_fertility"] = True
profile["settings"]["show_weight"] = True
profile["logs"][today.isoformat()] = {
    "flow": "none", "mood": "good", "pain": 1, "temperature": 36.5, "weight_kg": 64.25,
    "symptoms": ["fatigue", "headache"], "note": "",
}
profile = model.validate_profile(profile, today)
state = {"profile": profile, "summary": model.summarize(profile, today),
         "revision": 0, "automation_id": "demo"}
out = root / "docs" / "screenshots"
out.mkdir(parents=True, exist_ok=True)
theme = """<style>
:root{color-scheme:dark;--primary-text-color:#e8e8e8;--secondary-text-color:#a6a6a6;
--card-background-color:#1c1c1c;--ha-card-background:#1c1c1c;--divider-color:#373737;
--error-color:#db6868;--ha-card-border-radius:16px;
--paper-font-body1_-_font-family:Roboto,Arial,sans-serif}
body{margin:0;padding:16px;background:#111;color:var(--primary-text-color);font-family:Roboto,Arial,sans-serif}
ha-card{display:block;border:1px solid #373737}
cycle-tracker-card{max-width:430px;margin:auto}
</style><cycle-tracker-card></cycle-tracker-card>"""
languages = [os.environ["SCREENSHOT_LANGUAGE"]] if os.getenv("SCREENSHOT_LANGUAGE") else ["en", "pl"]
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH") or None, args=["--no-sandbox"])
    for lang in languages:
        profile["settings"]["weight_unit"] = "lb" if lang == "en" else "kg"
        profile["settings"]["temperature_unit"] = "f" if lang == "en" else "c"
        page = browser.new_page(viewport={"width":462,"height":1200}, device_scale_factor=1.5, color_scheme="dark", locale=lang)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.set_content(theme)
        page.add_script_tag(path=str(js))
        page.evaluate("""({state,lang})=>{
          const el=document.querySelector('cycle-tracker-card');
          el.setConfig({type:'custom:cycle-tracker-card'});
          el.hass={language:lang,user:{id:'demo'},callWS:async()=>structuredClone(state)};
        }""", {"state":state,"lang":lang})
        card = page.locator("cycle-tracker-card")
        card.locator('[data-action="day"]').first.wait_for()
        def capture(name, locator):
            png = locator.screenshot(animations="disabled")
            target = out / f"{name}-{lang}.webp"
            Image.open(io.BytesIO(png)).save(target, "WEBP", quality=94, method=6)
            print(f"Captured {target.name}, {target.stat().st_size} bytes", flush=True)
        capture("calendar", card)
        card.locator('[data-tab="history"]').click()
        card.locator(".chart time").first.wait_for()
        capture("history", card)
        card.locator('[data-tab="calendar"]').click()
        card.locator('[data-action="journal"]').click()
        form = card.locator("#journal-form")
        form.wait_for()
        capture("journal", card.locator(".section:has(#journal-form)"))
        card.locator('[data-tab="settings"]').click()
        capture("settings", card.locator("#settings-form"))
        # A separate, fictional recipient account receives only the forecast.
        recipient_profile = model.empty_profile()
        recipient_state = {
            "profile": recipient_profile, "summary": model.summarize(recipient_profile, today),
            "revision": 0, "automation_id": "demo-recipient", "share_recipients": [],
            "shared_forecasts": [{
                "name": "Fictional partner",
                "next_period": state["summary"]["next_period"],
                "days_until_period": state["summary"]["days_until_period"],
            }],
        }
        page.evaluate("""({state,lang})=>{
          const el=document.querySelector('cycle-tracker-card');
          el.setConfig({type:'custom:cycle-tracker-card',view:'shared',
                        title:lang==='pl'?'Cykl partnerki':"Partner’s cycle"});
          el.hass={language:lang,user:{id:'demo-recipient'},callWS:async()=>structuredClone(state)};
        }""", {"state": recipient_state, "lang": lang})
        card.locator(".shared-forecast strong").wait_for()
        assert card.locator("[data-action='share-copy']").count() == 0
        capture("shared", card)
        assert not errors, errors
        page.close()
    browser.close()

