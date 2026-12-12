import {esc,money,date,tag} from './api.js';
/** @param {import('./api.js').Detail} data @param {import('./api.js').Principal} user @returns {string} */
export function detail(data,user) {
  const item=data.shipment;
  return `<span class="eyebrow">CASE BRIEF / SHIPMENT RECORD</span><div class="brief-heading"><h2>${esc(item.reference)}</h2><button id="close-brief" aria-label="Close case brief">×</button></div>${tag(item.status)}<div class="brief-route"><span>${esc(item.origin)}</span><span>→</span><span>${esc(item.destination)}</span></div><dl class="facts"><div><dt>Cargo</dt><dd>${esc(item.cargo)}</dd></div><div><dt>Carrier</dt><dd>${esc(item.carrier)}</dd></div><div><dt>Arrival</dt><dd>${date(item.eta)}</dd></div><div><dt>Value at risk</dt><dd>${money(item.value_minor)}</dd></div><div><dt>Temperature</dt><dd>${item.temperature_c}°C</dd></div><div><dt>Journey</dt><dd>${item.progress}% complete</dd></div></dl>${exceptionList(data)}${approvalList(data)}${user.role==='viewer'?'<div class="brief-section"><p>Viewer session · read-only access</p></div>':forms(item.id)}${timeline(data)}`;
}
/** @param {import('./api.js').Detail} data @returns {string} */
function exceptionList(data) {
  return `<section class="brief-section"><h3>EXCEPTIONS / ${data.incidents.length}</h3>${data.incidents.length?`<ul>${data.incidents.map(item=>`<li>${tag(item.severity)} <strong>${esc(item.title)}</strong><p>${esc(item.description)}</p><small>${esc(item.owner)} / ${esc(item.state)}</small></li>`).join('')}</ul>`:'<p>No exceptions recorded.</p>'}</section>`;
}
/** @param {import('./api.js').Detail} data @returns {string} */
function approvalList(data) {
  return `<section class="brief-section"><h3>APPROVALS / ${data.approvals.length}</h3>${data.approvals.length?`<ul>${data.approvals.map(item=>`<li>${tag(item.state)} ${esc(item.kind)} · ${money(item.amount_minor)}<small>${esc(item.reason)}</small></li>`).join('')}</ul>`:'<p>No approval requests.</p>'}</section>`;
}
/** @param {string} id @returns {string} */
function forms(id) {
  return `<section class="brief-section"><h3>TAKE ACTION ↗</h3><details><summary>+ Record an exception</summary><form data-create="incident" data-shipment="${esc(id)}"><label>Title<input name="title" required minlength="3" maxlength="120"></label><label>Severity<select name="severity"><option>medium</option><option>critical</option><option>high</option><option>low</option></select></label><label>Details<textarea name="description" required minlength="3" maxlength="2000"></textarea></label><button class="primary">RECORD EXCEPTION ↗</button></form></details><details><summary>+ Request approval</summary><form data-create="approval" data-shipment="${esc(id)}"><label>Request type<select name="kind"><option value="reroute">Reroute</option><option value="compensation">Compensation</option></select></label><label>Amount / GBP<input name="amount" type="number" step="0.01" min="0.01" max="1000000" required></label><label>Reason<textarea name="reason" required minlength="3" maxlength="2000"></textarea></label><button class="primary">SUBMIT FOR APPROVAL ↗</button><small>Requires an independent manager decision.</small></form></details></section>`;
}
/** @param {import('./api.js').Detail} data @returns {string} */
function timeline(data) {
  return `<section class="brief-section"><h3>CHAIN OF EVENTS</h3>${data.timeline.length?`<ul>${data.timeline.map(item=>`<li><small>${date(item.occurred_at)} / ${esc(item.actor)}</small><strong>${esc(item.action)}</strong><p>${esc(item.detail)}</p></li>`).join('')}</ul>`:'<p>No events recorded.</p>'}</section>`;
}
