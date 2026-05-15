import { NavLink } from "react-router-dom";

import { useAuth } from "../context/AuthContext";

export default function Sidebar() {
  const { user } = useAuth();

  const links = [
    { to: "/dashboard", label: "Dashboard" },
    { to: "/projects", label: "Projects" },
    { to: "/tasks", label: "Tasks" },
    ...(user?.role === "admin" ? [{ to: "/team", label: "Team" }] : []),
    { to: "/profile", label: "Profile" },
  ];

  return (
    <aside className="glass-panel hidden w-72 shrink-0 rounded-[2rem] p-6 lg:block">
      <div>
        <p className="text-xs uppercase tracking-[0.35em] text-accent">Team Task Manager</p>
        <h1 className="mt-4 font-display text-3xl text-white">Move projects with confidence.</h1>
      </div>
      <nav className="mt-10 flex flex-col gap-2">
        {links.map((link) => (
          <NavLink
            key={link.to}
            to={link.to}
            className={({ isActive }) =>
              `rounded-[1.35rem] px-4 py-3 shadow-neuSoft transition ${
                isActive ? "border border-sky-200/10 bg-accentSoft text-sky-100" : "bg-panelAlt text-slate-400 hover:text-white"
              }`
            }
          >
            {link.label}
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}
