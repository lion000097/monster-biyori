// Fallback for a local launcher whose origin cannot use the Cache API.
// Art goes in IndexedDB so it does not consume the player's save storage.
function bankCache38(value){
 return new Promise(resolve=>{
  let open;
  try{open=indexedDB.open('monster-biyori-launcher-art',1)}catch{resolve(null);return}
  open.onupgradeneeded=()=>open.result.createObjectStore('banks');
  open.onerror=open.onblocked=()=>resolve(null);
  open.onsuccess=()=>{
   const db=open.result;
   try{
    const txn=db.transaction('banks',value===undefined?'readonly':'readwrite'),store=txn.objectStore('banks');
    const req=value===undefined?store.get(key):store.put(value,key);
    txn.oncomplete=()=>{db.close();resolve(req.result)};
    txn.onerror=txn.onabort=()=>{db.close();resolve(null)};
   }catch{db.close();resolve(null)}
  };
 });
}
