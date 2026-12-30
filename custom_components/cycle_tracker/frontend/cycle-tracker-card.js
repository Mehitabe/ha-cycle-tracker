/* Cycle Tracker — original, dependency-free Lovelace card (MIT). */
(() => {
  const SAVE_PROTOCOL = 1; // Keep in sync with the server save contract.
  const EN = {
    title:'Cycle Tracker', subtitle:'Your cycle, your space', calendar:'Calendar', history:'History', settings:'Settings',
    day:'Cycle day', until:'Next period', cycle:'Typical cycle', duration:'Typical period', days:'days', one_day:'day', delay:'Estimated delay', estimated_date:'Estimated date',
    today:'Today', period:'Period', predicted:'Estimated period', fertile:'Estimated fertile window', logged:'Journal entry',
    no_data:'Log a period to see your cycle', 
    due:'Estimated period due today', next:'Estimated next period', period_now:'Period recorded', started:'Recorded period',
    no_history:'No periods yet', history_hint:'Add past periods to improve the estimate. Record the start and last day, inclusive.',
    add_period:'Log period', edit_period:'Edit period', start:'First day', end:'Last day', ongoing:'Still ongoing', save:'Save',
    cancel:'Cancel', remove:'Delete', remove_period:'Delete this period?', remove_log:'Delete this journal entry?',
    end_period:'End period', end_today:'Mark today as the last day?', journal:'Daily journal', flow:'Bleeding', mood:'Mood',
    pain:'Pain (0–10)', temperature:'Temperature (°C, optional)', temperature_f:'Temperature (°F, optional)', temperature_unit:'Temperature unit', c:'Celsius (°C)', f:'Fahrenheit (°F)', weight:'Weight', weight_input:'Weight (kg, optional)', weight_input_lb:'Weight (lb, optional)', weight_unit:'Weight unit', kg:'Kilograms (kg)', lb:'Pounds (lb, US)', note:'Notes (optional)', symptoms:'Symptoms',
    none:'Not recorded', spotting:'Spotting', light:'Light', medium:'Medium', heavy:'Heavy', good:'Good', calm:'Calm',
    low:'Low', irritable:'Irritable', anxious:'Anxious', cramps:'Cramps', headache:'Headache', bloating:'Bloating',
    fatigue:'Fatigue', acne:'Acne', breast_tenderness:'Breast tenderness', backache:'Backache', nausea:'Nausea',
    future:'You can only log today or earlier.', warning:'Calendar estimates only. Do not use for contraception or to confirm ovulation.',
    fallback:'Using your initial settings until more history is logged.', based:'Complete intervals used:', variable:'Recent intervals vary; the estimate may be unreliable.',
    late:'No new period has been recorded. Update your history to refresh the estimate.',
    privacy:'Private profile', privacy_text:'Only your signed-in HA account can access this profile through the card. Server administrators, backups and shared logins can still expose data.',
    default_cycle:'Initial cycle length (days)', default_period:'Initial period length (days)', fertility_setting:'Show estimated fertile window', weight_setting:'Show weight in the journal', weight_hint:'Turning this off hides weight but keeps previous measurements in your profile and JSON exports. Weight does not affect estimates.',
    automation_setting:'Share days until period with Home Assistant automations', automation_warning:'Optional event data can be seen by HA users, automations, logs and backups. Leave off for maximum privacy.',
    sensor_setting:'Create a countdown sensor in Home Assistant', sensor_warning:'All HA users and automations may see this sensor. History, logs and backups may retain values after you switch it off.', sensor_confirm:'Create a globally visible countdown sensor? Other HA users may see this sensitive data, including its history.', sensor_find:'Find this sensor in Settings → Devices & services → Entities:', sensor_reload:'Reload the card if the entity ID is not shown yet.', sensor_id:'Sensor entity ID',
    automation_id:'Automation profile ID', save_settings:'Save settings', data:'Your data', export:'Export JSON', import:'Import JSON',
    share_title:'Share forecast with another HA user', share_received:'Shared forecasts', share_compact_title:'Period forecast', share_empty:'No forecasts shared with this account.', share_unavailable:'Forecast unavailable',
    share_hint:'Only the estimated date and countdown are shared with selected HA accounts. Journal, history, weight and other details stay private.',
    share_code:'Your HA account ID', share_copy:'Copy ID', share_copied:'Account ID copied', share_copy_failed:'Select and copy the ID manually.', share_code_hint:'Give this ID only to the person who wants to share their forecast with you. It is not a password.',
    share_target:'Recipient account ID', share_grant:'Share forecast', share_revoke:'Revoke access', share_none:'Not shared with any accounts.', share_unknown:'HA user',
    share_confirm:'Share your forecast with the account that supplied this ID? The recipient can retain information already seen.',
    share_revoke_confirm:'Revoke this account’s access to your forecast?', share_no_period:'Log a period before sharing.', invalid_recipient:'Check the recipient account ID.', share_limit:'Maximum 20 recipients.',
    import_confirm:'Replace all your periods, journal entries and settings? Automation, sensor and account sharing will be turned off.',
    erase:'Erase profile', erase_confirm:'Permanently erase this account’s cycle data and settings and revoke sharing? Existing backups may retain them.',
    loading:'Loading your private profile…', retry:'Reload', error:'Cycle Tracker could not load. Check that the integration is configured.',
    save_error:'Unable to save. Check the fields and try again.', conflict:'Your profile changed elsewhere. Reload before saving again.', outdated_client:'This card is out of date. Your changes were not saved. Reload the dashboard page and try again.',
    overlapping_periods:'Periods cannot overlap. End an ongoing period before logging another.', invalid_period:'Check start and end dates (not in the future).',
    invalid_date:'Enter a valid date.', invalid_settings:'Check the numeric settings.', invalid_log:'Check the journal fields.',
    copied:'Saved', import_error:'Invalid Cycle Tracker export file.', periods:'Recorded periods', journal_days:'Journal days', no_end:'Ongoing',
    range:'Recent cycle range', history_stats:'Cycle history', interval:'Cycle length', cycle_start:'Cycle start', refresh:'Refresh', private_off:'Private by default', sharing:'Automation sharing on',
    day_details:'Day details', previous:'Previous month', next_month:'Next month', period_on_day:'Period on this day', no_period_on_day:'No recorded period',
    open_journal:'Open journal', close:'Close', empty_note:'How are you feeling?', edit:'Edit', date:'Date', days_short:'d',
    confirm_automation:'Share cycle countdown with Home Assistant? Other HA users and automations may see it.',
    invalid_temperature:'Check the temperature (30–45 °C or 86–113 °F).', symptom_count:'Logged symptoms', ovulation:'Estimated ovulation', no_fertility:'Fertility estimate unavailable: more history or steadier intervals needed', optional:'optional',
  };
  const PL = {
    title:'Mój cykl', subtitle:'Twój cykl, Twoja przestrzeń', calendar:'Kalendarz', history:'Historia', settings:'Ustawienia',
    day:'Dzień cyklu', until:'Do miesiączki', cycle:'Typowy cykl', duration:'Typowa miesiączka', days:'dni', one_day:'dzień', delay:'Szacowane opóźnienie', estimated_date:'Przewidywany termin',
    today:'Dzisiaj', period:'Miesiączka', predicted:'Prognoza miesiączki', fertile:'Szacowane dni płodne', logged:'Wpis w dzienniku',
    no_data:'Zapisz miesiączkę, aby śledzić cykl', 
    due:'Przewidywana miesiączka dzisiaj', next:'Przewidywana miesiączka', period_now:'Zapisana miesiączka', started:'Zapisana miesiączka',
    no_history:'Nie ma jeszcze miesiączek', history_hint:'Dodaj wcześniejsze miesiączki, aby poprawić prognozę. Zapisz pierwszy i ostatni dzień krwawienia.',
    add_period:'Zapisz miesiączkę', edit_period:'Edytuj miesiączkę', start:'Pierwszy dzień', end:'Ostatni dzień', ongoing:'Jeszcze trwa', save:'Zapisz',
    cancel:'Anuluj', remove:'Usuń', remove_period:'Usunąć tę miesiączkę?', remove_log:'Usunąć ten wpis?',
    end_period:'Zakończ miesiączkę', end_today:'Oznaczyć dzisiaj jako ostatni dzień?', journal:'Dziennik dnia', flow:'Krwawienie', mood:'Nastrój',
    pain:'Ból (0–10)', temperature:'Temperatura (°C, opcjonalnie)', temperature_f:'Temperatura (°F, opcjonalnie)', temperature_unit:'Jednostka temperatury', c:'Celsjusz (°C)', f:'Fahrenheit (°F)', weight:'Waga', weight_input:'Waga (kg, opcjonalnie)', weight_input_lb:'Waga (lb, opcjonalnie)', weight_unit:'Jednostka wagi', kg:'Kilogramy (kg)', lb:'Funty (lb, USA)', note:'Notatki (opcjonalnie)', symptoms:'Objawy',
    none:'Nie zapisano', spotting:'Plamienie', light:'Skąpe', medium:'Umiarkowane', heavy:'Obfite', good:'Dobry', calm:'Spokojny',
    low:'Obniżony', irritable:'Drażliwość', anxious:'Niepokój', cramps:'Skurcze', headache:'Ból głowy', bloating:'Wzdęcia',
    fatigue:'Zmęczenie', acne:'Trądzik', breast_tenderness:'Tkliwość piersi', backache:'Ból pleców', nausea:'Nudności',
    future:'Wpisy można dodawać tylko dzisiaj lub wcześniej.', warning:'To jedynie szacunki kalendarzowe. Nie służą do antykoncepcji ani potwierdzania owulacji.',
    fallback:'Do czasu zebrania historii używane są ustawienia początkowe.', based:'Liczba pełnych odstępów:', variable:'Ostatnie cykle różnią się długością; prognoza może być niewiarygodna.',
    late:'Nie zapisano kolejnej miesiączki. Uzupełnij historię, aby odświeżyć prognozę.',
    privacy:'Prywatny profil', privacy_text:'Karta udostępnia profil tylko zalogowanemu kontu HA. Administrator serwera, kopie zapasowe i wspólne konta nadal mogą ujawniać dane.',
    default_cycle:'Początkowa długość cyklu (dni)', default_period:'Początkowa długość miesiączki (dni)', fertility_setting:'Pokaż szacowane dni płodne', weight_setting:'Pokaż pole wagi w dzienniku', weight_hint:'Wyłączenie ukrywa wagę, ale zachowuje wcześniejsze pomiary w profilu i eksporcie JSON. Waga nie wpływa na prognozy.',
    automation_setting:'Udostępnij odliczanie do miesiączki automatyzacjom HA', automation_warning:'Opcjonalne zdarzenia mogą być widoczne dla użytkowników HA, automatyzacji, w logach i kopiach. Dla prywatności pozostaw wyłączone.',
    sensor_setting:'Utwórz encję odliczania do miesiączki w HA', sensor_warning:'Sensor może być widoczny dla wszystkich użytkowników i automatyzacji HA. Historia, logi i kopie zapasowe mogą zachować wartości po wyłączeniu.', sensor_confirm:'Utworzyć ogólnodostępną encję odliczania? Inni użytkownicy HA mogą zobaczyć te wrażliwe dane, także w historii.', sensor_find:'Znajdź tę encję w Ustawienia → Urządzenia i usługi → Encje:', sensor_reload:'Odśwież kartę, jeśli nie widać jeszcze identyfikatora encji.', sensor_id:'Identyfikator encji',
    automation_id:'Identyfikator profilu dla automatyzacji', save_settings:'Zapisz ustawienia', data:'Twoje dane', export:'Eksport JSON', import:'Import JSON',
    share_title:'Udostępnij prognozę innemu użytkownikowi HA', share_received:'Udostępnione prognozy', share_compact_title:'Prognoza miesiączki', share_empty:'Żadna prognoza nie jest udostępniona temu kontu.', share_unavailable:'Brak prognozy',
    share_hint:'Wybrane konta HA zobaczą tylko przewidywany termin i odliczanie. Dziennik, historia, waga i inne szczegóły pozostają prywatne.',
    share_code:'Identyfikator Twojego konta HA', share_copy:'Kopiuj identyfikator', share_copied:'Skopiowano identyfikator', share_copy_failed:'Zaznacz i skopiuj identyfikator ręcznie.', share_code_hint:'Przekaż ten identyfikator osobie, która chce udostępnić Ci swoją prognozę. To nie jest hasło.',
    share_target:'Identyfikator konta odbiorcy', share_grant:'Udostępnij prognozę', share_revoke:'Cofnij dostęp', share_none:'Nie udostępniono żadnemu kontu.', share_unknown:'Użytkownik HA',
    share_confirm:'Udostępnić prognozę kontu, od którego otrzymałaś ten identyfikator? Odbiorca może zachować wcześniej zobaczone informacje.',
    share_revoke_confirm:'Cofnąć dostęp tego konta do Twojej prognozy?', share_no_period:'Zapisz miesiączkę przed udostępnieniem.', invalid_recipient:'Sprawdź identyfikator konta odbiorcy.', share_limit:'Maksymalnie 20 odbiorców.',
    import_confirm:'Zastąpić wszystkie miesiączki, wpisy i ustawienia? Udostępnianie automatyzacjom, encja odliczania i udostępnianie innym kontom zostaną wyłączone.',
    erase:'Wyczyść profil', erase_confirm:'Trwale usunąć dane i ustawienia tego konta oraz cofnąć udostępnianie? Istniejące kopie zapasowe mogą je zachować.',
    loading:'Wczytuję prywatny profil…', retry:'Wczytaj ponownie', error:'Nie udało się wczytać profilu. Sprawdź, czy integracja jest skonfigurowana.',
    save_error:'Nie udało się zapisać. Sprawdź pola i spróbuj ponownie.', conflict:'Dane zmieniły się w innym miejscu. Wczytaj ponownie przed zapisaniem.', outdated_client:'Ta wersja karty jest nieaktualna. Zmiany nie zostały zapisane. Odśwież stronę pulpitu i spróbuj ponownie.',
    overlapping_periods:'Miesiączki nie mogą się nakładać. Zakończ trwającą przed zapisaniem kolejnej.', invalid_period:'Sprawdź daty początku i końca (nie mogą być w przyszłości).',
    invalid_date:'Wpisz prawidłową datę.', invalid_settings:'Sprawdź ustawienia liczbowe.', invalid_log:'Sprawdź pola dziennika.',
    copied:'Zapisano', import_error:'Nieprawidłowy plik eksportu Cycle Tracker.', periods:'Zapisane miesiączki', journal_days:'Dni z wpisami', no_end:'W trakcie',
    range:'Ostatni zakres długości cyklu', history_stats:'Długości cykli', interval:'Długość cyklu', cycle_start:'Początek cyklu', refresh:'Odśwież', private_off:'Domyślnie prywatnie', sharing:'Udostępnianie włączone',
    day_details:'Szczegóły dnia', previous:'Poprzedni miesiąc', next_month:'Następny miesiąc', period_on_day:'Miesiączka tego dnia', no_period_on_day:'Brak zapisanej miesiączki',
    open_journal:'Otwórz dziennik', close:'Zamknij', empty_note:'Jak się czujesz?', edit:'Edytuj', date:'Data', days_short:'d',
    confirm_automation:'Udostępnić odliczanie Home Assistantowi? Inni użytkownicy i automatyzacje HA mogą je zobaczyć.',
    invalid_temperature:'Sprawdź temperaturę (30–45 °C lub 86–113 °F).', symptom_count:'Zapisane objawy', ovulation:'Szacowana owulacja', no_fertility:'Prognoza płodności niedostępna: potrzeba więcej historii lub bardziej regularnych odstępów', optional:'opcjonalnie',
  };
  const SYMPTOMS = ['cramps','headache','bloating','fatigue','acne','breast_tenderness','backache','nausea'];
  const esc = value => String(value ?? '').replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
  const clone = obj => JSON.parse(JSON.stringify(obj));
  const pad = x => String(x).padStart(2,'0');
  const iso = d => d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
  const localDate = s => new Date(s+'T12:00:00');
  const inRange = (v, a, b) => !!a && !!b && a<=v && v<=b;
  const empty = () => ({periods:[],logs:{},settings:{cycle_length:28,period_length:5,show_fertility:false,show_weight:false,weight_unit:'kg',temperature_unit:'c',automations:false,countdown_sensor:false}});
  // International avoirdupois pound: exactly 0.45359237 kg.
  const KG_PER_LB = 0.45359237;
  const weightUnit = settings => settings.weight_unit === 'lb' ? 'lb' : 'kg';
  const displayWeight = (kg,unit) => typeof kg==='number' && Number.isFinite(kg) ? Number((unit==='lb'?kg/KG_PER_LB:kg).toFixed(2)) : '';
  const temperatureUnit = settings => settings.temperature_unit === 'f' ? 'f' : 'c';
  const displayTemperature = (c,unit) => typeof c==='number' && Number.isFinite(c) ? Number((unit==='f'?c*9/5+32:c).toFixed(2)) : '';
  const styles = `
:host{display:block;color:var(--primary-text-color,#20252d);font-family:var(--paper-font-body1_-_font-family,system-ui,sans-serif);--ct-rose:#bc527b;--ct-rose-bg:color-mix(in srgb,var(--ct-rose) 15%,transparent);--ct-teal:#268d83;--ct-muted:var(--secondary-text-color,#69737e);--ct-line:var(--divider-color,#dce1e6)}
*{box-sizing:border-box}ha-card{display:block;border-radius:var(--ha-card-border-radius,16px);overflow:hidden;padding:0;background:var(--ha-card-background,var(--card-background-color,#fff))}
.shell{padding:20px;max-width:760px;margin:auto}header{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;margin-bottom:16px}
h1,h2,h3,p{margin:0}h1{font-size:23px;font-weight:760;letter-spacing:-.6px}h2{font-size:17px;font-weight:720}h3{font-size:14px;font-weight:700}
.sub,.muted,small{color:var(--ct-muted);font-size:12px;line-height:1.55}.sub{margin-top:3px}
.lock{display:inline-flex;align-items:center;gap:5px;border:1px solid var(--ct-line);border-radius:20px;padding:5px 9px;color:var(--ct-muted);font-size:11px;white-space:nowrap}
.lock svg{width:12px;height:12px;fill:none;stroke:currentColor;stroke-width:1.6}
.hero{background:linear-gradient(125deg,var(--ct-rose-bg),color-mix(in srgb,var(--ct-teal) 8%,transparent));border:1px solid color-mix(in srgb,var(--ct-rose) 20%,transparent);border-radius:20px;padding:16px;display:grid;grid-template-columns:112px 1fr;gap:16px;align-items:center}
.ring{width:108px;aspect-ratio:1;border-radius:50%;display:grid;place-items:center;position:relative;background:conic-gradient(var(--ct-rose) var(--progress),color-mix(in srgb,var(--ct-rose) 17%,transparent) 0)}
.ring:before{content:'';position:absolute;inset:8px;border-radius:50%;background:var(--ha-card-background,var(--card-background-color,#fff))}
.ring div{z-index:1;text-align:center}.ring strong{display:block;font-size:34px;font-weight:780;line-height:1.15;letter-spacing:-1.6px}.ring span{font-size:10px;color:var(--ct-muted)}
.hero-info .eyebrow{font-size:11px;font-weight:650;color:var(--ct-rose);margin-bottom:5px}.hero-info strong{display:block;font-size:23px;line-height:1.18;letter-spacing:-.5px}.hero-info .muted{margin-top:6px}
.stats{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:12px 0 16px}.stat{border:1px solid var(--ct-line);border-radius:13px;padding:12px}.stat b{display:block;font-size:20px;font-weight:700;margin-top:3px}.stat b small{font-weight:500;font-size:12px}
.tabs{display:flex;gap:4px;padding:4px;border-radius:12px;background:color-mix(in srgb,var(--ct-muted) 9%,transparent);margin:0 0 18px}
button,input,select,textarea{font:inherit;color:inherit}button{border:0;cursor:pointer;background:transparent}button:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{outline:2px solid var(--ct-teal);outline-offset:2px}button:disabled{opacity:.5;cursor:default}
.tab{flex:1;padding:9px 5px;border-radius:9px;font-size:12px;font-weight:600;color:var(--ct-muted)}.tab[aria-pressed=true]{background:var(--ha-card-background,var(--card-background-color,#fff));color:var(--primary-text-color,#20252d);box-shadow:0 1px 3px #0001}
.monthbar,.section-head,.record{display:flex;align-items:center;justify-content:space-between;gap:10px}.monthbar{margin-bottom:12px}.monthbar h2{text-transform:capitalize}.nav{display:flex;gap:4px}.iconbtn{width:32px;height:32px;border:1px solid var(--ct-line);border-radius:9px;font-size:21px;line-height:1}.iconbtn:hover,.btn:hover{filter:brightness(.93)}
.week,.dates{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:4px}.week>span{text-align:center;font-size:10px;color:var(--ct-muted);padding:3px 0 6px}
.date{border:1px solid transparent;aspect-ratio:1.2;min-height:31px;max-height:53px;border-radius:11px;position:relative;text-align:center;font-weight:600;font-size:13px;padding:0}
.date:hover{border-color:var(--ct-line)}.date.recorded{background:var(--ct-rose-bg);color:var(--ct-rose)}.date.pred{border:1px dashed var(--ct-rose);color:var(--ct-rose)}.date.fertile{background:color-mix(in srgb,var(--ct-teal) 13%,transparent);color:var(--ct-teal)}
.date.today:after{position:absolute;inset:2px;border:1px solid var(--primary-text-color,#20252d);content:'';border-radius:9px;pointer-events:none}.date.selected{outline:2px solid var(--ct-teal);outline-offset:0}.date.logged:before{content:'';position:absolute;bottom:4px;right:5px;width:5px;height:5px;border-radius:50%;background:currentColor}
.legend{display:flex;flex-wrap:wrap;gap:8px 13px;font-size:10px;color:var(--ct-muted);margin:12px 0}.legend span{display:inline-flex;align-items:center;gap:5px}.swatch{width:10px;height:10px;border-radius:3px;display:inline-block;background:var(--ct-rose-bg)}.swatch.pred{background:transparent;border:1px dashed var(--ct-rose)}.swatch.fertile{background:color-mix(in srgb,var(--ct-teal) 30%,transparent)}.swatch.log{width:5px;height:5px;border-radius:50%;background:var(--ct-muted)}
.btn{font-size:13px;font-weight:650;border-radius:10px;border:1px solid var(--ct-line);padding:10px 12px;min-height:36px}.primary{color:white;background:#9d3e64;border-color:#9d3e64}.danger{color:var(--error-color,#b63d4d)}.wide{width:100%}.actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}.actions .primary{flex:1}.section{border-top:1px solid var(--ct-line);padding-top:15px;margin-top:15px}
.notice{color:var(--ct-muted);font-size:11px;line-height:1.5;padding:11px 0 0}.notice.error{color:var(--error-color,#b63d4d);font-size:13px;font-weight:600}.success{color:var(--ct-teal);font-size:12px;margin-top:8px}
form{margin-top:12px}label.field{display:flex;flex-direction:column;gap:5px;font-size:12px;font-weight:600;margin:9px 0}input:not([type=checkbox]),select,textarea{width:100%;min-width:0;background:var(--ha-card-background,var(--card-background-color,#fff));border:1px solid var(--ct-line);border-radius:9px;padding:9px;font-size:13px;color:var(--primary-text-color,#20252d);box-sizing:border-box}textarea{resize:vertical;min-height:68px}
.form-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 10px}.check{display:flex;align-items:flex-start;gap:8px;font-size:13px;line-height:1.45;margin:10px 0}.check input{accent-color:var(--ct-rose);margin:3px 0 0;flex-shrink:0}.chips{display:flex;flex-wrap:wrap;gap:6px;margin:7px 0}.chip{padding:7px 8px;border:1px solid var(--ct-line);border-radius:9px;font-size:11px;display:flex;gap:5px;align-items:center}.chip input{accent-color:var(--ct-rose);margin:0}
.record{border-bottom:1px solid var(--ct-line);padding:11px 0;font-size:13px}.record:last-child{border-bottom:0}.record b{font-size:13px}.record small{display:block}.chart{display:flex;align-items:flex-end;gap:7px;min-height:90px;padding:12px 0;overflow-x:auto}.chart div{flex:1;display:flex;flex-direction:column;align-items:center;min-width:36px;gap:4px;font-size:10px;color:var(--ct-muted)}.chart time{white-space:nowrap;font-size:10px}.chart i{width:100%;max-width:32px;background:var(--ct-rose-bg);border-radius:5px 5px 2px 2px;border-top:2px solid var(--ct-rose);display:block}
.shared-shell header{align-items:center;margin-bottom:12px}.shared-shell h1{font-size:20px;overflow-wrap:anywhere;min-width:0}.shared-shell .shared-list{margin:0}.shared-shell .shared-forecast{padding:14px}.shared-shell .shared-forecast strong{font-size:26px}.shared-shell .notice{padding-top:9px}.shared-settings{flex-shrink:0;display:grid;place-items:center;width:36px;height:36px;border:1px solid var(--ct-line);border-radius:10px;color:var(--ct-muted)}.shared-settings svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}.shared-list{display:grid;gap:8px;margin:12px 0}.shared-forecast{border:1px solid color-mix(in srgb,var(--ct-rose) 25%,var(--ct-line));background:var(--ct-rose-bg);border-radius:13px;padding:12px}.shared-forecast strong{display:block;font-size:23px;margin:4px 0}.shared-forecast .eyebrow{color:var(--ct-rose);font-size:12px}.code{overflow-wrap:anywhere;user-select:all;font-size:11px;color:var(--ct-muted)}.busy{padding:18px 0}.screen-reader{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0)}
@media(max-width:390px){.shell{padding:14px}.hero{grid-template-columns:89px 1fr;gap:11px;padding:12px}.ring{width:84px}.ring:before{inset:6px}.ring strong{font-size:27px}.hero-info strong{font-size:19px}.date{border-radius:8px}.date.today:after{border-radius:6px}.lock{display:none}.week,.dates{gap:3px}.tab{font-size:11px}.form-grid{grid-template-columns:1fr}}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto}}
`;
  class CycleTrackerCard extends HTMLElement {
    constructor(){
      super(); this.attachShadow({mode:'open'}); this.tab='calendar'; this.selected=null;
      this.month=null; this.editor=null; this.state=null; this.loading=false; this.saving=false;
      this.error=''; this.message=''; this.sharedSettings=false; this.account=null; this.generation=0; this.cfg={};
      this.shadowRoot.addEventListener('click',e=>this.click(e));
      this.shadowRoot.addEventListener('submit',e=>this.submit(e));
      this.shadowRoot.addEventListener('change',e=>this.change(e));
    }
    static getStubConfig(){return {type:'custom:cycle-tracker-card'};}
    setConfig(cfg){const oldView=this.cfg.view;this.cfg=cfg||{};if(oldView!==this.cfg.view){this.tab='calendar';this.editor=null;this.sharedSettings=false;}this.render();}
    getCardSize(){return this.cfg.view==='shared'?3:9;}
    set hass(hass){
      const account=hass?.user?.id||null;
      const previousLanguage=this._hass?.language;
      this._hass=hass;
      if(account!==this.account){
        this.account=account;this.generation++;this.state=null;this.loading=false;this.saving=false;
        this.selected=null;this.month=null;this.editor=null;this.tab='calendar';this.error='';this.message='';this.sharedSettings=false;
        this.render(); if(account)this.load();
      }else if(previousLanguage!==hass?.language&&!this.editor&&this.tab!=='settings'){this.render();}
    }
    connectedCallback(){
      this.render();
      clearInterval(this.timer);
      if(this.account&&!this.state&&!this.loading)this.load();
      this.timer=setInterval(()=>{if(this.account&&!this.loading&&!this.saving&&!this.editor&&this.tab!=='settings')this.load(true);},60000);
    }
    disconnectedCallback(){clearInterval(this.timer);}
    t(k){return (this._hass?.language||'en').startsWith('pl')?(PL[k]||EN[k]||k):(EN[k]||k);}
    get locale(){return (this._hass?.language||'en').startsWith('pl')?'pl-PL':'en-US';}
    fmt(day){return day?new Intl.DateTimeFormat(this.locale,{day:'numeric',month:'short',year:'numeric'}).format(localDate(day)):'—';}
    button(label,act,classes='',data=''){return '<button type="button" class="btn '+classes+'" data-action="'+act+'" '+data+'>'+esc(label)+'</button>';}
    async load(quiet=false){
      if(!this.account||this.loading||this.saving)return;
      const generation=this.generation;this.loading=true;
      if(!quiet){this.error='';this.render();}
      try{
        const result=await this._hass.callWS({type:'cycle_tracker/get'});
        if(generation!==this.generation)return;
        if(!this.state||!this.editor&&this.tab!=='settings'){
          this.state=result;
          if(!this.month)this.month=localDate(result.summary.today.slice(0,7)+'-01');
          if(!this.selected)this.selected=result.summary.today;
        }else if(!quiet){this.state=result;}
        this.error='';
      }catch(e){
        if(generation===this.generation){
          // Do not continue displaying shared data if authorization cannot be refreshed.
          if(this.state)this.state={...this.state,shared_forecasts:[]};
          if(!quiet)this.error='error';
        }
      }
      finally{if(generation===this.generation){this.loading=false;if(!quiet||!this.editor&&this.tab!=='settings')this.render();}}
    }
    async save(profile,closeEditor=true,resetSharing=false){
      if(this.saving||!this.state)return false;
      const generation=this.generation;this.saving=true;this.error='';this.message='';
      // Disable submit without replacing live form fields.
      this.shadowRoot.querySelectorAll('button[type=submit]').forEach(b=>b.disabled=true);
      try{
        const result=await this._hass.callWS({type:'cycle_tracker/save',revision:this.state.revision,profile,reset_sharing:resetSharing,save_protocol:SAVE_PROTOCOL});
        if(generation!==this.generation)return false;
        this.state=result;if(closeEditor)this.editor=null;this.message='copied';this.render();return true;
      }catch(e){
        if(generation===this.generation){
          this.error=Object.hasOwn(EN,e?.code)?e.code:'save_error';this.showError();
        }return false;
      }finally{if(generation===this.generation){this.saving=false;this.shadowRoot.querySelectorAll('button[type=submit]').forEach(b=>b.disabled=false);}}
    }
    async changeSharing(recipientId,enabled){
      if(this.saving||!this.state)return false;
      const generation=this.generation;this.saving=true;this.error='';this.message='';
      try{
        const result=await this._hass.callWS({type:'cycle_tracker/share',recipient_id:recipientId,enabled});
        if(generation!==this.generation)return false;
        this.state=result;this.message='copied';this.render();return true;
      }catch(e){
        if(generation===this.generation){
          this.error=Object.hasOwn(EN,e?.code)?e.code:'save_error';this.showError();
        }
        return false;
      }finally{if(generation===this.generation)this.saving=false;}
    }
    showError(){
      const el=this.shadowRoot.getElementById('feedback');
      if(el)el.innerHTML='<div class="notice error" role="alert">'+esc(this.t(this.error))+'</div>'+(this.error==='conflict'?this.button(this.t('retry'),'refresh'):'');
    }
    periodFor(day){
      return this.state.profile.periods.findIndex(p=>inRange(day,p.start,p.end||this.state.summary.today));
    }
    click(e){
      const button=e.target.closest('button[data-action]');if(!button||this.saving)return;
      const action=button.dataset.action;
      if(action==='refresh'){this.editor=null;this.tab='calendar';this.load();return;}
      if(!this.state)return;
      if(action==='share-settings'){this.sharedSettings=!this.sharedSettings;this.message='';this.render();this.shadowRoot.querySelector('[data-action=share-settings]')?.focus();return;}
      if(action==='share-copy'){this.copyAccountId();return;}
      const p=clone(this.state.profile),today=this.state.summary.today;
      this.message='';this.error='';
      if(action==='tab'){this.tab=button.dataset.tab;this.editor=null;this.render();}
      else if(action==='prev'||action==='next'){
        this.month=new Date(this.month.getFullYear(),this.month.getMonth()+(action==='next'?1:-1),1,12);
        this.editor=null;this.render();
      }else if(action==='today'){this.selected=today;this.month=localDate(today.slice(0,7)+'-01');this.editor=null;this.render();}
      else if(action==='day'){this.selected=button.dataset.day;this.editor=null;this.render();}
      else if(action==='add-period'){const start=this.selected<=today?this.selected:today;this.editor={kind:'period',index:-1,start,end:start};this.render();}
      else if(action==='edit-period'){const index=Number(button.dataset.index);this.editor={kind:'period',index,...p.periods[index]};this.render();}
      else if(action==='end-period'){
        const index=Number(button.dataset.index);if(confirm(this.t('end_today'))){p.periods[index].end=today;this.save(p);}
      }else if(action==='delete-period'){
        if(confirm(this.t('remove_period'))){p.periods.splice(Number(button.dataset.index),1);this.save(p);}
      }else if(action==='journal'){this.editor={kind:'journal'};this.render();}
      else if(action==='delete-log'){if(confirm(this.t('remove_log'))){delete p.logs[this.selected];this.save(p);}}
      else if(action==='cancel'){this.editor=null;this.render();}
      else if(action==='export'){
        p.settings.countdown_sensor=false;
        const blob=new Blob([JSON.stringify({format:'cycle_tracker',version:1,profile:p},null,2)],{type:'application/json'});
        const url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download='cycle-tracker-private-'+today+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),2000);
      }else if(action==='import'){this.shadowRoot.getElementById('import-file').click();}
      else if(action==='erase'){if(confirm(this.t('erase_confirm')))this.save(empty(),true,true);}
      else if(action==='share-revoke'){if(confirm(this.t('share_revoke_confirm')))this.changeSharing(button.dataset.recipient,false);}
    }
    async change(e){
      if(e.target.name==='ongoing'){const end=this.shadowRoot.querySelector('input[name=end]');if(end){end.disabled=e.target.checked;end.required=!e.target.checked;}}
      if(e.target.id==='import-file'){
        const file=e.target.files?.[0];e.target.value='';if(!file)return;
        const generation=this.generation;
        try{
          if(file.size>5000000)throw Error();
          const doc=JSON.parse(await file.text());
          if(generation!==this.generation||!this.state)return;
          if(doc.format!=='cycle_tracker'||doc.version!==1||!doc.profile||!doc.profile.settings)throw Error();
          if(confirm(this.t('import_confirm'))){doc.profile.settings.automations=false;doc.profile.settings.countdown_sensor=false;await this.save(doc.profile,true,true);}
        }catch(e2){if(generation===this.generation){this.error='import_error';this.showError();}}
      }
    }
    submit(e){
      e.preventDefault();if(!this.state||this.saving)return;
      const f=e.target,fields=new FormData(f),p=clone(this.state.profile);
      if(f.id==='share-form'){
        const recipient=String(fields.get('recipient')||'').trim();
        if(recipient&&confirm(this.t('share_confirm')))this.changeSharing(recipient,true);
        return;
      }
      if(f.id==='period-form'){
        const item={start:fields.get('start'),end:fields.has('ongoing')?null:fields.get('end')};
        if(!item.start||(!item.end&&!fields.has('ongoing'))){this.error='invalid_period';this.showError();return;}
        if(this.editor.index>=0)p.periods[this.editor.index]=item;else p.periods.push(item);
      }else if(f.id==='journal-form'){
        const inputTemperature=fields.get('temperature'), tempUnit=temperatureUnit(p.settings);
        const previousTemperature=p.logs[this.selected]?.temperature??null;
        const tempValue=Number(inputTemperature);
        // Keep canonical Celsius unchanged when editing unrelated fields.
        const temperature=inputTemperature===null?previousTemperature:inputTemperature===''?null:
          previousTemperature!==null&&tempValue===displayTemperature(previousTemperature,tempUnit)?previousTemperature:
          tempUnit==='f'?(tempValue-32)*5/9:tempValue;
        // A hidden field must not erase a previously saved measurement.
        const weight=p.settings.show_weight&&fields.has('weight')?fields.get('weight'):null;
        const previous=p.logs[this.selected]?.weight_kg??null, unit=weightUnit(p.settings);
        // Preserve the exact canonical measurement when only other journal fields change.
        const n=Number(weight);
        const weight_kg=weight===null?previous:weight===''?null:
          previous!==null&&n===displayWeight(previous,unit)?previous:
          unit==='lb'?(n===0.22?0.1:n*KG_PER_LB):n;
        p.logs[this.selected]={flow:fields.get('flow'),mood:fields.get('mood'),pain:Number(fields.get('pain')),
          temperature,weight_kg,symptoms:fields.getAll('symptom'),note:fields.get('note')};
      }else if(f.id==='settings-form'){
        const automation=fields.has('automations'), sensor=fields.has('countdown_sensor');
        if(automation&&!p.settings.automations&&!confirm(this.t('confirm_automation')))return;
        if(sensor&&!p.settings.countdown_sensor&&!confirm(this.t('sensor_confirm')))return;
        p.settings={cycle_length:Number(fields.get('cycle_length')),period_length:Number(fields.get('period_length')),
          show_fertility:fields.has('show_fertility'),show_weight:fields.has('show_weight'),weight_unit:fields.get('weight_unit')||weightUnit(p.settings),temperature_unit:fields.get('temperature_unit')||temperatureUnit(p.settings),automations:automation,countdown_sensor:sensor};
      }else return;
      this.save(p);
    }
    select(name,values,value){
      return '<select name="'+name+'">'+values.map(v=>'<option value="'+v+'" '+(v===value?'selected':'')+'>'+esc(this.t(v))+'</option>').join('')+'</select>';
    }
    field(label,input){return '<label class="field">'+esc(this.t(label))+input+'</label>';}
    renderPeriod(){
      const d=this.editor,today=this.state.summary.today,ongoing=d.end===null;
      return '<div class="section"><h2>'+esc(this.t(d.index<0?'add_period':'edit_period'))+'</h2><form id="period-form"><div class="form-grid">'+
      this.field('start','<input required type="date" name="start" min="1900-01-01" max="'+today+'" value="'+esc(d.start)+'">')+
      this.field('end','<input type="date" '+(ongoing?'disabled':'required')+' name="end" min="1900-01-01" max="'+today+'" value="'+esc(d.end||today)+'">')+
      '</div><label class="check"><input type="checkbox" name="ongoing" '+(ongoing?'checked':'')+'>'+esc(this.t('ongoing'))+'</label><div class="actions"><button type="submit" class="btn primary">'+esc(this.t('save'))+'</button>'+this.button(this.t('cancel'),'cancel')+'</div></form></div>';
    }
    renderJournal(){
      const l=this.state.profile.logs[this.selected]||{flow:'none',mood:'none',pain:0,temperature:null,weight_kg:null,symptoms:[],note:''};
      const unit=weightUnit(this.state.profile.settings), tempUnit=temperatureUnit(this.state.profile.settings);
      return '<div class="section"><h2>'+esc(this.t('journal'))+' · '+esc(this.fmt(this.selected))+'</h2><form id="journal-form"><div class="form-grid">'+
      this.field('flow',this.select('flow',['none','spotting','light','medium','heavy'],l.flow))+
      this.field('mood',this.select('mood',['none','good','calm','low','irritable','anxious'],l.mood))+
      this.field('pain','<input type="number" required name="pain" min="0" max="10" value="'+l.pain+'">')+
      this.field(tempUnit==='f'?'temperature_f':'temperature','<input type="number" inputmode="decimal" name="temperature" min="'+(tempUnit==='f'?'86':'30')+'" max="'+(tempUnit==='f'?'113':'45')+'" step="0.01" value="'+esc(displayTemperature(l.temperature,tempUnit))+'">')+
      (this.state.profile.settings.show_weight?this.field(unit==='lb'?'weight_input_lb':'weight_input','<input type="number" inputmode="decimal" name="weight" min="'+(unit==='lb'?'0.22':'0.1')+'" max="'+(unit==='lb'?'2204.62':'1000')+'" step="0.01" value="'+esc(displayWeight(l.weight_kg,unit))+'">'):'')+
      '</div><h3>'+esc(this.t('symptoms'))+'</h3><div class="chips">'+SYMPTOMS.map(s=>'<label class="chip"><input type="checkbox" name="symptom" value="'+s+'" '+(l.symptoms.includes(s)?'checked':'')+'>'+esc(this.t(s))+'</label>').join('')+
      '</div>'+this.field('note','<textarea name="note" maxlength="400" placeholder="'+esc(this.t('empty_note'))+'">'+esc(l.note)+'</textarea>')+
      '<div class="actions"><button type="submit" class="btn primary">'+esc(this.t('save'))+'</button>'+this.button(this.t('cancel'),'cancel')+(this.state.profile.logs[this.selected]?this.button(this.t('remove'),'delete-log','danger'):'')+'</div></form></div>';
    }
    weightText(log){
      if(!this.state.profile.settings.show_weight||typeof log?.weight_kg!=='number'||!Number.isFinite(log.weight_kg))return '';
      const unit=weightUnit(this.state.profile.settings);
      return ' · '+esc(this.t('weight'))+': '+esc(new Intl.NumberFormat(this.locale,{maximumFractionDigits:2}).format(displayWeight(log.weight_kg,unit)))+' '+unit;
    }
    renderCalendar(){
      const s=this.state.summary,p=this.state.profile,m=this.month;
      const year=m.getFullYear(),month=m.getMonth(),offset=(new Date(year,month,1).getDay()+6)%7,days=new Date(year,month+1,0).getDate();
      const names=this.locale==='pl-PL'?['Pn','Wt','Śr','Cz','Pt','So','Nd']:['Mon','Tue','Wed','Thu','Fri','Sat','Sun'];
      let html='<div class="monthbar"><h2>'+esc(new Intl.DateTimeFormat(this.locale,{month:'long',year:'numeric'}).format(m))+'</h2><div class="nav"><button type="button" class="iconbtn" data-action="prev" aria-label="'+esc(this.t('previous'))+'">‹</button><button type="button" class="iconbtn" data-action="next" aria-label="'+esc(this.t('next_month'))+'">›</button>'+this.button(this.t('today'),'today')+'</div></div><div class="week">'+names.map(n=>'<span>'+n+'</span>').join('')+'</div><div class="dates">'+'<span></span>'.repeat(offset);
      for(let d=1;d<=days;d++){
        const day=year+'-'+pad(month+1)+'-'+pad(d);
        const actual=this.periodFor(day)>=0, forecast=!actual&&s.status!=='overdue'&&day>=s.today&&inRange(day,s.next_period,s.next_period_end);
        const fertile=!actual&&!forecast&&inRange(day,s.fertile_start,s.fertile_end);
        let css=actual?'recorded':forecast?'pred':fertile?'fertile':'';
        if(day===s.today)css+=' today';if(day===this.selected)css+=' selected';if(p.logs[day])css+=' logged';
        let description=this.fmt(day)+(actual?', '+this.t('period'):forecast?', '+this.t('predicted'):fertile?', '+this.t('fertile'):'')+(p.logs[day]?', '+this.t('logged'):'');
        html+='<button type="button" class="date '+css+'" data-action="day" data-day="'+day+'" aria-label="'+esc(description)+'" aria-pressed="'+(day===this.selected)+'">'+d+'</button>';
      }
      html+='</div><div class="legend"><span><i class="swatch"></i>'+esc(this.t('period'))+'</span><span><i class="swatch pred"></i>'+esc(this.t('predicted'))+'</span>'+(p.settings.show_fertility?'<span><i class="swatch fertile"></i>'+esc(this.t('fertile'))+'</span>':'')+'<span><i class="swatch log"></i>'+esc(this.t('logged'))+'</span></div>';
      if(p.settings.show_fertility){html+='<p class="notice">'+(s.ovulation_estimate?esc(this.t('ovulation'))+': '+esc(this.fmt(s.ovulation_estimate)):esc(this.t('no_fertility')))+'</p>';}
      html+=this.button(this.t('add_period'),'add-period','primary wide');
      const index=this.periodFor(this.selected);
      html+='<div class="section"><div class="section-head"><div><h2>'+esc(this.fmt(this.selected))+'</h2><p class="muted">'+esc(this.t(index>=0?'period_on_day':'no_period_on_day'))+'</p></div></div>';
      if(this.selected<=s.today){
        html+='<div class="actions">'+this.button(this.t('open_journal'),'journal')+(index>=0?this.button(this.t('edit_period'),'edit-period','','data-index="'+index+'"'):'')+
          (index>=0&&p.periods[index].end===null?this.button(this.t('end_period'),'end-period','','data-index="'+index+'"'):'')+'</div>';
        if(p.logs[this.selected]){const l=p.logs[this.selected];html+='<p class="notice">'+esc(this.t(l.flow))+' · '+esc(this.t(l.mood))+' · '+esc(this.t('pain'))+': '+l.pain+this.weightText(l)+'</p>';}
      }else html+='<p class="notice">'+esc(this.t('future'))+'</p>';
      return html+'</div>';
    }
    renderHistory(){
      const p=this.state.profile,s=this.state.summary,ints=s.intervals;
      let html='<div class="section-head"><h2>'+esc(this.t('periods'))+' · '+p.periods.length+'</h2>'+this.button(this.t('add_period'),'add-period','primary')+'</div><p class="notice">'+esc(this.t('history_hint'))+'</p>';
      if(!p.periods.length)html+='<p class="notice">'+esc(this.t('no_history'))+'</p>';
      for(let i=p.periods.length-1;i>=0;i--){
        const q=p.periods[i];html+='<div class="record"><div><b>'+esc(this.fmt(q.start))+'</b><small>'+esc(q.end?this.fmt(q.end):this.t('no_end'))+'</small></div><div class="actions">'+this.button(this.t('edit'),'edit-period','','data-index="'+i+'"')+this.button(this.t('remove'),'delete-period','danger','data-index="'+i+'"')+'</div></div>';
      }
      if(ints.length){
        // The last six completed start-to-start intervals match the last six earlier starts.
        const starts=p.periods.map(q=>q.start).sort().slice(0,-1).slice(-ints.length);
        const shortDate=new Intl.DateTimeFormat(this.locale,{day:'2-digit',month:'2-digit'});
        const max=Math.max(...ints,1);
        const caption=starts.map((day,i)=>this.fmt(day)+': '+ints[i]+' '+this.t('days')).join('; ');
        html+='<div class="section"><h2>'+esc(this.t('history_stats'))+'</h2><div class="chart" role="img" aria-label="'+esc(this.t('interval')+': '+caption)+'">'+ints.map((n,i)=>{
          const day=starts[i];
          return '<div><b>'+n+'</b><i style="height:'+Math.max(4,n/max*65)+'px"></i><time datetime="'+esc(day)+'" title="'+esc(this.fmt(day))+'">'+esc(shortDate.format(localDate(day)))+'</time></div>';
        }).join('')+'</div><p class="muted">'+esc(this.t('cycle_start'))+'</p><p class="muted">'+esc(this.t('range'))+': '+s.cycle_range.join('–')+' '+esc(this.t('days'))+'</p></div>';
      }
      return html+'<div class="section"><h2>'+esc(this.t('journal_days'))+' · '+Object.keys(p.logs).length+'</h2>'+Object.keys(p.logs).sort().reverse().slice(0,30).map(day=>'<div class="record"><div><b>'+esc(this.fmt(day))+'</b><small>'+esc(this.t('symptom_count'))+': '+p.logs[day].symptoms.length+this.weightText(p.logs[day])+'</small></div>'+this.button(this.t('edit'),'history-log','','data-day="'+day+'"')+'</div>').join('')+'</div>';
    }
    async copyAccountId(){
      const generation=this.generation;
      try{
        await navigator.clipboard.writeText(this.account);
        if(generation===this.generation)this.message='share_copied';
      }catch(e){if(generation===this.generation)this.message='share_copy_failed';}
      if(generation===this.generation)this.render();
    }
    renderAccountCode(){
      return '<p class="notice">'+esc(this.t('share_code'))+': <span class="code">'+esc(this.account)+'</span></p><div class="actions">'+this.button(this.t('share_copy'),'share-copy')+'</div><p class="notice">'+esc(this.t('share_code_hint'))+'</p>';
    }
    renderSharing(){
      const recipients=this.state.share_recipients||[];
      let html='<div class="section"><h2>'+esc(this.t('share_title'))+'</h2><p class="notice">'+esc(this.t('share_hint'))+'</p>'+this.renderAccountCode();
      html+=this.state.profile.periods.length?'<form id="share-form">'+this.field('share_target','<input required name="recipient" maxlength="64" autocomplete="off" spellcheck="false">')+'<button type="submit" class="btn primary">'+esc(this.t('share_grant'))+'</button></form>':'<p class="notice">'+esc(this.t('share_no_period'))+'</p>';
      html+=recipients.length?recipients.map(r=>'<div class="record"><div><b>'+esc(r.name||this.t('share_unknown'))+'</b><small class="code">'+esc(r.id)+'</small></div>'+this.button(this.t('share_revoke'),'share-revoke','danger','data-recipient="'+esc(r.id)+'"')+'</div>').join(''):'<p class="notice">'+esc(this.t('share_none'))+'</p>';
      return html+'</div>';
    }
    renderSharedForecasts(standalone=false){
      const forecasts=this.state?.shared_forecasts||[];
      if(!standalone&&!forecasts.length)return '';
      let html='<div class="shared-list">'+(standalone?'':'<h2>'+esc(this.t('share_received'))+'</h2>');
      for(const q of forecasts){
        const days=q.days_until_period, hasData=Number.isInteger(days)&&q.next_period;
        const headline=!hasData?this.t('share_unavailable'):days===0?this.t('due'):Math.abs(days)+' '+this.t(Math.abs(days)===1?'one_day':'days');
        const name=(!standalone||forecasts.length>1)?'<h3>'+esc(q.name||this.t('share_unknown'))+'</h3>':'';
        html+='<div class="shared-forecast">'+name+(hasData?'<span class="eyebrow">'+esc(this.t(days<0?'delay':'until'))+'</span>':'')+'<strong>'+esc(headline)+'</strong>'+(hasData?'<p class="muted">'+(days<0?esc(this.t('estimated_date'))+': ':'')+esc(this.fmt(q.next_period))+'</p>':'')+'</div>';
      }
      if(!forecasts.length)html+='<p class="notice">'+esc(this.t('share_empty'))+'</p>';
      return html+'</div>';
    }
    renderSettings(){
      const p=this.state.profile.settings;
      return '<h2>'+esc(this.t('privacy'))+'</h2><p class="notice">'+esc(this.t('privacy_text'))+'</p><form id="settings-form"><div class="form-grid">'+
      this.field('default_cycle','<input type="number" name="cycle_length" required min="15" max="120" value="'+p.cycle_length+'">')+
      this.field('default_period','<input type="number" name="period_length" required min="1" max="60" value="'+p.period_length+'">')+
      '</div><label class="check"><input type="checkbox" name="show_fertility" '+(p.show_fertility?'checked':'')+'>'+esc(this.t('fertility_setting'))+'</label><label class="check"><input type="checkbox" name="show_weight" '+(p.show_weight?'checked':'')+'>'+esc(this.t('weight_setting'))+'</label><p class="notice">'+esc(this.t('weight_hint'))+'</p>'+'<div class="form-grid">'+this.field('weight_unit',this.select('weight_unit',['kg','lb'],weightUnit(p)))+this.field('temperature_unit',this.select('temperature_unit',['c','f'],temperatureUnit(p)))+'</div><label class="check"><input type="checkbox" name="automations" '+(p.automations?'checked':'')+'>'+esc(this.t('automation_setting'))+'</label><p class="notice">'+esc(this.t('automation_warning'))+'</p>'+
      (p.automations&&this.state.automation_id?'<p class="notice">'+esc(this.t('automation_id'))+': <span class="code">'+esc(this.state.automation_id)+'</span></p>':'')+
      '<label class="check"><input type="checkbox" name="countdown_sensor" '+(p.countdown_sensor?'checked':'')+'>'+esc(this.t('sensor_setting'))+'</label><p class="notice">'+esc(this.t('sensor_warning'))+'</p>'+
      (p.countdown_sensor&&this.state.automation_id?'<p class="notice">'+esc(this.t('sensor_find'))+' <span class="code">'+esc('Cycle Tracker days until period '+this.state.automation_id.slice(0,8))+'</span></p>':'')+
      (p.countdown_sensor?(this.state.sensor_entity_id?'<p class="notice">'+esc(this.t('sensor_id'))+': <span class="code">'+esc(this.state.sensor_entity_id)+'</span></p>':'<p class="notice">'+esc(this.t('sensor_reload'))+'</p>'):'')+
      '<div class="actions"><button type="submit" class="btn primary">'+esc(this.t('save_settings'))+'</button></div></form>'+this.renderSharing()+'<div class="section"><h2>'+esc(this.t('data'))+'</h2><div class="actions">'+this.button(this.t('export'),'export')+this.button(this.t('import'),'import')+this.button(this.t('erase'),'erase','danger')+'<input id="import-file" type="file" accept=".json,application/json" hidden></div></div>';
    }
    render(){
      const t=k=>esc(this.t(k)),s=this.state?.summary;
      const sharedOnly=this.cfg.view==='shared';
      const title=typeof this.cfg.title==='string'&&this.cfg.title.trim()?this.cfg.title.trim():this.t(sharedOnly?(this.state?.shared_forecasts?.length>1?'share_received':'share_compact_title'):'title');
      let html='<style>'+styles+'</style><ha-card><div class="shell'+(sharedOnly?' shared-shell':'')+'"><header>';
      if(sharedOnly){
        html+='<h1>'+esc(title)+'</h1>';
        if(s)html+='<button type="button" class="shared-settings" data-action="share-settings" aria-label="'+t('settings')+'" title="'+t('settings')+'" aria-expanded="'+this.sharedSettings+'"'+(this.sharedSettings?' aria-controls="shared-settings-panel"':'')+'><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M10 2h4l.6 3.2 1.7.7L19 4l2 2-1.9 2.7.7 1.7L23 11v2l-3.2.6-.7 1.7L21 18l-2 2-2.7-1.9-1.7.7L14 22h-4l-.6-3.2-1.7-.7L5 20l-2-2 1.9-2.7-.7-1.7L1 13v-2l3.2-.6.7-1.7L3 6l2-2 2.7 1.9 1.7-.7z"/></svg></button>';
        html+='</header>';
      }else{
        html+='<div><h1>'+esc(title)+'</h1><p class="sub">'+t('subtitle')+'</p></div><span class="lock"><svg viewBox="0 0 20 20" aria-hidden="true"><rect x="4" y="9" width="12" height="9" rx="2"/><path d="M7 9V6a3 3 0 0 1 6 0v3"/></svg>'+t(this.state?.profile?.settings?.automations||this.state?.profile?.settings?.countdown_sensor||this.state?.share_recipients?.length?'sharing':'private_off')+'</span></header>';
      }
      if(!s){html+='<div class="busy" role="status">'+t(this.error?'error':'loading')+'</div>'+(this.error?this.button(t('retry'),'refresh'):'');this.shadowRoot.innerHTML=html+'</div></ha-card>';return;}
      if(sharedOnly){
        // No personal calendar/editor in the partner's compact dashboard view.
        this.shadowRoot.innerHTML=html+this.renderSharedForecasts(true)+(this.sharedSettings?'<div class="section" id="shared-settings-panel"><h2>'+t('settings')+'</h2>'+this.renderAccountCode()+(this.message?'<p class="notice" role="status">'+t(this.message)+'</p>':'')+'</div>':'')+'<p class="notice">'+t('warning')+'</p></div></ha-card>';return;
      }
      if(this.tab==='calendar'&&!this.editor)html+=this.renderSharedForecasts();
      const progress=s.cycle_day===null?0:Math.min(100,s.cycle_day/s.cycle_length*100);
      const overdue=s.status==='overdue';
      // An ongoing recorded period is not a missed prediction.
      const periodPastEstimate=s.status==='period'&&s.days_until_period<=0;
      const days=Math.abs(s.days_until_period);
      const duration=days+' '+t(days===1?'one_day':'days');
      const headline=s.days_until_period===null?t('no_data'):periodPastEstimate?t('period_now'):s.days_until_period===0?t('due'):duration;
      const eyebrow=s.cycle_day===null?'title':overdue?'delay':periodPastEstimate?'period':'until';
      const dateText=s.next_period&&!periodPastEstimate?(overdue?t('estimated_date')+': ':'')+esc(this.fmt(s.next_period)):'';
      const detail=dateText?'<p class="muted">'+dateText+'</p>':'';
      html+='<div class="hero"><div class="ring" style="--progress:'+progress+'%"><div><strong>'+(s.cycle_day??'—')+'</strong><span>'+t('day')+'</span></div></div><div class="hero-info"><div class="eyebrow">'+t(eyebrow)+'</div><strong>'+headline+'</strong>'+detail+'</div></div><div class="stats"><div class="stat"><span class="muted">'+t('cycle')+'</span><b>'+s.cycle_length+' <small>'+t('days')+'</small></b></div><div class="stat"><span class="muted">'+t('duration')+'</span><b>'+s.period_length+' <small>'+t('days')+'</small></b></div></div>';
      html+='<nav class="tabs" aria-label="'+t('calendar')+'">'+['calendar','history','settings'].map(tab=>'<button type="button" class="tab" data-action="tab" data-tab="'+tab+'" aria-pressed="'+(this.tab===tab)+'">'+t(tab)+'</button>').join('')+'</nav>';
      html+=this.tab==='calendar'?this.renderCalendar():this.tab==='history'?this.renderHistory():this.renderSettings();
      if(this.editor?.kind==='period')html+=this.renderPeriod();if(this.editor?.kind==='journal')html+=this.renderJournal();
      html+='<div id="feedback" aria-live="polite"></div>'+(this.message?'<p class="success" role="status">'+t(this.message)+'</p>':'');
      html+='<p class="notice">'+(s.sample_count?t('based')+' '+s.sample_count+'.':t('fallback'))+(s.irregular_estimate?' '+t('variable'):'')+(s.status==='overdue'?' '+t('late'):'')+' '+t('warning')+'</p></div></ha-card>';
      this.shadowRoot.innerHTML=html;if(this.error)this.showError();
    }
  }
  // Extend click routing for history journal shortcuts.
  const originalClick=CycleTrackerCard.prototype.click;
  CycleTrackerCard.prototype.click=function(e){
    const button=e.target.closest('button[data-action="history-log"]');
    if(button&&this.state&&!this.saving){
      this.selected=button.dataset.day;this.month=localDate(this.selected.slice(0,7)+'-01');this.tab='calendar';this.editor={kind:'journal'};this.render();return;
    }
    originalClick.call(this,e);
  };
  if(!customElements.get('cycle-tracker-card'))customElements.define('cycle-tracker-card',CycleTrackerCard);
  window.customCards=window.customCards||[];
  if(!window.customCards.some(card=>card.type==='cycle-tracker-card'))window.customCards.push({type:'cycle-tracker-card',name:'Cycle Tracker',description:'Private local cycle calendar',preview:false});
})();
