import { Outlet } from "react-router-dom";

import Navbar from "../components/Navbar";
import Sidebar from "../components/Sidebar";

export default function AppLayout() {
  return (
    <div className="mx-auto flex min-h-screen max-w-7xl gap-6 p-4 lg:p-6">
      <Sidebar />
      <main className="flex-1 space-y-6">
        <Navbar />
        <Outlet />
      </main>
    </div>
  );
}
