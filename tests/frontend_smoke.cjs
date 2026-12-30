/* Dependency-free DOM-stub smoke test: no browser or Home Assistant required.
 * Exercises rendering, WS calls and account changes, not actual DOM layout. */
const assert=require('node:assert/strict');
class Shadow {
  addEventListener(){}
  querySelectorAll(){return [];}
  querySelector(){return null;}
  getElementById(){return {innerHTML:''};}
  set innerHTML(html){this.html=html;}
  get innerHTML(){return this.html||'';}
}
global.HTMLElement=class{attachShadow(){this.shadowRoot=new Shadow();}};
global.window={};
// Minimal FormData stub to exercise real submit handling without a browser.
global.FormData=class{constructor(form){this.fields=form.fields;}get(k){return this.fields[k]??null;}has(k){return Object.hasOwn(this.fields,k);}getAll(k){return this.fields[k]??[];}};
let Card;
global.customElements={get:()=>Card,define:(_name,cls)=>{Card=cls;}};
require('../custom_components/cycle_tracker/frontend/cycle-tracker-card.js');
const empty=()=>({periods:[],logs:{},settings:{cycle_length:28,period_length:5,show_fertility:false,automations:false}});
const records={alice:{profile:empty(),revision:0},bob:{profile:empty(),revision:0},charlie:{profile:empty(),revision:0}};
const grants={alice:[],bob:[],charlie:[]};
global.confirm=()=>true;
const summary=p=>({today:'2026-12-22',cycle_day:p.periods.length?13:null,cycle_length:28,period_length:5,days_until_period:p.periods.length?16:null,
  sample_count:0,cycle_range:null,intervals:[],durations:[],irregular_estimate:false,next_period:p.periods.length?'2027-01-07':null,next_period_end:p.periods.length?'2027-01-11':null,
  ovulation_estimate:null,fertile_start:null,fertile_end:null,status:p.periods.length?'tracking':'no_data'});
const hass=(id,language='pl')=>({user:{id},language,callWS:async msg=>{
  assert.equal(msg.user_id,undefined);
  if(msg.type==='cycle_tracker/save'){
    assert.equal(msg.save_protocol,1);assert.equal(typeof msg.reset_sharing,'boolean');
    assert.equal(msg.revision,records[id].revision);records[id]={profile:structuredClone(msg.profile),revision:msg.revision+1};
  }
  if(msg.type==='cycle_tracker/share'){
    if(msg.enabled){assert.ok(Object.hasOwn(records,msg.recipient_id));grants[id].push(msg.recipient_id);}
    else grants[id]=grants[id].filter(r=>r!==msg.recipient_id);
  }
  return structuredClone({...records[id],summary:summary(records[id].profile),automation_id:'demo',
    share_recipients:grants[id].map(r=>({id:r,name:r})),
    shared_forecasts:Object.entries(grants).filter(([owner,recipients])=>recipients.includes(id)).map(([owner])=>({name:owner,next_period:summary(records[owner].profile).next_period,days_until_period:summary(records[owner].profile).days_until_period}))});
}});
(async()=>{
  const card=new Card();card.setConfig({type:'custom:cycle-tracker-card'});card.hass=hass('alice');
  await new Promise(resolve=>setImmediate(resolve));
  assert.match(card.shadowRoot.innerHTML,/Zapisz miesiączkę/);
  assert.match(card.shadowRoot.innerHTML,/2026-12-22/);
  const p=structuredClone(card.state.profile);p.periods.push({start:'2026-12-10',end:'2026-12-14'});
  p.logs['2026-12-22']={flow:'none',mood:'good',pain:1,temperature:null,symptoms:[],note:'<img src=x onerror=alert(1)>'};
  await card.save(p);assert.equal(records.alice.profile.periods.length,1);
  // The hero displays only the estimate date in a normal cycle; delay is explicit.
  assert.match(card.shadowRoot.innerHTML,/<strong>16 dni<\/strong><p class="muted">7 sty 2027<\/p>/);
  assert.doesNotMatch(card.shadowRoot.innerHTML,/Cykl w toku|Cycle in progress/);
  const initialSummary=structuredClone(card.state.summary);
  Object.assign(card.state.summary,{status:'overdue',days_until_period:-3,next_period:'2026-12-19'});
  card.render();
  assert.match(card.shadowRoot.innerHTML,/<div class="eyebrow">Szacowane opóźnienie<\/div><strong>3 dni<\/strong><p class="muted">Przewidywany termin: 19 gru 2026<\/p>/);
  card.state.summary.days_until_period=-1;card.render();
  assert.match(card.shadowRoot.innerHTML,/<strong>1 dzień<\/strong>/);
  card.hass=hass('alice','en');card.render();
  assert.match(card.shadowRoot.innerHTML,/<div class="eyebrow">Estimated delay<\/div><strong>1 day<\/strong>/);
  card.hass=hass('alice','pl');
  Object.assign(card.state.summary,{status:'due',days_until_period:0,next_period:'2026-12-22'});card.render();
  assert.match(card.shadowRoot.innerHTML,/<strong>Przewidywana miesiączka dzisiaj<\/strong>/);
  assert.doesNotMatch(card.shadowRoot.innerHTML,/Szacowane opóźnienie/);
  Object.assign(card.state.summary,{status:'period',days_until_period:-1,next_period:'2026-12-21'});card.render();
  assert.match(card.shadowRoot.innerHTML,/<strong>Zapisana miesiączka<\/strong>/);
  assert.doesNotMatch(card.shadowRoot.innerHTML,/Szacowane opóźnienie|Przewidywany termin:/);
  card.state.summary=initialSummary;card.render();

  card.editor={kind:'journal'};card.render();
  assert.match(card.shadowRoot.innerHTML,/&lt;img src=x onerror=alert\(1\)&gt;/);
  assert.doesNotMatch(card.shadowRoot.innerHTML,/<img src=x/);
  assert.doesNotMatch(card.shadowRoot.innerHTML,/name="weight"/);
  const submit=async(id,fields)=>{card.submit({target:{id,fields},preventDefault(){}});await new Promise(resolve=>setImmediate(resolve));};
  const settings={cycle_length:"28",period_length:"5"};
  card.editor=null;card.tab='settings';card.render();
  assert.match(card.shadowRoot.innerHTML,/name="show_weight" /);
  assert.doesNotMatch(card.shadowRoot.innerHTML,/name="countdown_sensor" checked/);
  global.confirm=()=>false;
  await submit('settings-form',{...settings,countdown_sensor:'on'});
  assert.notEqual(records.alice.profile.settings.countdown_sensor,true);
  global.confirm=()=>true;
  await submit('settings-form',{...settings,countdown_sensor:'on'});
  assert.equal(records.alice.profile.settings.countdown_sensor,true);
  assert.match(card.shadowRoot.innerHTML,/Cycle Tracker days until period demo/);
  await submit('settings-form',settings);
  assert.equal(records.alice.profile.settings.countdown_sensor,false);

  await submit('settings-form',{...settings,show_weight:'on'});
  assert.equal(records.alice.profile.settings.show_weight,true);
  card.tab='calendar';card.editor={kind:'journal'};card.render();
  assert.match(card.shadowRoot.innerHTML,/name="weight"/);
  const journal={flow:'none',mood:'good',pain:'1',temperature:'',note:'Fictional',symptom:[]};
  await submit('journal-form',{...journal,weight:'64.25'});
  assert.equal(records.alice.profile.logs['2026-12-22'].weight_kg,64.25);
  assert.match(card.shadowRoot.innerHTML,/Waga: 64,25 kg/);
  card.tab='history';card.render();
  assert.match(card.shadowRoot.innerHTML,/Waga: 64,25 kg/);
  card.tab='settings';card.render();
  assert.match(card.shadowRoot.innerHTML,/name="weight_unit"/);
  await submit('settings-form',{...settings,show_weight:'on',weight_unit:'lb'});
  assert.equal(records.alice.profile.settings.weight_unit,'lb');
  assert.equal(records.alice.profile.logs['2026-12-22'].weight_kg,64.25);
  card.tab='history';card.render();
  assert.match(card.shadowRoot.innerHTML,/Waga: 141,65 lb/);
  card.tab='calendar';card.editor={kind:'journal'};card.render();
  assert.match(card.shadowRoot.innerHTML,/name="weight"[^>]+value="141\.65"/);
  await submit('journal-form',{...journal,weight:'141.65'});
  assert.equal(records.alice.profile.logs['2026-12-22'].weight_kg,64.25);
  await submit('journal-form',{...journal,weight:'145.25'});
  const converted=records.alice.profile.logs['2026-12-22'].weight_kg;
  assert.ok(Math.abs(converted-145.25*0.45359237)<0.00001);
  card.tab='settings';await submit('settings-form',{...settings,show_weight:'on',weight_unit:'kg'});
  card.tab='calendar';card.editor={kind:'journal'};card.render();
  assert.match(card.shadowRoot.innerHTML,/name="weight"[^>]+value="65\.88"/);
  await submit('journal-form',{...journal,weight:'65.88'});
  assert.equal(records.alice.profile.logs['2026-12-22'].weight_kg,converted);
  await submit('journal-form',{...journal,weight:'64.25'});
  card.tab='settings';card.render();await submit('settings-form',settings);
  assert.equal(records.alice.profile.settings.show_weight,false);
  card.tab='calendar';card.editor={kind:'journal'};card.render();
  assert.doesNotMatch(card.shadowRoot.innerHTML,/name="weight"|64,25 kg/);
  await submit('journal-form',{...journal,pain:'2'});
  assert.equal(records.alice.profile.logs['2026-12-22'].weight_kg,64.25);
  card.tab='settings';await submit('settings-form',{...settings,show_weight:'on'});
  card.tab='calendar';card.editor={kind:'journal'};card.render();
  assert.match(card.shadowRoot.innerHTML,/name="weight"[^>]+value="64\.25"/);
  await submit('journal-form',{...journal,weight:''});
  assert.equal(records.alice.profile.logs['2026-12-22'].weight_kg,null);
  // Temperature is independent of the weight preference.
  await submit('journal-form',{...journal,temperature:'36.57'});
  assert.equal(records.alice.profile.logs['2026-12-22'].temperature,36.57);
  card.tab='settings';card.render();
  assert.match(card.shadowRoot.innerHTML,/name="temperature_unit"/);
  await submit('settings-form',{...settings,show_weight:'on',weight_unit:'kg',temperature_unit:'f'});
  assert.equal(records.alice.profile.settings.weight_unit,'kg');
  assert.equal(records.alice.profile.settings.temperature_unit,'f');
  card.tab='calendar';card.editor={kind:'journal'};card.render();
  assert.match(card.shadowRoot.innerHTML,/Temperatura \(°F, opcjonalnie\)/);
  assert.match(card.shadowRoot.innerHTML,/name="temperature"[^>]+value="97\.83"/);
  await submit('journal-form',{...journal,temperature:'97.83'});
  assert.equal(records.alice.profile.logs['2026-12-22'].temperature,36.57);
  await submit('journal-form',{...journal,temperature:'98.17'});
  const convertedTemp=records.alice.profile.logs['2026-12-22'].temperature;
  assert.ok(Math.abs(convertedTemp-(98.17-32)*5/9)<0.0001);
  card.tab='settings';await submit('settings-form',{...settings,show_weight:'on',weight_unit:'kg',temperature_unit:'c'});
  card.tab='calendar';card.editor={kind:'journal'};card.render();
  assert.match(card.shadowRoot.innerHTML,/name="temperature"[^>]+value="36\.76"/);
  await submit('journal-form',{...journal,temperature:'36.76'});
  assert.equal(records.alice.profile.logs['2026-12-22'].temperature,convertedTemp);
  await submit('journal-form',{...journal,temperature:''});
  assert.equal(records.alice.profile.logs['2026-12-22'].temperature,null);

  card.editor=null;card.tab='history';card.render();assert.match(card.shadowRoot.innerHTML,/Zapisane miesiączki · 1/);
  // Completed cycles only: omit the oldest interval and the current cycle.
  card.state.profile.periods=Array.from({length:8},(_,i)=>({start:'2025-'+String(i+1).padStart(2,'0')+'-01',end:'2025-'+String(i+1).padStart(2,'0')+'-05'}));
  Object.assign(card.state.summary,{intervals:[28,31,30,31,30,31],cycle_range:[28,31]});
  card.render();
  assert.match(card.shadowRoot.innerHTML,/Początek cyklu/);
  assert.match(card.shadowRoot.innerHTML,/<time datetime="2025-02-01" title="1 lut 2025">01\.02<\/time>/);
  assert.match(card.shadowRoot.innerHTML,/<time datetime="2025-07-01"/);
  assert.doesNotMatch(card.shadowRoot.innerHTML,/<time datetime="2025-0[18]-01"/);
  assert.equal((card.shadowRoot.innerHTML.match(/<time datetime=/g)||[]).length,6);
  card.tab='settings';card.render();assert.match(card.shadowRoot.innerHTML,/Eksport JSON/);
  card.hass=hass('bob','en');await new Promise(resolve=>setImmediate(resolve));
  assert.equal(card.state.profile.periods.length,0);assert.match(card.shadowRoot.innerHTML,/Log a period to see your cycle/);
  assert.doesNotMatch(card.shadowRoot.innerHTML,/alert\(1\)/);
  assert.equal(window.customCards[0].type,'cycle-tracker-card');
  // Partner view is granted to exactly one account and contains no journal.
  card.hass=hass('alice');await new Promise(resolve=>setImmediate(resolve));
  card.tab='settings';card.render();
  assert.match(card.shadowRoot.innerHTML,/Udostępnij prognozę innemu użytkownikowi HA/);
  assert.match(card.shadowRoot.innerHTML,/name="recipient"/);
  await submit('share-form',{recipient:'bob'});
  assert.deepEqual(grants.alice,['bob']);
  card.hass=hass('bob','en');await new Promise(resolve=>setImmediate(resolve));
  assert.match(card.shadowRoot.innerHTML,/Shared forecasts/);
  assert.match(card.shadowRoot.innerHTML,/alice/);
  assert.match(card.shadowRoot.innerHTML,/<strong>16 days<\/strong>/);
  assert.doesNotMatch(card.shadowRoot.innerHTML,/Fictional/);
  card.setConfig({type:'custom:cycle-tracker-card',view:'shared'});
  assert.match(card.shadowRoot.innerHTML,/<h1>Period forecast<\/h1>/);
  assert.match(card.shadowRoot.innerHTML,/<strong>16 days<\/strong>/);
  assert.doesNotMatch(card.shadowRoot.innerHTML,/data-action="add-period"|data-action="journal"|data-tab="history"|data-action="share-copy"|Your HA account ID|Read only|<h3>alice<\/h3>/);
  card.setConfig({type:'custom:cycle-tracker-card',view:'shared',title:'Partner <cycle>'});
  assert.match(card.shadowRoot.innerHTML,/<h1>Partner &lt;cycle&gt;<\/h1>/);
  const toggleShareSettings=()=>card.click({target:{closest:selector=>selector==='button[data-action]'?({dataset:{action:'share-settings'}}):null}});
  toggleShareSettings();
  assert.match(card.shadowRoot.innerHTML,/aria-expanded="true"/);
  assert.match(card.shadowRoot.innerHTML,/Your HA account ID: <span class="code">bob<\/span>/);
  assert.match(card.shadowRoot.innerHTML,/data-action="share-copy"/);
  toggleShareSettings();
  assert.doesNotMatch(card.shadowRoot.innerHTML,/data-action="share-copy"|Your HA account ID/);
  card.state.shared_forecasts.push({name:'second',next_period:'2027-01-02',days_until_period:11});
  card.render();
  assert.match(card.shadowRoot.innerHTML,/<h3>alice<\/h3>/);
  assert.match(card.shadowRoot.innerHTML,/<h3>second<\/h3>/);
  toggleShareSettings();
  card.hass=hass('charlie','en');await new Promise(resolve=>setImmediate(resolve));
  assert.doesNotMatch(card.shadowRoot.innerHTML,/data-action="share-copy"|Your HA account ID|<h3>alice<\/h3>/);
  assert.match(card.shadowRoot.innerHTML,/No forecasts shared with this account/);
  assert.doesNotMatch(card.shadowRoot.innerHTML,/<strong>16 days<\/strong>/);
  card.setConfig({type:'custom:cycle-tracker-card'});
  card.hass=hass('alice');await new Promise(resolve=>setImmediate(resolve));
  await card.changeSharing('bob',false);
  card.hass=hass('bob','en');await new Promise(resolve=>setImmediate(resolve));
  assert.doesNotMatch(card.shadowRoot.innerHTML,/<strong>16 days<\/strong>/);
  console.log('Frontend smoke passed: countdown and delay, render, escaping, WebSocket save, optional weight, kg/lb and °C/°F conversion, hidden-value preservation, account switch, EN/PL.');
})().catch(err=>{console.error(err);process.exitCode=1;});
