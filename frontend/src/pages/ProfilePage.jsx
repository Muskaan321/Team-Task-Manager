import { useAuth } from "../context/AuthContext";

export default function ProfilePage() {
  const { user } = useAuth();

  return (
    <div className="glass-panel rounded-[2rem] p-6">
      <h2 className="font-display text-3xl text-white">Profile</h2>
      <div className="mt-6 grid gap-4 md:grid-cols-2">
        <div className="neu-card">
          <p className="text-sm text-slate-400">Full name</p>
          <p className="mt-2 text-lg text-white">{user?.full_name}</p>
        </div>
        <div className="neu-card">
          <p className="text-sm text-slate-400">Email</p>
          <p className="mt-2 text-lg text-white">{user?.email}</p>
        </div>
        <div className="neu-card">
          <p className="text-sm text-slate-400">Role</p>
          <p className="mt-2 text-lg text-white">{user?.role === "admin" ? "Admin" : "Member"}</p>
        </div>
        <div className="neu-card">
          <p className="text-sm text-slate-400">Account status</p>
          <p className="mt-2 text-lg text-white">{user?.is_active ? "Active" : "Inactive"}</p>
        </div>
      </div>
    </div>
  );
}
