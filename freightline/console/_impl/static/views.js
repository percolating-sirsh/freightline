import {esc, money, date, tag} from './api.js';
/** @param {string[]} headers @param {string[]} rows @returns {string} */
function table(headers, rows) {
  if (!rows.length) return '<div class="empty-state">Nothing here. This queue is clear.</div>';
  return `<table><thead><tr>${headers.map(item=>`<th>${item}</th>`).join('')}</tr></thead><tbody>${rows.join('')}</tbody></table>`;
}
/** @param {string} id @param {string} label @returns {string} */
function link(id,label) { return `<button class="ref-button" data-shipment="${esc(id)}">${esc(label)} ↗</button>`; }
/** @param {import('./api.js').Shipment[]} rows @returns {string} */
export function manifest(rows) {
  return table(['SHIPMENT / CARGO','CORRIDOR','STATE / PROGRESS','ETA'], rows.map(item=>`<tr><td>${link(item.id,item.reference)}<small>${esc(item.cargo)}</small></td><td class="route">${esc(item.origin)} <b>→</b> ${esc(item.destination)}<small>${esc(item.carrier)}</small></td><td>${tag(item.status)}<div class="progress-track" aria-label="${item.progress}% journey progress"><i style="width:${item.progress}%"></i></div></td><td>${esc(date(item.eta))}<small>${item.temperature_c}°C · ${money(item.value_minor)}</small></td></tr>`));
}
/** @param {import('./api.js').Incident[]} rows @param {import('./api.js').Principal} user @returns {string} */
export function incidents(rows,user) {
  return table(['EXCEPTION','PRIORITY','OWNER / STATE'], rows.map(item=>`<tr><td>${link(item.shipment_id,item.title)}<small>${esc(item.description)}</small></td><td>${tag(item.severity)}<small>${date(item.created_at)}</small></td><td>${esc(item.owner)} ${tag(item.state)}${user.role==='viewer'?'':editIncident(item)}</td></tr>`));
}
/** @param {import('./api.js').Incident} item @returns {string} */
function editIncident(item) {
  return `<form class="incident-edit" data-incident="${esc(item.id)}" data-version="${item.version}"><input name="owner" aria-label="Exception owner" value="${esc(item.owner)}" required maxlength="80"><select name="state" aria-label="Exception state">${(item.state==='resolved'?['resolved']:['open','investigating','resolved']).map(state=>`<option ${state===item.state?'selected':''}>${state}</option>`).join('')}</select><button>SAVE ↗</button></form>`;
}
/** @param {import('./api.js').Approval[]} rows @param {import('./api.js').Principal} user @returns {string} */
export function approvals(rows,user) {
  return table(['REQUEST / REASON','VALUE','DECISION'], rows.map(item=>`<tr><td>${link(item.shipment_id,item.kind.toUpperCase())}<small>${esc(item.reason)}</small><small>Requested by ${esc(item.submitted_by)}</small></td><td>${money(item.amount_minor)}<small>${date(item.created_at)}</small></td><td>${tag(item.state)}${decision(item,user)}</td></tr>`));
}
/** @param {import('./api.js').Approval} item @param {import('./api.js').Principal} user @returns {string} */
function decision(item,user) {
  if(item.state!=='pending'||user.role!=='manager') return '';
  if(item.submitted_by===user.id) return '<small>Independent manager required.</small>';
  return `<div class="row-actions">${['approved','rejected'].map(value=>`<button data-decision="${value}" data-approval="${esc(item.id)}" data-version="${item.version}">${value==='approved'?'APPROVE':'REJECT'}</button>`).join('')}</div>`;
}
/** @param {import('./api.js').AuditEvent[]} rows @returns {string} */
export function audit(rows) {
  return table(['WHEN / ACTOR','ACTION','RECORD'], rows.map(item=>`<tr><td>${date(item.occurred_at)}<small>${esc(item.actor)}</small></td><td>${esc(item.action)}<small>${link(item.shipment_id,item.shipment_id)}</small></td><td class="audit-detail">${esc(item.detail)}<small>TRACE ${esc(item.request_id)}</small></td></tr>`));
}
