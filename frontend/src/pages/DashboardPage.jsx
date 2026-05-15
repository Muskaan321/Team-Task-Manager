import { useEffect, useState } from "react";

import EmptyState from "../components/EmptyState";
import Loader from "../components/Loader";
import StatCard from "../components/StatCard";
import { fetchDashboardSummary } from "../services/dashboardService";
import { titleize } from "../utils/formatters";

export default function DashboardPage() {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const response = await fetchDashboardSummary();
        setSummary(response.data);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  if (loading) return <Loader label="Loading analytics..." />;
  if (!summary) return <EmptyState title="No dashboard data" description="Create a project and start assigning tasks to see analytics." />;

  return (
    <div className="space-y-6">
      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-5">
        <StatCard title="Total tasks" value={summary.total_tasks} tone="info" />
        <StatCard title="Completed" value={summary.completed_tasks} tone="success" />
        <StatCard title="Pending" value={summary.pending_tasks} tone="warning" />
        <StatCard title="Overdue" value={summary.overdue_tasks} tone="danger" />
        <StatCard title="Assigned to me" value={summary.assigned_to_me} tone="info" />
      </section>

      <section className="grid gap-6 xl:grid-cols-[1.3fr_0.9fr]">
        <div className="glass-panel rounded-[2rem] p-6">
          <h3 className="font-display text-2xl text-white">Tasks by status</h3>
          <div className="mt-6 grid gap-4 md:grid-cols-2">
            {summary.tasks_by_status.map((item) => (
              <div key={item.label} className="neu-card">
                <p className="text-sm text-slate-400">{titleize(item.label)}</p>
                <p className="mt-2 font-display text-3xl text-white">{item.value}</p>
              </div>
            ))}
          </div>
        </div>
        <div className="glass-panel rounded-[2rem] p-6">
          <h3 className="font-display text-2xl text-white">Recent activity</h3>
          <div className="mt-6 space-y-4">
            {summary.recent_activity.length === 0 ? (
              <p className="text-sm text-slate-400">No recent task activity yet.</p>
            ) : (
              summary.recent_activity.map((activity) => (
                <div key={`${activity.title}-${activity.timestamp}`} className="neu-card">
                  <p className="font-semibold text-white">{activity.title}</p>
                  <p className="mt-1 text-sm text-slate-400">{activity.subtitle}</p>
                  <p className="mt-2 text-xs uppercase tracking-[0.2em] text-slate-500">{new Date(activity.timestamp).toLocaleString()}</p>
                </div>
              ))
            )}
          </div>
        </div>
      </section>
    </div>
  );
}
