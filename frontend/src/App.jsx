import { useEffect, useState } from "react";
import { Navigate, Route, Routes, useNavigate } from "react-router-dom";
import { ArrowRight, ShieldCheck, Globe2, LockKeyhole, Mail, UserRound, LogOut, Activity } from "lucide-react";
import { getMe, login, register, health } from "./api";

function Brand() {
  return <div className="brand"><div className="brand-mark"><ShieldCheck size={21}/></div><span>northstar<span className="brand-dot">.</span></span></div>;
}
function AuthLayout({ children, mode }) {
  return <main className="shell">
    <header className="topbar"><Brand/><div className="secure"><span className="pulse"/> Secure account access</div></header>
    <section className="hero">
      <div className="hero-copy">
        <div className="eyebrow"><Globe2 size={14}/> YOUR ACCOUNT, EVERYWHERE</div>
        <h1>Simple access.<br/><em>Strong security.</em></h1>
        <p>A clean, secure place to manage your account. Sign in or create an account to get started.</p>
        <div className="trust"><span><LockKeyhole size={15}/> Encrypted credentials</span><span><ShieldCheck size={15}/> Token-based access</span></div>
      </div>
      <div className="auth-panel">{children}</div>
    </section>
    <footer>© {new Date().getFullYear()} Northstar <span>•</span> Built with React & FastAPI</footer>
  </main>;
}
function AuthForm({ mode, onSuccess }) {
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const isRegister = mode === "register";
  const update = (e) => setForm({ ...form, [e.target.name]: e.target.value });
  async function submit(e) {
    e.preventDefault(); setError(""); setBusy(true);
    try {
      const result = isRegister
        ? await register({ name: form.name.trim(), email: form.email.trim(), password: form.password })
        : await login({ email: form.email.trim(), password: form.password });
      localStorage.setItem("access_token", result.token);
      onSuccess(result.user);
    } catch (err) {
      setError(err.response?.data?.detail || "Unable to connect. Check the API URL and try again.");
    } finally { setBusy(false); }
  }
  return <AuthLayout mode={mode}><div className="form-heading">
    <div className="form-icon"><LockKeyhole size={20}/></div>
    <div><div className="eyebrow">{isRegister ? "GET STARTED" : "WELCOME BACK"}</div><h2>{isRegister ? "Create your account" : "Sign in to your account"}</h2></div>
  </div>
  <p className="form-sub">{isRegister ? "A few details and you're ready to go." : "Enter your details to continue."}</p>
  <form onSubmit={submit}>
    {isRegister && <label>Full name<div className="field"><UserRound size={17}/><input name="name" placeholder="Your name" value={form.name} onChange={update} minLength="2" maxLength="100" required/></div></label>}
    <label>Email address<div className="field"><Mail size={17}/><input name="email" type="email" placeholder="you@example.com" value={form.email} onChange={update} required/></div></label>
    <label>Password<div className="field"><LockKeyhole size={17}/><input name="password" type="password" placeholder={isRegister ? "At least 8 characters" : "Your password"} value={form.password} onChange={update} minLength={isRegister ? 8 : 1} maxLength="72" required/></div></label>
    {error && <div className="error" role="alert">{error}</div>}
    <button className="primary" disabled={busy}>{busy ? "Please wait…" : isRegister ? "Create account" : "Sign in"} <ArrowRight size={17}/></button>
  </form>
  <div className="switch">{isRegister ? "Already have an account?" : "New here?"} <a href={isRegister ? "/login" : "/register"}>{isRegister ? "Sign in" : "Create an account"}</a></div>
  </AuthLayout>;
}
function Dashboard({ user, onLogout }) {
  const [status, setStatus] = useState("Checking API…");
  useEffect(() => { health().then(() => setStatus("Connected")).catch(() => setStatus("Unavailable")); }, []);
  return <main className="dashboard">
    <header className="topbar"><Brand/><button className="logout" onClick={onLogout}><LogOut size={16}/> Sign out</button></header>
    <section className="welcome-card"><div className="eyebrow">YOUR WORKSPACE</div><h1>Welcome, {user.name}.</h1><p>You are signed in successfully. Your account is ready.</p><div className="status-row"><span className="status-dot"/> Authenticated session active</div></section>
    <section className="stats"><div className="stat"><Activity/><span>API status</span><strong>{status}</strong></div><div className="stat"><ShieldCheck/><span>Authentication</span><strong>JWT secured</strong></div><div className="stat"><Mail/><span>Account email</span><strong>{user.email}</strong></div></section>
    <footer>© {new Date().getFullYear()} Northstar <span>•</span> Account dashboard</footer>
  </main>;
}
export default function App() {
  const [user, setUser] = useState(null);
  const [checking, setChecking] = useState(true);
  const navigate = useNavigate();
  useEffect(() => {
    if (!localStorage.getItem("access_token")) { setChecking(false); return; }
    getMe().then(setUser).catch(() => localStorage.removeItem("access_token")).finally(() => setChecking(false));
  }, []);
  function success(nextUser) { setUser(nextUser); navigate("/"); }
  function logout() { localStorage.removeItem("access_token"); setUser(null); navigate("/login"); }
  if (checking) return <div className="loading">Loading your workspace…</div>;
  if (user) return <Dashboard user={user} onLogout={logout}/>;
  return <Routes>
    <Route path="/register" element={<AuthForm mode="register" onSuccess={success}/>}/>
    <Route path="*" element={<AuthForm mode="login" onSuccess={success}/>}/>
  </Routes>;
}