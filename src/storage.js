/* Browser persistence adapter. IndexedDB preferred; legacy localStorage is read as fallback. */
const WorldStorage=(()=>{
 let db=null,queue=Promise.resolve();
 const key='luminar.workspace.v1';
 function open(){return new Promise((resolve,reject)=>{if(!globalThis.indexedDB){reject(Error('IndexedDB unavailable'));return;}const r=indexedDB.open('DnDWorldTracker',1);r.onupgradeneeded=()=>{r.result.createObjectStore('workspaces')};r.onerror=()=>reject(r.error);r.onblocked=()=>reject(Error('Storage blocked by another tab'));r.onsuccess=()=>{db=r.result;db.onversionchange=()=>{db.close();db=null};resolve(db)}})}
 function tx(mode,act){return new Promise((resolve,reject)=>{const t=db.transaction('workspaces',mode);const r=act(t.objectStore('workspaces'));t.oncomplete=()=>resolve(r.result);t.onerror=()=>reject(t.error??r.error);t.onabort=()=>reject(t.error??Error('Storage transaction aborted'))})}
 async function load(){try{await open();const data=await tx('readonly',s=>s.get(key));if(data!==undefined)return {raw:data,kind:'IndexedDB'};}catch(e){db=null;}try{const raw=localStorage.getItem(key);return {raw:raw?JSON.parse(raw):null,kind:db?'IndexedDB':'localStorage'};}catch(e){return {raw:null,kind:db?'IndexedDB':'unavailable',error:e};}}
 function save(snapshot){const value=JSON.parse(JSON.stringify(snapshot));const task=queue.catch(()=>{}).then(async()=>{if(db){await tx('readwrite',s=>s.put(value,key));return 'IndexedDB';}localStorage.setItem(key,JSON.stringify(value));return 'localStorage'});queue=task;return task;}
 async function loadCompendium(){if(db)return await tx('readonly',s=>s.get('luminar.compendium.v1'))??{};try{return JSON.parse(localStorage.getItem('luminar.compendium.v1')||'{}')}catch(e){return {}}}
async function saveCompendium(value){if(db){await tx('readwrite',s=>s.put(value,'luminar.compendium.v1'));return;}localStorage.setItem('luminar.compendium.v1',JSON.stringify(value));}
return {load,save,loadCompendium,saveCompendium};})();
