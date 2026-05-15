import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import { useAsyncState } from "../hooks/useAsyncState";

export default function LoginPage() {
  const [form, setForm] = useState({ email: "", password: "" });
  const { login } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();
  const location = useLocation();
  const { loading, run } = useAsyncState();

  const handleSubmit = async (event) => {
    event.preventDefault();
    await run(async () => {
      try {
        await login(form);
        toast.success("Welcome back.");
        navigate(location.state?.from?.pathname || "/dashboard", { replace: true });
      } catch (error) {
        toast.error(error.response?.data?.message || "Login failed.");
      }
    });
  };

  return (
    <div className="flex min-h-screen items-center justify-center p-4">
      <div className="glass-panel w-full max-w-md rounded-[2rem] p-8">
        <p className="text-xs uppercase tracking-[0.35em] text-accent">Team Task Manager</p>
        <h1 className="mt-4 font-display text-4xl text-white">Sign in to your command center</h1>
        <form className="mt-8 space-y-4" onSubmit={handleSubmit}>
          <input className="input" type="email" placeholder="Email address" value={form.email} onChange={(event) => setForm({ ...form, email: event.target.value })} required />
          <input className="input" type="password" placeholder="Password" value={form.password} onChange={(event) => setForm({ ...form, password: event.target.value })} required />
          <button className="btn-primary w-full" disabled={loading}>
            {loading ? "Signing in..." : "Sign in"}
          </button>
        </form>
        <p className="mt-6 text-sm text-slate-400">
          New here?{" "}
          <Link className="text-accent" to="/signup">
            Create an account
          </Link>
        </p>
        <p className="mt-8 text-center text-sm text-white">Made by Muskaan Qureshi</p>
      </div>
    </div>
  );
}
