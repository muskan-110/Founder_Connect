export function LoadingState({ label = "Loading..." }) {
  return <div className="state-view"><div className="spinner-border text-primary" role="status" /><span>{label}</span></div>;
}

export function ErrorState({ message }) {
  if (!message) return null;
  return <div className="alert alert-danger" role="alert">{message}</div>;
}

export function EmptyState({ title, children }) {
  return <div className="empty-state"><h2>{title}</h2>{children}</div>;
}
