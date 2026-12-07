import { useEffect, useState } from "react";
import { apiRequest } from "../lib/api";
import { LoadingState, ErrorState, EmptyState } from "../components/StateViews";

const allowedStatuses = ["drafted", "approved", "test_sent", "sent", "replied", "follow_up", "closed"];

export default function OutreachPage() {
  const [records, setRecords] = useState([]);
  const [selected, setSelected] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const load = async () => {
    setLoading(true);
    setError("");
    try {
      const data = await apiRequest("/api/outreach?page=1&page_size=50");
      setRecords(data.items || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const openRecord = async (record) => {
    setSelected({ ...record });
    setHistory([]);
    try {
      const data = await apiRequest(`/api/outreach/${record.id}/history`);
      setHistory(data);
    } catch (err) {
      setError(err.message);
    }
  };

  const save = async () => {
    setError("");
    setSuccess("");
    try {
      const data = await apiRequest(`/api/outreach/${selected.id}`, { method: "PUT", body: JSON.stringify({ subject: selected.subject, email_body: selected.email_body }) });
      setSelected(data);
      await load();
      setSuccess("Draft updated.");
      await openRecord(data);
    } catch (err) {
      setError(err.message);
    }
  };

  const changeStatus = async (status) => {
    setError("");
    try {
      const data = await apiRequest(`/api/outreach/${selected.id}/status`, { method: "PATCH", body: JSON.stringify({ status }) });
      setSelected(data);
      await load();
      await openRecord(data);
      setSuccess(`Status changed to ${status}.`);
    } catch (err) {
      setError(err.message);
    }
  };

  const testSend = async () => {
    setError("");
    setSuccess("");
    const recipient = window.prompt("Enter your own verified profile email:");
    if (!recipient) return;
    if (!window.confirm("Send a test copy only to your own email address?")) return;
    try {
      const data = await apiRequest(`/api/outreach/${selected.id}/test-send`, { method: "POST", body: JSON.stringify({ recipient_email: recipient }) });
      setSuccess(`Test email recorded as ${data.status}.`);
      await load();
      await openRecord(selected);
    } catch (err) {
      setError(err.message);
    }
  };

  const remove = async () => {
    if (!window.confirm("Delete this outreach draft?")) return;
    try {
      await apiRequest(`/api/outreach/${selected.id}`, { method: "DELETE" });
      setSelected(null);
      await load();
      setSuccess("Draft deleted.");
    } catch (err) {
      setError(err.message);
    }
  };

  if (loading) return <LoadingState label="Loading outreach..." />;

  return (
    <>
      <header className="page-header"><div><p className="eyebrow">Workflow</p><h1>Outreach Manager</h1></div></header>
      <ErrorState message={error} />
      {success && <div className="alert alert-success">{success}</div>}
      {!records.length ? (
        <EmptyState title="No outreach drafts">
          <p>Generate a personalized draft from the Email Studio.</p>
        </EmptyState>
      ) : (
        <div className="row g-3">
          <div className="col-lg-5">
            <div className="list-group">
              {records.map((record) => (
                <button className={`list-group-item list-group-item-action ${selected?.id === record.id ? "active" : ""}`} type="button" key={record.id} onClick={() => openRecord(record)}>
                  <div className="d-flex justify-content-between"><strong className="text-truncate me-2">{record.subject || "Untitled draft"}</strong><span className="badge text-bg-light">{record.status}</span></div>
                </button>
              ))}
            </div>
          </div>
          <div className="col-lg-7">
            {selected ? (
              <div className="card panel-card">
                <div className="card-body">
                  <label className="form-label">Subject</label>
                  <input className="form-control mb-3" value={selected.subject || ""} onChange={(event) => setSelected({ ...selected, subject: event.target.value })} />
                  <label className="form-label">Email body</label>
                  <textarea className="form-control email-body" rows={12} value={selected.email_body || ""} onChange={(event) => setSelected({ ...selected, email_body: event.target.value })} />
                  <div className="d-flex flex-wrap gap-2 mt-3">
                    <button className="btn btn-primary" type="button" onClick={save}>Save changes</button>
                    <select className="form-select status-select" value={selected.status} onChange={(event) => changeStatus(event.target.value)}>
                      {allowedStatuses.map((status) => <option value={status} key={status}>{status}</option>)}
                    </select>
                    <button className="btn btn-outline-dark" type="button" onClick={testSend}>Send test copy</button>
                    <button className="btn btn-outline-danger" type="button" onClick={remove}>Delete</button>
                  </div>
                  <div className="alert alert-warning mt-3 mb-0">Test sends are development-only and may be sent only to your own verified profile email. No founder email action is available.</div>
                  <h2 className="h6 mt-4">History</h2>
                  {!history.length ? <p className="text-muted small">No history events.</p> : (
                    <ul className="timeline">{history.map((event) => <li key={event.id}><strong>{event.event_type}</strong>{event.previous_status && `: ${event.previous_status} → ${event.new_status}`}<small>{new Date(event.created_at).toLocaleString()}</small></li>)}</ul>
                  )}
                </div>
              </div>
            ) : <EmptyState title="Select a draft"><p>Choose a record to edit or review history.</p></EmptyState>}
          </div>
        </div>
      )}
    </>
  );
}
