export default function StatCard({ title, value, tone = "info" }) {
  const tones = {
    info: "text-sky-200 before:bg-sky-300/10",
    success: "text-emerald-200 before:bg-emerald-300/10",
    warning: "text-amber-200 before:bg-amber-300/10",
    danger: "text-rose-200 before:bg-rose-300/10",
  };

  return (
    <div className={`neu-card relative overflow-hidden before:absolute before:inset-y-4 before:left-4 before:w-1 before:rounded-full ${tones[tone]}`}>
      <p className="pl-4 text-sm text-slate-400">{title}</p>
      <p className="mt-3 pl-4 font-display text-3xl text-white">{value}</p>
    </div>
  );
}
