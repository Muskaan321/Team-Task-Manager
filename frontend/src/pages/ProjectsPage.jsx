import { useEffect, useState } from "react";

import EmptyState from "../components/EmptyState";
import Loader from "../components/Loader";
import Modal from "../components/Modal";
import TableShell from "../components/TableShell";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import { createProject, deleteProject, fetchProjects, updateProject } from "../services/projectService";
import { fetchUsers } from "../services/userService";
import { titleize } from "../utils/formatters";

const initialForm = { name: "", description: "", status: "active", member_ids: [] };

export default function ProjectsPage() {
  const { user } = useAuth();
  const toast = useToast();
  const [projects, setProjects] = useState([]);
  const [members, setMembers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [open, setOpen] = useState(false);
  const [editingProject, setEditingProject] = useState(null);
  const [form, setForm] = useState(initialForm);

  const loadData = async () => {
    setLoading(true);
    try {
      const [projectResponse, usersResponse] = await Promise.all([
        fetchProjects({ page: 1, page_size: 50 }),
        user.role === "admin" ? fetchUsers({ page: 1, page_size: 50 }) : Promise.resolve({ data: [] }),
      ]);
      setProjects(projectResponse.data);
      setMembers(usersResponse.data || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const openCreate = () => {
    setEditingProject(null);
    setForm(initialForm);
    setOpen(true);
  };

  const openEdit = (project) => {
    setEditingProject(project);
    setForm({
      name: project.name,
      description: project.description || "",
      status: project.status,
      member_ids: project.members.map((member) => member.id),
    });
    setOpen(true);
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    try {
      if (editingProject) {
        await updateProject(editingProject.id, form);
        toast.success("Project updated.");
      } else {
        await createProject(form);
        toast.success("Project created.");
      }
      setOpen(false);
      loadData();
    } catch (error) {
      toast.error(error.response?.data?.message || "Project save failed.");
    }
  };

  const handleDelete = async (projectId) => {
    if (!window.confirm("Delete this project?")) return;
    try {
      await deleteProject(projectId);
      toast.success("Project deleted.");
      loadData();
    } catch (error) {
      toast.error(error.response?.data?.message || "Delete failed.");
    }
  };

  if (loading) return <Loader label="Loading projects..." />;

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div>
          <h2 className="font-display text-3xl text-white">Projects</h2>
          <p className="text-sm text-slate-400">Track delivery across active and archived workstreams.</p>
        </div>
        {user?.role === "admin" && (
          <button className="btn-primary" onClick={openCreate}>
            New project
          </button>
        )}
      </div>

      {projects.length === 0 ? (
        <EmptyState title="No projects yet" description="Create your first project to begin coordinating tasks." />
      ) : (
        <TableShell columns={["Name", "Status", "Members", "Tasks", "Actions"]}>
          {projects.map((project) => (
            <tr key={project.id} className="border-t border-white/5 text-slate-300">
              <td className="px-5 py-4">
                <p className="font-semibold text-white">{project.name}</p>
                <p className="text-slate-400">{project.description || "No description"}</p>
              </td>
              <td className="px-5 py-4">{titleize(project.status)}</td>
              <td className="px-5 py-4">{project.members.length}</td>
              <td className="px-5 py-4">{project.task_count}</td>
              <td className="px-5 py-4">
                <div className="flex gap-2">
                  {user?.role === "admin" && (
                    <>
                      <button className="btn-secondary px-3 py-2 text-xs" onClick={() => openEdit(project)}>
                        Edit
                      </button>
                      <button className="rounded-2xl border border-danger/30 bg-danger/10 px-3 py-2 text-xs text-rose-100" onClick={() => handleDelete(project.id)}>
                        Delete
                      </button>
                    </>
                  )}
                </div>
              </td>
            </tr>
          ))}
        </TableShell>
      )}

      <Modal open={open} onClose={() => setOpen(false)} title={editingProject ? "Edit project" : "Create project"}>
        <form className="space-y-4" onSubmit={handleSubmit}>
          <input className="input" placeholder="Project name" value={form.name} onChange={(event) => setForm({ ...form, name: event.target.value })} required />
          <textarea className="input min-h-28" placeholder="Description" value={form.description} onChange={(event) => setForm({ ...form, description: event.target.value })} />
          <select className="input" value={form.status} onChange={(event) => setForm({ ...form, status: event.target.value })}>
            <option value="active">Active</option>
            <option value="completed">Completed</option>
            <option value="archived">Archived</option>
          </select>
          <div className="grid gap-3 md:grid-cols-2">
            {members.map((member) => (
              <label key={member.id} className="neu-card flex items-center gap-3 px-4 py-3">
                <input
                  type="checkbox"
                  checked={form.member_ids.includes(member.id)}
                  onChange={(event) =>
                    setForm({
                      ...form,
                      member_ids: event.target.checked
                        ? [...form.member_ids, member.id]
                        : form.member_ids.filter((id) => id !== member.id),
                    })
                  }
                />
                <span>{member.full_name}</span>
              </label>
            ))}
          </div>
          <button className="btn-primary w-full">{editingProject ? "Save changes" : "Create project"}</button>
        </form>
      </Modal>
    </div>
  );
}
