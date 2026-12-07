import { useState } from "react";
import { useLocation } from "react-router-dom";
import { apiRequest } from "../lib/api";
import { ErrorState, EmptyState } from "../components/StateViews";

export default function EmailStudioPage() {
  const location = useLocation();
  const [founder, setFounder] = useState(location.state?.founder || null);
  const [founderId, setFounderId] = useState(location.state?.founder?.founder_id || "");
  const [subject, setSubject] = useState("");
  const [body, setBody] = useState("");
  const [draftId, setDraftId] = useState(null);
  const [provider, setProvider] = useState("");
  const [generating, setGenerating] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const generate = async (regenerate = false) => {
    if (!founderId) return setError("Select a founder from the Find Founders page.");
    setGenerating(true);
    setError("");
    setSuccess("");
    try {
      const data = await apiRequest("/api/outreach/generate", {
        method: "POST",
        body: JSON.stringify({ founder_id: founderId, regenerate }),
      });
      setSubject(data.subject);
      setBody(data.email_body);
      setProvider(data.provider);
      setDraftId(data.outreach_id || null);
      setSuccess("Draft generated. It has not been sent.");
    } catch (err) {
      setError(err.message);
    } finally {
      setGenerating(false);
    }
  };

  const saveDraft = async () => {
    setSaving(true);
    setError("");
    try {
      if (draftId) {
        await apiRequest(`/api/outreach/${draftId}`, { method: "PUT", body: JSON.stringify({ subject, email_body: body }) });
      } else {
        const data = await apiRequest("/api/outreach", { method: "POST", body: JSON.stringify({ founder_id: founderId, subject, email_body: body, status: "drafted" }) });
        setDraftId(data.id);
      }
      setSuccess("Draft saved.");
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  return (
    <>
      <header className="page-header"><div><p className="eyebrow">Drafting</p><h1>Email Studio</h1></div></header>
      <ErrorState message={error} />
      {success && <div className="alert alert-success">{success}</div>}
      {!founder && (
        <EmptyState title="Select a founder">
          <p>Open Find Founders and choose “Create email draft” for a matching founder.</p>
        </EmptyState>
      )}
      {founder && <div className="alert alert-light border"><strong>{founder.founder_name}</strong> · {founder.startup_name}</div>}
      <div className="card panel-card">
        <div className="card-body">
          <label className="form-label" htmlFor="founder-id">Founder ID</label>
          <input id="founder-id" className="form-control mb-3" value={founderId} onChange={(event) => setFounderId(event.target.value)} placeholder="Eligible founder UUID" />
          <button className="btn btn-primary mb-4" disabled={generating} type="button" onClick={() => generate(false)}>{generating ? "Generating..." : "Generate draft"}</button>
          {subject && (
            <>
              {provider && <div className="small text-muted mb-2">Generation provider: {provider}</div>}
              <label className="form-label" htmlFor="subject">Subject</label>
              <input id="subject" className="form-control mb-3" value={subject} onChange={(event) => setSubject(event.target.value)} />
              <label className="form-label" htmlFor="body">Email body</label>
              <textarea id="body" className="form-control email-body" rows={12} value={body} onChange={(event) => setBody(event.target.value)} />
              <div className="d-flex gap-2 mt-3">
                <button className="btn btn-primary" disabled={saving} type="button" onClick={saveDraft}>{saving ? "Saving..." : "Save draft"}</button>
                <button className="btn btn-outline-secondary" disabled={generating} type="button" onClick={() => generate(true)}>Regenerate</button>
              </div>
            </>
          )}
        </div>
      </div>
    </>
  );
}
