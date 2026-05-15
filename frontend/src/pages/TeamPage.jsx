import { useEffect, useState } from "react";

import EmptyState from "../components/EmptyState";
import Loader from "../components/Loader";
import TableShell from "../components/TableShell";
import { fetchUsers } from "../services/userService";

export default function TeamPage() {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const response = await fetchUsers({ page: 1, page_size: 50 });
        setUsers(response.data);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  if (loading) return <Loader label="Loading team..." />;
  if (users.length === 0) return <EmptyState title="No team members" description="Invite users by creating accounts." />;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="font-display text-3xl text-white">Team management</h2>
        <p className="text-sm text-slate-400">Admins can review every user account in the workspace.</p>
      </div>
      <TableShell columns={["Name", "Email", "Role", "Status"]}>
        {users.map((member) => (
          <tr key={member.id} className="border-t border-white/5">
            <td className="px-5 py-4 font-semibold text-white">{member.full_name}</td>
            <td className="px-5 py-4">{member.email}</td>
            <td className="px-5 py-4">{member.role === "admin" ? "Admin" : "Member"}</td>
            <td className="px-5 py-4">{member.is_active ? "Active" : "Inactive"}</td>
          </tr>
        ))}
      </TableShell>
    </div>
  );
}
