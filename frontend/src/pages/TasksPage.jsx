import { useEffect, useState } from "react";

import EmptyState from "../components/EmptyState";
import Loader from "../components/Loader";
import Modal from "../components/Modal";
import TableShell from "../components/TableShell";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import { fetchProjects } from "../services/projectService";
import { createTask, deleteTask, fetchTasks, updateTask } from "../services/taskService";
import { fetchUsers } from "../services/userService";
import { formatDate, titleize } from "../utils/formatters";

const initialForm = {
  title: "",
  description: "",
  priority: "medium",
  status: "todo",
  due_date: "",
  assigned_to_id: "",
  project_id: "",
};

export default function TasksPage() {
  const { user } = useAuth();
  const toast = useToast();
  const [tasks, setTasks] = useState([]);
  const [projects, setProjects] = useState([]);
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({ status: "", priority: "" });
  const [open, setOpen] = useState(false);
  const [editingTask, setEditingTask] = useState(null);
  const [form, setForm] = useState(initialForm);

  const loadData = async () => {
    setLoading(true);
    try {
      const [taskResponse, projectResponse, usersResponse] = await Promise.all([
        fetchTasks({ page: 1, page_size: 50, ...filters }),
        fetchProjects({ page: 1, page_size: 50 }),
        user.role === "admin" ? fetchUsers({ page: 1, page_size: 50 }) : Promise.resolve({ data: [] }),
      ]);
      setTasks(taskResponse.data);
      setProjects(projectResponse.data);
      setUsers(usersResponse.data || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [filters.status, filters.priority]);

  const openCreate = () => {
    setEditingTask(null);
    setForm(initialForm);
    setOpen(true);
  };

  const openEdit = (task) => {
    setEditingTask(task);
    setForm({
      title: task.title,
      description: task.description || "",
      priority: task.priority,
      status: task.status,
      due_date: task.due_date ? task.due_date.slice(0, 16) : "",
      assigned_to_id: task.assigned_to?.id || "",
      project_id: task.project_id,
    });
    setOpen(true);
  };

  const normalizePayload = () => ({
    ...form,
    due_date: form.due_date || null,
    assigned_to_id: form.assigned_to_id ? Number(form.assigned_to_id) : null,
    project_id: Number(form.project_id),
  });

  const handleSubmit = async (event) => {
    event.preventDefault();
    try {
      if (editingTask) {
        await updateTask(editingTask.id, user.role === "admin" ? normalizePayload() : { status: form.status });
        toast.success("Task updated.");
      } else {
        await createTask(normalizePayload());
        toast.success("Task created.");
      }
      setOpen(false);
      loadData();
    } catch (error) {
      const details = error.response?.data?.details?.[0] || error.response?.data?.message || "Task save failed.";
      toast.error(details);
    }
  };

  const handleDelete = async (taskId) => {
    if (!window.confirm("Delete this task?")) return;
    try {
      await deleteTask(taskId);
      toast.success("Task deleted.");
      loadData();
    } catch (error) {
      toast.error(error.response?.data?.message || "Delete failed.");
    }
  };

  if (loading) return <Loader label="Loading tasks..." />;

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div>
          <h2 className="font-display text-3xl text-white">Tasks</h2>
          <p className="text-sm text-slate-400">Stay on top of delivery, due dates, and individual ownership.</p>
        </div>
        {user?.role === "admin" && (
          <button className="btn-primary" onClick={openCreate}>
            New task
          </button>
        )}
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <select className="input" value={filters.status} onChange={(event) => setFilters({ ...filters, status: event.target.value })}>
          <option value="">All statuses</option>
          <option value="todo">Todo</option>
          <option value="in_progress">In Progress</option>
          <option value="completed">Completed</option>
          <option value="overdue">Overdue</option>
        </select>
        <select className="input" value={filters.priority} onChange={(event) => setFilters({ ...filters, priority: event.target.value })}>
          <option value="">All priorities</option>
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
        </select>
      </div>

      {tasks.length === 0 ? (
        <EmptyState title="No tasks found" description="Try adjusting filters or create a task to get started." />
      ) : (
        <TableShell columns={["Title", "Project", "Assignee", "Status", "Due", "Actions"]}>
          {tasks.map((task) => (
            <tr key={task.id} className="border-t border-white/5 text-slate-300">
              <td className="px-5 py-4">
                <p className="font-semibold text-white">{task.title}</p>
                <p className="text-slate-400">{titleize(task.priority)} priority</p>
              </td>
              <td className="px-5 py-4">{task.project_name}</td>
              <td className="px-5 py-4">{task.assigned_to?.full_name || "Unassigned"}</td>
              <td className="px-5 py-4">{titleize(task.status)}</td>
              <td className="px-5 py-4">{formatDate(task.due_date)}</td>
              <td className="px-5 py-4">
                <div className="flex gap-2">
                  <button className="btn-secondary px-3 py-2 text-xs" onClick={() => openEdit(task)}>
                    {user?.role === "admin" ? "Edit" : "Update"}
                  </button>
                  {user?.role === "admin" && (
                    <button className="rounded-2xl border border-danger/30 bg-danger/10 px-3 py-2 text-xs text-rose-100" onClick={() => handleDelete(task.id)}>
                      Delete
                    </button>
                  )}
                </div>
              </td>
            </tr>
          ))}
        </TableShell>
      )}

      <Modal open={open} onClose={() => setOpen(false)} title={editingTask ? "Update task" : "Create task"}>
        <form className="space-y-4" onSubmit={handleSubmit}>
          {user?.role === "admin" ? (
            <>
              <input className="input" placeholder="Task title" value={form.title} onChange={(event) => setForm({ ...form, title: event.target.value })} required />
              <textarea className="input min-h-28" placeholder="Description" value={form.description} onChange={(event) => setForm({ ...form, description: event.target.value })} />
              <div className="grid gap-4 md:grid-cols-2">
                <select className="input" value={form.project_id} onChange={(event) => setForm({ ...form, project_id: event.target.value })} required>
                  <option value="">Select project</option>
                  {projects.map((project) => (
                    <option key={project.id} value={project.id}>
                      {project.name}
                    </option>
                  ))}
                </select>
                <select className="input" value={form.assigned_to_id} onChange={(event) => setForm({ ...form, assigned_to_id: event.target.value })}>
                  <option value="">Unassigned</option>
                  {users.map((member) => (
                    <option key={member.id} value={member.id}>
                      {member.full_name}
                    </option>
                  ))}
                </select>
              </div>
              <div className="grid gap-4 md:grid-cols-3">
                <select className="input" value={form.priority} onChange={(event) => setForm({ ...form, priority: event.target.value })}>
                  <option value="low">Low</option>
                  <option value="medium">Medium</option>
                  <option value="high">High</option>
                </select>
                <select className="input" value={form.status} onChange={(event) => setForm({ ...form, status: event.target.value })}>
                  <option value="todo">Todo</option>
                  <option value="in_progress">In Progress</option>
                  <option value="completed">Completed</option>
                  <option value="overdue">Overdue</option>
                </select>
                <input className="input" type="datetime-local" value={form.due_date} onChange={(event) => setForm({ ...form, due_date: event.target.value })} />
              </div>
            </>
          ) : (
            <select className="input" value={form.status} onChange={(event) => setForm({ ...form, status: event.target.value })}>
              <option value="todo">Todo</option>
              <option value="in_progress">In Progress</option>
              <option value="completed">Completed</option>
            </select>
          )}
          <button className="btn-primary w-full">{editingTask ? "Save changes" : "Create task"}</button>
        </form>
      </Modal>
    </div>
  );
}
