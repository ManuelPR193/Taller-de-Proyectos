import React, { useState } from 'react';
import { api } from '../services/api';
import { useAuth } from '../context/AuthContext';

export const Login = () => {
  const { loginUser } = useAuth();
  const demo = import.meta.env.DEV;
  const roleAccess = import.meta.env.VITE_ROLE_ACCESS === 'true';
  const [tab, setTab] = useState('login');
  const [email, setEmail] = useState(demo ? 'admin@distrirapido.pe' : '');
  const [password, setPassword] = useState(demo ? 'admin123' : '');
  const [name, setName] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const accounts = [
    ['Administrador', 'admin@distrirapido.pe'],
    ['Operador', 'operador@distrirapido.pe'],
    ['Conductor', 'conductor@distrirapido.pe'],
    ['Auditor', 'auditor@distrirapido.pe']
  ];
  const developmentPasswords = import.meta.env.DEV ? {
    'admin@distrirapido.pe': 'admin123',
    'operador@distrirapido.pe': 'operador123',
    'conductor@distrirapido.pe': 'conductor123',
    'auditor@distrirapido.pe': 'auditor123'
  } : {};
  const enter = data => loginUser({ usuario_id: data.usuario_id, email: data.email, rol: data.rol, nombre_completo: data.nombre_completo }, data.access_token);
  const submit = async event => {
    event.preventDefault(); setError(''); setBusy(true);
    try {
      if (tab === 'register') await api.register(email, password, 'CLIENTE', name);
      enter(await api.login(email, password));
    } catch (err) { setError(err.message); }
    finally { setBusy(false); }
  };
  return <main className="login-shell">
    <section className="login-story" aria-label="EcoLogística Huancayo">
      <div className="brand-mark"><span className="brand-symbol">E</span><span>EcoLogística<br /><strong>Huancayo</strong></span></div>
      <div className="login-story-copy" data-enter>
        <p className="eyebrow">Centro de operaciones · Huancayo</p>
        <h1>Optimizador de rutas para operadores.</h1>
        <p>Planifica recorridos, organiza pedidos y confirma entregas en el Valle del Mantaro.</p>
      </div>
      <div className="login-story-foot"><span>Rutas</span><span>Pedidos</span><span>Flota</span></div>
    </section>
    <section className="login-access" aria-labelledby="access-title">
      <div className="login-form-wrap">
        <p className="eyebrow">Acceso a la plataforma</p>
        <h2 id="access-title">{tab === 'login' ? 'Iniciar sesión' : 'Crear cuenta de cliente'}</h2>
        <p className="muted">{tab === 'login' ? 'Ingresa con tu cuenta para continuar.' : 'Consulta tus pedidos y entregas desde tu cuenta.'}</p>
        {!roleAccess && <div className="login-tabs" role="group" aria-label="Tipo de acceso">
          <button type="button" aria-pressed={tab === 'login'} onClick={() => { setTab('login'); setError(''); }}>Ingresar</button>
          <button type="button" aria-pressed={tab === 'register'} onClick={() => { setTab('register'); setError(''); }}>Crear cuenta</button>
        </div>}
        <form onSubmit={submit} className="login-form">
          {tab === 'register' && <label>Nombre completo<input className="form-input" required value={name} onChange={e => setName(e.target.value)} autoComplete="name" /></label>}
          <label>Correo electrónico<input className="form-input" type="email" required value={email} onChange={e => setEmail(e.target.value)} autoComplete="email" /></label>
          <label>Contraseña<input className="form-input" type="password" required minLength={tab === 'register' ? 6 : undefined} value={password} onChange={e => setPassword(e.target.value)} autoComplete={tab === 'register' ? 'new-password' : 'current-password'} /></label>
          {error && <p role="alert" className="form-error">{error}</p>}
          <button type="submit" className="btn-primary login-submit" disabled={busy}>{busy ? 'Procesando…' : tab === 'login' ? 'Ingresar a la plataforma →' : 'Crear cuenta e ingresar →'}</button>
        </form>
        {(demo || roleAccess) && tab === 'login' && <div className="demo-access"><p>{demo ? 'Accesos de desarrollo' : 'Ingresar según rol'}</p><div>{accounts.map(([role, mail]) => <button key={role} type="button" onClick={() => { setEmail(mail); setPassword(developmentPasswords[mail] || ''); setError(''); }}>{role}</button>)}</div></div>}
      </div>
    </section>
  </main>;
};
