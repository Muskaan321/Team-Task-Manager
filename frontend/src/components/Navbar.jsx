import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, logout } = useAuth();

  return (
    <div className="glass-panel flex flex-col gap-4 rounded-[2rem] p-5 md:flex-row md:items-center md:justify-between">
      <div>
        <p className="text-sm text-slate-400">Welcome back</p>
        <h2 className="font-display text-2xl text-white">{user?.full_name}</h2>
      </div>
      <div className="flex items-center gap-3">
        <span className="neu-chip">
          {user?.role === "admin" ? "Admin" : "Member"}
        </span>
        <button className="btn-secondary" onClick={logout}>
          Sign out
        </button>
      </div>
    </div>
  );
}
