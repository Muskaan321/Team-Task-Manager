export default function Loader({ label = "Loading..." }) {
  return (
    <div className="flex items-center gap-3 text-sm text-slate-400">
      <div className="h-3 w-3 animate-pulse rounded-full bg-accent shadow-neuSoft" />
      <span>{label}</span>
    </div>
  );
}
