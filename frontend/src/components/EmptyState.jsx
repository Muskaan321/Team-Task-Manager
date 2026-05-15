export default function EmptyState({ title, description }) {
  return (
    <div className="glass-panel rounded-3xl p-8 text-center">
      <h3 className="font-display text-xl text-white">{title}</h3>
      <p className="mt-2 text-sm text-slate-400">{description}</p>
    </div>
  );
}
