import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function AuthPage({ mode = "login" }) {
  const { session, configured, signIn, signUp } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  if (session) return <Navigate to="/dashboard" replace />;

  const submit = async (event) => {
    event.preventEvent?.();
    event.preventDefault();
    setError("");
    setMessage("");
    setBusy(true);
    const { error: authError } = mode === "login"
      ? await signIn(email, password)
      : await signUp(email, password);
    setBusy(false);
    if (authError) {
      setError(authError.message);
    } else if (mode === "register") {
      setMessage("Registration submitted. Check your email if confirmation is enabled.");
    } else {
      navigate("/dashboard");
    }
  };

  return (
    <main className="auth-page">
      <div className="auth-card card border-0 shadow-sm">
        <div className="card-body p-4 p-md-5">
          <h1 className="h3 mb-1">Founder<span className="text-primary">Connect</span></h1>
          <p className="text-muted mb-4">{mode === "login" ? "Sign in to your workspace" : "Create your account"}</p>
          {!configured && (
            <div className="alert alert-warning">
              Supabase frontend environment variables are not configured. Set <code>VITE_SUPABASE_URL</code> and <code>VITE_SUPABASE_ANON_KEY</code>.
            </div>
          )}
          {error && <div className="alert alert-danger">{error}</div>}
          {message && <div className="alert alert-success">{message}</div>}
          <form onSubmit={submit}>
            <label className="form-label" htmlFor="email">Email</label>
            <input id="email" className="form-control mb-3" type="email" required value={email} onChange={(event) => setEmail(event.target.value)} />
            <label className="form-label" htmlFor="password">Password</label>
            <input id="password" className="form-control mb-4" type="password" minLength={6} required value={password} onChange={(event) => setPassword(event.target.value)} />
            <button className="btn btn-primary w-100" disabled={!configured || busy} type="submit">
              {busy ? "Please wait..." : mode === "login" ? "Login" : "Register"}
            </button>
          </form>
          <div className="text-center mt-3">
            {mode === "login" ? <a href="/register">Create an account</a> : <a href="/login">Already have an account?</a>}
          </div>
        </div>
      </div>
    </main>
  );
}
