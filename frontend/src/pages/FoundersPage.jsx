import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { apiRequest } from "../lib/api";
import { LoadingState, ErrorState, EmptyState } from "../components/StateViews";

export default function FoundersPage() {
  const [data, setData] = useState(null);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  useEffect(() => {
    setLoading(true);
    apiRequest(`/api/matching/founders?page=${page}&page_size=12`)
      .then(setData)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [page]);

  const selectFounder = (founder) => navigate("/email-studio", { state: { founder } });

  return (
    <>
      <header className="page-header"><div><p className="eyebrow">Discovery</p><h1>Find Founders</h1></div></header>
      <ErrorState message={error} />
      {loading ? <LoadingState label="Ranking founders..." /> : !data?.items?.length ? (
        <EmptyState title="No recommendations yet">
          <p>Complete your profile and add skills or projects to improve founder matches.</p>
        </EmptyState>
      ) : (
        <>
          <div className="founder-grid">
            {data.items.map((item) => (
              <article className="card founder-card" key={`${item.founder_id}-${item.startup_id}`}>
                <div className="card-body">
                  <div className="d-flex justify-content-between gap-2">
                    <div><h2 className="h5 mb-1">{item.founder_name}</h2><p className="text-muted mb-2">{item.designation || "Founder"} · {item.startup_name}</p></div>
                    <span className="match-score">{Number(item.match_score).toFixed(0)}%</span>
                  </div>
                  {item.industry && <span className="badge text-bg-light mb-3">{item.industry}</span>}
                  <p className="small">{item.explanation}</p>
                  {item.shared_skills?.length > 0 && <div className="tag-list">{item.shared_skills.map((skill) => <span key={skill}>{skill}</span>)}</div>}
                  {item.contact && <p className="small mt-3 mb-0">Contact: <strong>{item.contact.verification_status}</strong>{item.contact.email ? ` · ${item.contact.email}` : ""}</p>}
                  <button className="btn btn-primary w-100 mt-3" type="button" onClick={() => selectFounder(item)}>Create email draft</button>
                </div>
              </article>
            ))}
          </div>
          <nav className="pagination-bar" aria-label="Founder matches pagination">
            <button className="btn btn-outline-secondary" disabled={page <= 1} onClick={() => setPage((value) => value - 1)}>Previous</button>
            <span>Page {data.page} of {data.total_pages}</span>
            <button className="btn btn-outline-secondary" disabled={page >= data.total_pages} onClick={() => setPage((value) => value + 1)}>Next</button>
          </nav>
        </>
      )}
    </>
  );
}
