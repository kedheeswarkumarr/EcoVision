import { useState } from 'react';
const options = {
 transport: [{v:'car',l:'Car',u:'km'},{v:'bus',l:'Bus',u:'km'},{v:'train',l:'Train',u:'km'},{v:'motorbike',l:'Motorbike',u:'km'},{v:'bicycle',l:'Bicycle',u:'km'},{v:'walk',l:'Walking',u:'km'}],
 food: [{v:'meal',l:'Mixed meal',u:'meal'},{v:'beef',l:'Beef',u:'kg'},{v:'chicken',l:'Chicken',u:'kg'},{v:'vegetables',l:'Vegetables',u:'kg'},{v:'plant_based_meal',l:'Plant-based meal',u:'meal'}],
 energy: [{v:'electricity',l:'Electricity',u:'kwh'}]
};
export default function ActivityForm({onSave,onCancel}){
 const [category,setCategory]=useState('transport');const [activity,setActivity]=useState('car');const [quantity,setQuantity]=useState('10');const [date,setDate]=useState(new Date().toISOString().slice(0,10));const [busy,setBusy]=useState(false);const [error,setError]=useState('');
 const selected=options[category].find(x=>x.v===activity)||options[category][0];
 function changeCategory(v){setCategory(v);setActivity(options[v][0].v);}
 async function submit(e){e.preventDefault();setBusy(true);setError('');try{await onSave({category,activity,quantity:Number(quantity),unit:selected.u,date});}catch(err){setError(err.message);}finally{setBusy(false);}}
 return <form className="panel form-grid" onSubmit={submit}><div className="panel-title"><div><p className="eyebrow">NEW ENTRY</p><h2>Log an activity</h2></div><button type="button" className="icon-button" onClick={onCancel}>×</button></div>
 <label>Category<select value={category} onChange={e=>changeCategory(e.target.value)}><option value="transport">Transportation</option><option value="food">Food</option><option value="energy">Household energy</option></select></label>
 <label>Activity<select value={activity} onChange={e=>setActivity(e.target.value)}>{options[category].map(o=><option key={o.v} value={o.v}>{o.l}</option>)}</select></label>
 <label>Amount ({selected.u})<input type="number" min="0.01" step="any" value={quantity} onChange={e=>setQuantity(e.target.value)} required/></label>
 <label>Date<input type="date" value={date} max={new Date().toISOString().slice(0,10)} onChange={e=>setDate(e.target.value)} required/></label>
 {error&&<div className="error span-all">{error}</div>}<div className="form-actions span-all"><button className="button" disabled={busy}>{busy?'Saving…':'Save activity'}</button><button type="button" className="button secondary" onClick={onCancel}>Cancel</button></div>
 <p className="form-hint span-all">Emission values are estimates based on the demo factors configured by the project.</p></form>;
}