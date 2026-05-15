export default function Modal({ open, title, children, onClose }) {
  if (!open) return null;

  return (
    <div className="fixed inset-0 z-40 flex items-center justify-center bg-slate-950/70 p-4 backdrop-blur-sm">
      <div className="glass-panel w-full max-w-2xl rounded-[2rem] p-6">
        <div className="mb-4 flex items-center justify-between">
          <h3 className="font-display text-2xl text-white">{title}</h3>
          <button className="btn-secondary px-3 py-2 text-xs" onClick={onClose}>
            Close
          </button>
        </div>
        {children}
      </div>
    </div>
  );
}
