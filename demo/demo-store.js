'use strict';
(function(root){
const KEY='abarrotes-guzman-demo-v1',SESSION='abarrotes-guzman-perfil-v1';
const profiles=[{id:1,name:'Flavio Guzmán',username:'flavio',role:'owner'},{id:2,name:'Empleado de demostración',username:'empleado',role:'employee'}];
const samples=[["AB001", "Arroz a granel", "Granos", "kg", 2300, 3200, 25000, 5000, "Distribuidora del Centro", ""], ["AB002", "Frijol pinto", "Granos", "kg", 3100, 4400, 18000, 5000, "Distribuidora del Centro", ""], ["AB003", "Azúcar estándar", "Granos", "kg", 2200, 3000, 3500, 5000, "Mayoreo La Bodega", ""], ["AB004", "Leche entera 1 L", "Lácteos", "pieza", 2400, 2900, 18000, 6000, "Lácteos del Valle", ""], ["AB005", "Aceite vegetal 1 L", "Despensa", "pieza", 3200, 4200, 20000, 5000, "Mayoreo La Bodega", ""], ["AB006", "Atún en agua 140 g", "Enlatados", "pieza", 1600, 2200, 24000, 8000, "Mayoreo La Bodega", ""], ["AB007", "Agua natural 1 L", "Bebidas", "pieza", 700, 1200, 36000, 12000, "Bebidas Occidente", ""], ["AB008", "Jabón de lavandería", "Limpieza", "pieza", 1400, 2000, 4000, 6000, "Mayoreo La Bodega", ""], ["AB009", "Lenteja a granel", "Granos", "kg", 2800, 4000, 12000, 3000, "Distribuidora del Centro", ""], ["AB010", "Galletas de avena", "Botanas", "pieza", 1600, 2300, 15000, 5000, "Dulces y Más", ""]];
const copy=v=>JSON.parse(JSON.stringify(v));
function seed(){const now=new Date().toISOString();const products=samples.map((p,i)=>Object.fromEntries(['id','code','name','category','unit','cost','price','stock','minimum','supplier','expiry','active'].map((k,j)=>[k,[i+1,...p,1][j]])));return {version:1,products,sales:[],movements:products.map(p=>({id:p.id,created:now,product_id:p.id,user_id:1,kind:'inicial',quantity:p.stock,balance:p.stock,note:'Inventario ficticio de demostración',sale_id:null})),nextProduct:11,nextSale:1,nextMovement:11}}
function createStore(storage,sessionStorage,locks){
 function save(data){try{storage.setItem(KEY,JSON.stringify(data))}catch{throw Error('No se pudieron guardar los datos. El almacenamiento está lleno o bloqueado. La operación no se registró.')}}
 function read(){let raw;try{raw=storage.getItem(KEY)}catch{throw Error('El navegador bloqueó el almacenamiento. Permite guardar datos para usar la demo.')}if(raw===null){const d=seed();save(d);return d}try{const d=JSON.parse(raw);if(d.version!==1||!Array.isArray(d.products)||!Array.isArray(d.sales)||!Array.isArray(d.movements)||![d.nextProduct,d.nextSale,d.nextMovement].every(Number.isSafeInteger))throw Error();return d}catch{throw Error('Los datos locales no se pueden leer. Usa Restablecer demostración para comenzar nuevamente.')}}
 function current(){const role=sessionStorage.getItem(SESSION);const user=profiles.find(p=>p.role===role);if(!user)throw Error('Selecciona un perfil para entrar.');return copy(user)}
 function owner(u){if(u.role!=='owner')throw Error('Esta función está disponible en el perfil de dueño.');}
 function text(v,label,max=120,required=true){if(typeof v!=='string'||v.trim().length>max||(required&&!v.trim()))throw Error(label+': revisa el campo.');return v.trim()}
 function scaled(v,places,label,positive=false){const s=String(v??'').trim();if(!/^\d+(\.\d+)?$/.test(s))throw Error(label+': introduce un número válido.');const [whole,dec='']=s.split('.');if(dec.length>places&&/[1-9]/.test(dec.slice(places)))throw Error(label+': demasiados decimales.');const n=Number(whole)*10**places+Number(dec.slice(0,places).padEnd(places,'0'));if(!Number.isSafeInteger(n)||n>10000000*10**places||(positive&&n<=0))throw Error(label+': cantidad fuera de rango.');return n}
 function quantity(v,unit,positive=true){const n=scaled(v,3,'Cantidad',positive);if(unit==='pieza'&&n%1000)throw Error('Los productos por pieza requieren cantidades enteras.');return n}
 function product(d,id){const p=d.products.find(p=>p.id===Number(id)&&p.active);if(!p)throw Error('Producto no disponible.');return p}
 function movement(d,p,u,kind,q,note,saleId=null){d.movements.push({id:d.nextMovement++,created:new Date().toISOString(),product_id:p.id,user_id:u.id,kind,quantity:q,balance:p.stock,note,sale_id:saleId})}
 function snapshot(d,u){return {user:u,csrf:'demo',products:d.products.filter(p=>p.active).sort((a,b)=>a.name.localeCompare(b.name)).map(p=>{const v=copy(p);if(u.role!=='owner')delete v.cost;return v}),sales:copy(d.sales).reverse(),movements:d.movements.slice().reverse().map(m=>{const p=d.products.find(p=>p.id===m.product_id);return {...m,name:p.name,code:p.code,unit:p.unit,actor:profiles.find(u=>u.id===m.user_id)?.name||'Perfil demo'}})}}
 function run(path,input){const [action,query='']=path.split('?');if(action==='reset'){save(seed());return {ok:true}}
 if(action==='login'){const profile=profiles.find(p=>p.role===input.role);if(!profile)throw Error('Selecciona un perfil válido.');read();sessionStorage.setItem(SESSION,profile.role);return {user:copy(profile),csrf:'demo'}}
 if(action==='logout'){sessionStorage.removeItem(SESSION);return {ok:true}}
 const user=current(),d=read();if(action==='state')return snapshot(d,user);if(action==='receipt'){const r=d.sales.find(s=>s.id===Number(new URLSearchParams(query).get('id')));if(!r)throw Error('Ticket no encontrado.');return copy(r)}
 const data=input||{};let result={ok:true};
 if(action==='products'){
 owner(user);if(!['pieza','kg'].includes(data.unit))throw Error('Unidad inválida.');
 const values={code:text(data.code,'Código',30).toUpperCase(),name:text(data.name,'Nombre'),category:text(data.category,'Categoría',50),unit:data.unit,cost:scaled(data.cost,2,'Costo'),price:scaled(data.price,2,'Precio',true),minimum:quantity(data.minimum??0,data.unit,false),supplier:text(data.supplier??'','Proveedor',100,false),expiry:text(data.expiry??'','Caducidad',10,false)};
 if(values.expiry&&(!/^\d{4}-\d{2}-\d{2}$/.test(values.expiry)||!Number.isFinite(Date.parse(values.expiry))||new Date(values.expiry).toISOString().slice(0,10)!==values.expiry))throw Error('Fecha de caducidad inválida.');
 if(d.products.some(p=>p.code===values.code&&p.id!==Number(data.id)))throw Error('Ese código ya existe.');
 if(data.id){const p=product(d,data.id);if(p.unit!==values.unit)throw Error('No se puede cambiar la unidad.');Object.assign(p,values);result={id:p.id}}
 else{const p={id:d.nextProduct++,...values,stock:0,active:1};d.products.push(p);result={id:p.id}}
 }else if(action==='archive'){owner(user);const p=product(d,data.id);if(p.stock)throw Error('Solo puedes archivar productos sin existencias.');p.active=0;
 }else if(action==='movements'){
 if(!['entrada','merma','consumo'].includes(data.kind))throw Error('Tipo de movimiento inválido.');if(data.kind!=='entrada')owner(user);const p=product(d,data.product_id),q=quantity(data.quantity,p.unit),delta=data.kind==='entrada'?q:-q,note=text(data.note,'Referencia',240);if(p.stock+delta<0)throw Error('La salida supera las existencias.');if(!Number.isSafeInteger(p.stock+delta))throw Error('Cantidad fuera de rango.');p.stock+=delta;movement(d,p,user,data.kind,delta,note);
 }else if(action==='sales'){
 if(!Array.isArray(data.items)||data.items.length<1||data.items.length>100)throw Error('Agrega de 1 a 100 productos.');const seen=new Set();let total=0;
 const lines=data.items.map(item=>{if(!item||typeof item!=='object')throw Error('Detalle inválido.');const p=product(d,item.product_id);if(seen.has(p.id))throw Error('Producto duplicado.');seen.add(p.id);const q=quantity(item.quantity,p.unit);if(q>p.stock)throw Error('Existencias insuficientes: '+p.name);const subtotal=Number((BigInt(p.price)*BigInt(q)+500n)/1000n);if(subtotal<=0||!Number.isSafeInteger(subtotal)||!Number.isSafeInteger(total+subtotal))throw Error('Importe fuera de rango.');total+=subtotal;return {product_id:p.id,name:p.name,unit:p.unit,quantity:q,price:p.price,subtotal}});
 const received=scaled(data.received,2,'Efectivo');if(received<total)throw Error('El efectivo no cubre el total.');const id=d.nextSale++;result={id,created:new Date().toISOString(),user_id:user.id,seller:user.name,total,received,items:lines};
 for(const line of lines){const p=product(d,line.product_id);p.stock-=line.quantity;movement(d,p,user,'venta',-line.quantity,'Venta V-'+String(id).padStart(5,'0'),id)}d.sales.push(result);
 }else throw Error('Acción no disponible en esta demostración.');
 save(d);return copy(result);
 }
 return {api:async(path,data)=>{const action=path.split('?')[0];if(!['state','receipt','logout'].includes(action)&&locks?.request)return locks.request(KEY,()=>run(path,data));return run(path,data)}};
}
root.AbarrotesDemo={createStore,KEY,SESSION};
})(typeof globalThis!=='undefined'?globalThis:window);
