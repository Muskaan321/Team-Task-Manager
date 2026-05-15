import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import { useAsyncState } from "../hooks/useAsyncState";

export default function SignupPage() {
  const [form, setForm] = useState({ full_name: "", email: "", password: "" });
  const { signup } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();
  const { loading, run } = useAsyncState();

  const handleSubmit = async (event) => {
    event.preventDefault();
    await run(async () => {
      try {
        await signup(form);
        toast.success("Account created successfully.");
        navigate("/dashboard", { replace: true });
      } catch (error) {
        const details = error.response?.data?.details?.[0] || error.response?.data?.message || "Signup failed.";
        toast.error(details);
      }
    });
  };

  return (
    <div className="flex min-h-screen items-center justify-center p-4">
      <div className="glass-panel w-full max-w-md rounded-[2rem] p-8">
        <p className="text-xs uppercase tracking-[0.35em] text-info">Join the workspace</p>
        <h1 className="mt-4 font-display text-4xl text-white">Create your account</h1>
        <form className="mt-8 space-y-4" onSubmit={handleSubmit}>
          <input className="input" placeholder="Full name" value={form.full_name} onChange={(event) => setForm({ ...form, full_name: event.target.value })} required />
          <input className="input" type="email" placeholder="Email address" value={form.email} onChange={(event) => setForm({ ...form, email: event.target.value })} required />
          <input className="input" type="password" placeholder="Password" value={form.password} onChange={(event) => setForm({ ...form, password: event.target.value })} required />
          <button className="btn-primary w-full" disabled={loading}>
            {loading ? "Creating account..." : "Create account"}
          </button>
        </form>
        <p className="mt-6 text-sm text-slate-400">
          Already have an account?{" "}
          <Link className="text-accent" to="/login">
            Sign in
          </Link>
        </p>
        <p className="mt-8 text-center text-sm text-white">Made by Muskaan Qureshi</p>
      </div>
    </div>
  );
}
