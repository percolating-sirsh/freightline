/** @typedef {{id:string,name:string,role:string,tenant_id:string}} Principal */
/** @typedef {{id:string,reference:string,origin:string,destination:string,carrier:string,cargo:string,status:string,eta:string,progress:number,temperature_c:number,value_minor:number,version:number}} Shipment */
/** @typedef {{id:string,shipment_id:string,title:string,severity:string,state:string,owner:string,description:string,created_at:string,version:number}} Incident */
/** @typedef {{id:string,shipment_id:string,kind:string,amount_minor:number,reason:string,submitted_by:string,state:string,created_at:string,version:number}} Approval */
/** @typedef {{id:string,shipment_id:string,actor:string,action:string,detail:string,occurred_at:string,request_id:string}} AuditEvent */
/** @typedef {{shipment:Shipment,incidents:Incident[],approvals:Approval[],timeline:AuditEvent[]}} Detail */
/** Fetch a same-origin authenticated JSON resource. @param {string} path @param {string} method @param {object|null} body @returns {Promise<object>} */
export async function api(path, method = 'GET', body = null) {
  const response = await fetch(`/api${path}`, {method, credentials:'same-origin', headers:body ? {'Content-Type':'application/json'} : {}, body:body ? JSON.stringify(body) : undefined});
  const data = await response.json();
  if (!response.ok) {
    const error = new Error(data.message || `Request failed (${response.status})`);
    error.status = response.status;
    throw error;
  }
  return data;
}
/** Escape untrusted content for markup. @param {unknown} value @returns {string} */
export function esc(value) { return String(value ?? '').replace(/[&<>"']/g, character => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[character])); }
/** @param {number} amount @returns {string} */
export function money(amount) { return new Intl.NumberFormat('en-GB',{style:'currency',currency:'GBP',maximumFractionDigits:2}).format(amount/100); }
/** @param {string} value @returns {string} */
export function date(value) { return new Date(value).toLocaleString('en-GB',{day:'2-digit',month:'short',hour:'2-digit',minute:'2-digit',timeZone:'UTC'})+' UTC'; }
/** @param {string} state @returns {string} */
export function tag(state) { return `<span class="tag ${esc(state)}">${esc(state.replaceAll('_',' '))}</span>`; }
