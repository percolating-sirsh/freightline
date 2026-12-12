import {api,esc} from './api.js';
import {manifest,incidents,approvals,audit} from './views.js';
import {detail} from './detail.js';
/** @param {string} selector @returns {HTMLElement} */
const $ = selector => document.querySelector(selector);
/** @type {{user:import('./api.js').Principal|null,view:string,selected:string|null,revision:number}} */
const state={user:null,view:'manifest',selected:null,revision:0};
const emptyBrief=$('#case-brief').innerHTML;
/** @param {string} message @param {boolean} error @returns {void} */
function notice(message,error=false) { $('#message').textContent=message;$('#message').className=error?'error':'';$('#message').hidden=!message; }
/** @param {Error} error @returns {void} */
function failure(error) { notice(error.message,true); if(error.status===401) showSession(null); }
/** @param {import('./api.js').Principal|null} user @returns {void} */
function showSession(user) {
  state.user=user;
  $('#login').hidden=Boolean(user);$('#workspace').hidden=!user;
  $('#session').innerHTML=user?`<span>${esc(user.name)} / <b>${esc(user.role.toUpperCase())}</b></span><button id="logout">SIGN OUT ↗</button>`:'<span class="small-label">SECURE OPERATIONS ACCESS</span>';
  if(!user) {state.selected=null;$('#case-brief').innerHTML=emptyBrief;$('#urgent-count').textContent='—';}
}
/** @returns {Promise<void>} */
async function loadView() {
  if(!state.user) return;
  const revision=++state.revision;
  const view=state.view;
  const labels={manifest:['SHIPMENT REGISTER','THE MANIFEST'],incidents:['TRIAGE & OWNERSHIP','EXCEPTIONS'],approvals:['INDEPENDENT REVIEW','APPROVALS'],audit:['IMMUTABLE ACTIVITY','AUDIT TRAIL']};
  $('#view-kicker').textContent=labels[view][0];$('#view-title').innerHTML=`${labels[view][1]}<span>.</span>`;
  $('#filter-form').hidden=view!=='manifest';
  document.querySelectorAll('[data-view]').forEach(button=>button.classList.toggle('active',button.dataset.view===view));
  $('#view-content').innerHTML='<div class="loading">READING NETWORK RECORDS…</div>';
  const query=new URLSearchParams({q:$('#search').value,status:$('#status-filter').value});
  const [data,queue]=await Promise.all([api(view==='manifest'?`/shipments?${query}`:`/${view}`),api('/incidents')]);
  if(revision!==state.revision) return;
  const rows=data[{manifest:'shipments',incidents:'incidents',approvals:'approvals',audit:'events'}[view]];
  const render={manifest,incidents,approvals,audit}[view];
  $('#view-content').innerHTML=render(rows,state.user);
  $('#record-count').textContent=`${String(rows.length).padStart(2,'0')} RECORDS`;
  $('#urgent-count').textContent=String(queue.incidents.filter(item=>item.state!=='resolved').length).padStart(2,'0');
  $('#network-status').textContent='CONNECTED TO API';
  if(view==='manifest'&&!state.selected&&rows.length) await loadDetail(rows[0].id);
}
/** @param {string} id @param {boolean} scroll @returns {Promise<void>} */
async function loadDetail(id,scroll=false) {
  state.selected=id;
  const data=await api(`/shipments/${encodeURIComponent(id)}`);
  if(state.selected!==id) return;
  $('#case-brief').innerHTML=detail(data,state.user);
  if(scroll&&window.innerWidth<800) $('#case-brief').scrollIntoView({behavior:'smooth'});
}
/** @param {HTMLElement} control @param {function():Promise<void>} action @returns {Promise<void>} */
async function execute(control,action) {
  const buttons=control.matches('button')?[control]:Array.from(control.querySelectorAll('button'));
  buttons.forEach(button=>button.disabled=true);
  try {await action();} catch(error) {failure(error);} finally {buttons.forEach(button=>button.disabled=false);}
}
/** @param {string} message @returns {Promise<void>} */
async function updated(message) {
  notice(message);await loadView();if(state.selected) await loadDetail(state.selected);
}
/** @param {HTMLFormElement} form @returns {Promise<void>} */
async function createRecord(form) {
  const values=Object.fromEntries(new FormData(form));
  const shipment_id=form.dataset.shipment;
  const incident=form.dataset.create==='incident';
  const body=incident?{shipment_id,...values}:{shipment_id,kind:values.kind,reason:values.reason,amount_minor:Math.round(Number(values.amount)*100)};
  await api(incident?'/incidents':'/approvals','POST',body);
  await updated(incident?'Exception recorded. The audit trail has been updated.':'Approval requested. An independent manager can now decide.');
}
/** @param {SubmitEvent} event @returns {Promise<void>} */
async function submit(event) {
  event.preventDefault();const form=event.target;
  await execute(form,async()=>{
    if(form.id==='login-form') {
      const values=Object.fromEntries(new FormData(form));
      const result=await api('/session','POST',{username:values.email,password:values.password});
      showSession(result.user);notice('');await loadView();return;
    }
    if(form.id==='filter-form') {await loadView();return;}
    if(form.dataset.create) {await createRecord(form);return;}
    if(form.dataset.incident) {
      await api(`/incidents/${encodeURIComponent(form.dataset.incident)}`,'PATCH',{...Object.fromEntries(new FormData(form)),version:Number(form.dataset.version)});
      await updated('Exception updated. Ownership and state are recorded.');
    }
  });
}
/** @param {MouseEvent} event @returns {Promise<void>} */
async function click(event) {
  const button=event.target.closest('button');if(!button||button.type==='submit'&&button.closest('form')) return;
  await execute(button,async()=>{
    if(button.dataset.view) {state.view=button.dataset.view;await loadView();}
    if(button.dataset.shipment) await loadDetail(button.dataset.shipment,true);
    if(button.id==='close-brief') {state.selected=null;$('#case-brief').innerHTML=emptyBrief;}
    if(button.id==='refresh') {await loadView();if(state.selected) await loadDetail(state.selected);}
    if(button.id==='logout') {await api('/session','DELETE');state.revision++;showSession(null);notice('Signed out.');}
    if(button.dataset.decision) {
      await api(`/approvals/${encodeURIComponent(button.dataset.approval)}/decision`,'POST',{version:Number(button.dataset.version),decision:button.dataset.decision});
      await updated(`Request ${button.dataset.decision}. Decision recorded in the audit trail.`);
    }
  });
}
/** @returns {Promise<void>} */
async function start() {
  $('#account-select').innerHTML=['operator','manager','viewer','outsider'].map(role=>`<option value="${role}">${role.toUpperCase()} / ${role==='outsider'?'SOUTH TENANT':'NORTH TENANT'}</option>`).join('');
  $('#login-form [name=password]').value='freightline';$('#demo-password').textContent='Demo password: freightline · Seeded demonstration accounts';
  $('#status-filter').innerHTML+=['on_time','at_risk','held','delivered'].map(status=>`<option value="${status}">${status.replaceAll('_',' ').toUpperCase()}</option>`).join('');
  document.addEventListener('submit',submit);document.addEventListener('click',click);
  try {const session=await api('/session');showSession(session.user);await loadView();}
  catch(error) {showSession(null);if(error.status!==401) failure(error);}
}

start();
