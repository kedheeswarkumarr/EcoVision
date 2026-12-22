import { useState } from 'react';
import { createUserWithEmailAndPassword, signInWithEmailAndPassword } from 'firebase/auth';
import { auth } from '../services/firebase';
import { Leaf } from 'lucide-react';

export default function Auth() {
  const [mode,setMode]=useState('login'); const [email,setEmail]=useState(''); const [password,setPassword]=useState('');
  const [error,setError]=useState(''); const [busy,setBusy]=useState(false);
  async function submit(e){e.preventDefault();setError('');setBusy(true);try{
    if(mode==='register') await createUserWithEmailAndPassword(auth,email,password);
    else await signInWithEmailAndPassword(auth,email,password);
  }catch(err){setError(err.message.replace('Firebase: ',''));}finally{setBusy(false);}}
  return <main className="auth-screen"><form className="auth-card" onSubmit={submit}>
    <div className="brand auth-brand"><span className="brand-mark"><Leaf/></span> EcoTrack</div>
    <p className="eyebrow">PERSONAL SUSTAINABILITY</p><h1>{mode==='login'?'Welcome back':'Create your account'}</h1>
    <p className="muted">Understand your footprint. Make thoughtful changes.</p>
    <label>Email address<input type="email" value={email} onChange={e=>setEmail(e.target.value)} required autoComplete="email"/></label>
    <label>Password<input type="password" minLength="6" value={password} onChange={e=>setPassword(e.target.value)} required autoComplete={mode==='login'?'current-password':'new-password'}/></label>
    {error&&<div className="error">{error}</div>}
    <button className="button full" disabled={busy}>{busy?'Please wait…':mode==='login'?'Sign in':'Create account'}</button>
    <p className="switch-auth">{mode==='login'?"New to EcoTrack?":"Already have an account?"} <button type="button" onClick={()=>{setMode(mode==='login'?'register':'login');setError('')}}>{mode==='login'?'Create account':'Sign in'}</button></p>
  </form></main>;
}