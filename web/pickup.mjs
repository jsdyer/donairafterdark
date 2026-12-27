export const days = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
export function localNow(now = new Date()) {
  const options = {timeZone:'America/Halifax', year:'numeric', month:'2-digit', day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'};
  const parts = Object.fromEntries(new Intl.DateTimeFormat('en-CA',options).formatToParts(now).map(p=>[p.type,p.value]));
  return {date:parts.year+'-'+parts.month+'-'+parts.day,time:parts.hour+':'+parts.minute};
}
export function validDay(date) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) return false;
  const instant = new Date(date+'T12:00:00Z');
  return !Number.isNaN(+instant) && instant.toISOString().slice(0,10)===date;
}
export function realHalifaxTime(date,time) {
  if (!validDay(date) || !/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(time)) return false;
  // Halifax alternates between Atlantic standard and daylight offsets.
  return [3,4].some(hours=>{
    const instant = new Date(Date.parse(date+'T'+time+':00Z')+hours*3600000);
    const actual=localNow(instant);
    return actual.date===date && actual.time===time;
  });
}

// Prices are integer cents. Never substitute zero for an unknown price or portion.
export function orderTotals(subtotal, tax) {
  if (subtotal === null) return {subtotal:null, hst:null, total:null};
  if (!Number.isSafeInteger(subtotal) || subtotal < 0) throw new Error('Invalid subtotal');
  const hst = Math.round(subtotal * 14 / 100);
  return {subtotal, hst, total:subtotal + (tax ? hst : 0)};
}

// Only a chosen Halifax date and local time move between dish pages.
export function pickupTime(hash) {
  const values = new URLSearchParams(hash.replace(/^#/, ''));
  const date = values.get('pickup'), time = values.get('time');
  return values.size === 2 && date >= '2025-04-01' && realHalifaxTime(date, time) ? {date,time} : null;
}

export function pickupLink(link, route, date, time) {
  link.hidden = !(date >= '2025-04-01' && realHalifaxTime(date, time));
  if (!link.hidden) link.href = route+'#'+new URLSearchParams({pickup:date,time});
  else link.removeAttribute('href');
}
