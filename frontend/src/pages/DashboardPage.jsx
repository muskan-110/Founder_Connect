import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiRequest } from "../lib/api";
import { LoadingState, ErrorState, EmptyState } from "../components/StateViews";

export default function DashboardPage() {
  const [profile, setProfile] = useState(null);
  const [matches, setMatches] = useState(null);
  const [outreach, setOutreach] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([
      apiRequest("/api/profiles/me").catch(() => null),
      apiRequest("/api/matching/founders?page=1&page_size=1").catch(() => null),
      apiRequest("/api/outreach?page=1&page_size=1").catch(() => null),
    ]).then(([profileData, matchData, outreachData]) => {
      setProfile(profileData);
      setMatches(matchData);
      setOutreach(outreachData);
    }).catch((err) => setError(err.message)).finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingState label="Loading dashboard..." />;

  const completion = profile
    ? [profile.full_name, profile.email, profile.education, profile.skills?.length, profile.resume_original_filename].filter(Boolean).length
    : 0;

  return (
    <>
      <header className="page-header"><div><p className="eyebrow">Workspace</p><h1>Dashboard</h1></div></header>
      <ErrorState message={error} />
      <div className="row g-3 mb-4">
        <div className="col-md-4"><div className="metric-card"><span>Profile completion</span><strong>{completion}/5</strong></div></div>
        <div className="col-md-4"><div className="metric-card"><span>Founder recommendations</span><strong>{matches?.total ?? 0}</strong></div></div>
        <div className="col-md-4"><div className="metric-card"><span>Saved drafts</span><strong>{outreach?.total ?? 0}</strong></div></div>
      </div>
      {!profile ? (
        <EmptyState title="Create your profile">
          <p>Upload a resume or enter your details to begin finding relevant founders.</p>
          <Link className="btn btn-primary" to="/profile">Complete profile</Link>
        </EmptyState>
      ) : (
        <div className="card panel-card">
          <div className="card-body">
            <h2 className="h5">Next steps</h2>
            <div className="d-flex flex-wrap gap-2 mt-3">
              <Link className="btn btn-primary" to="/founders">Find founders</Link>
              <Link className="btn btn-outline-primary" to="/email-studio">Open Email Studio</Link>
              <Link className="btn btn-outline-secondary" to="/outreach">View outreach</Link>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
