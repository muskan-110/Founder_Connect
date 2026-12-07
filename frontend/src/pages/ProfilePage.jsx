import { useEffect, useState } from "react";
import { apiRequest } from "../lib/api";
import { ErrorState, LoadingState } from "../components/StateViews";

const emptyProfile = { full_name: "", email: "", education: "", university: "", skills: [], interests: [], projects: [], experience: [], certifications: [], career_goal: "" };

function asEntryList(value) {
  if (Array.isArray(value)) return value.filter((item) => item && typeof item === "object");
  if (value && typeof value === "object") return [value];
  return [];
}

export default function ProfilePage() {
  const [profile, setProfile] = useState(emptyProfile);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const load = async () => {
    setLoading(true);
    setError("");
    try {
      const data = await apiRequest("/api/profiles/me").catch((err) => {
        if (err.message.includes("not found")) return null;
        throw err;
      });
      if (data) setProfile({ ...emptyProfile, ...data, skills: data.skills || [], interests: data.interests || [], projects: asEntryList(data.projects), experience: asEntryList(data.experience), certifications: data.certifications || [] });
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const save = async (event) => {
    event.preventDefault();
    setSaving(true);
    setError("");
    setSuccess("");
    try {
      let data;
      if (profile.id) data = await apiRequest(`/api/profiles/${profile.id}`, { method: "PUT", body: JSON.stringify(profile) });
      else data = await apiRequest("/api/profiles", { method: "POST", body: JSON.stringify(profile) });
      setProfile({ ...emptyProfile, ...data, skills: data.skills || [], interests: data.interests || [], projects: asEntryList(data.projects), experience: asEntryList(data.experience), certifications: data.certifications || [] });
      setSuccess("Profile saved.");
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  const upload = async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;
    setUploading(true);
    setError("");
    setSuccess("");
    const form = new FormData();
    form.append("resume", file);
    try {
      const data = await apiRequest("/api/profiles/resume/upload", { method: "POST", body: form });
      setProfile((current) => ({
        ...current,
        ...data.extracted,
        skills: data.extracted.skills || [],
        projects: data.extracted.projects || [],
        experience: data.extracted.experience || [],
        certifications: data.extracted.certifications || [],
        resume_original_filename: data.resume_filename,
        resume_mime_type: "application/pdf",
        resume_size_bytes: data.resume_size_bytes,
      }));
      setSuccess("Resume extracted. Review the fields before saving.");
    } catch (err) {
      setError(err.message);
    } finally {
      setUploading(false);
      event.target.value = "";
    }
  };

  const removeResume = async () => {
    setError("");
    try {
      await apiRequest("/api/profiles/resume", { method: "DELETE" });
      setProfile((current) => ({ ...current, resume_original_filename: null, resume_mime_type: null, resume_size_bytes: null }));
      setSuccess("Resume deleted.");
    } catch (err) {
      setError(err.message);
    }
  };

  if (loading) return <LoadingState label="Loading profile..." />;

  const updateArray = (field, value) => setProfile((current) => ({ ...current, [field]: value.split(",").map((item) => item.trim()).filter(Boolean) }));
  const updateEntry = (field, index, key, value) => setProfile((current) => ({
    ...current,
    [field]: (current[field] || []).map((entry, entryIndex) => entryIndex === index ? { ...entry, [key]: value } : entry),
  }));
  const addEntry = (field, entry) => setProfile((current) => ({ ...current, [field]: [...(current[field] || []), entry] }));
  const removeEntry = (field, index) => setProfile((current) => ({
    ...current,
    [field]: (current[field] || []).filter((_, entryIndex) => entryIndex !== index),
  }));

  return (
    <>
      <header className="page-header"><div><p className="eyebrow">Account</p><h1>My Profile</h1></div></header>
      {error && <ErrorState message={error} />}
      {success && <div className="alert alert-success">{success}</div>}
      <div className="card panel-card mb-4">
        <div className="card-body">
          <h2 className="h5">Resume</h2>
          <p className="text-muted">PDF only, up to 5 MB.</p>
          {profile.resume_original_filename && <div className="alert alert-light border"><strong>{profile.resume_original_filename}</strong> <span className="text-muted">Private resume</span></div>}
          <input className="form-control" type="file" accept="application/pdf,.pdf" onChange={upload} disabled={uploading} />
          {uploading && <div className="mt-2 text-primary">Extracting resume...</div>}
          {profile.resume_original_filename && <button className="btn btn-outline-danger btn-sm mt-3" type="button" onClick={removeResume}>Delete resume</button>}
        </div>
      </div>
      <form className="card panel-card" onSubmit={save}>
        <div className="card-body">
          <div className="row g-3">
            <div className="col-md-6"><label className="form-label">Name</label><input className="form-control" value={profile.full_name || ""} onChange={(event) => setProfile({ ...profile, full_name: event.target.value })} /></div>
            <div className="col-md-6"><label className="form-label">Email</label><input className="form-control" type="email" value={profile.email || ""} onChange={(event) => setProfile({ ...profile, email: event.target.value })} /></div>
            <div className="col-md-6"><label className="form-label">Education</label><input className="form-control" value={profile.education || ""} onChange={(event) => setProfile({ ...profile, education: event.target.value })} /></div>
            <div className="col-md-6"><label className="form-label">University</label><input className="form-control" value={profile.university || ""} onChange={(event) => setProfile({ ...profile, university: event.target.value })} /></div>
            <div className="col-md-6"><label className="form-label">Skills (comma separated)</label><input className="form-control" value={(profile.skills || []).join(", ")} onChange={(event) => updateArray("skills", event.target.value)} /></div>
            <div className="col-md-6"><label className="form-label">Interests (comma separated)</label><input className="form-control" value={(profile.interests || []).join(", ")} onChange={(event) => updateArray("interests", event.target.value)} /></div>
            <div className="col-md-6">
              <label className="form-label" htmlFor="certifications">Certifications (one per line)</label>
              <textarea id="certifications" className="form-control" rows={3} value={(profile.certifications || []).join("\n")} onChange={(event) => setProfile({ ...profile, certifications: event.target.value.split("\n").map((item) => item.trim()).filter(Boolean) })} />
            </div>
            <div className="col-md-6"><label className="form-label">Career goal</label><input className="form-control" value={profile.career_goal || ""} onChange={(event) => setProfile({ ...profile, career_goal: event.target.value })} /></div>
            <div className="col-12">
              <div className="d-flex justify-content-between align-items-center mb-2">
                <h3 className="h6 mb-0">Projects</h3>
                <button className="btn btn-outline-primary btn-sm" type="button" onClick={() => addEntry("projects", { name: "", description: "", technologies: [] })}>Add project</button>
              </div>
              {(profile.projects || []).map((project, index) => (
                <div className="border rounded p-3 mb-3" key={`project-${index}`}>
                  <div className="d-flex justify-content-between align-items-center mb-3">
                    <strong>Project {index + 1}</strong>
                    <button className="btn btn-outline-danger btn-sm" type="button" onClick={() => removeEntry("projects", index)} aria-label={`Remove project ${index + 1}`}>Remove</button>
                  </div>
                  <div className="row g-3">
                    <div className="col-md-6"><label className="form-label" htmlFor={`project-name-${index}`}>Name</label><input id={`project-name-${index}`} className="form-control" value={project.name || ""} onChange={(event) => updateEntry("projects", index, "name", event.target.value)} /></div>
                    <div className="col-md-6"><label className="form-label" htmlFor={`project-tech-${index}`}>Technologies (comma separated)</label><input id={`project-tech-${index}`} className="form-control" value={(project.technologies || []).join(", ")} onChange={(event) => updateEntry("projects", index, "technologies", event.target.value.split(",").map((item) => item.trim()).filter(Boolean))} /></div>
                    <div className="col-12"><label className="form-label" htmlFor={`project-description-${index}`}>Description</label><textarea id={`project-description-${index}`} className="form-control" rows={3} value={project.description || ""} onChange={(event) => updateEntry("projects", index, "description", event.target.value)} /></div>
                  </div>
                </div>
              ))}
              {!(profile.projects || []).length && <p className="text-muted mb-0">No projects added.</p>}
            </div>
            <div className="col-12">
              <div className="d-flex justify-content-between align-items-center mb-2">
                <h3 className="h6 mb-0">Work experience</h3>
                <button className="btn btn-outline-primary btn-sm" type="button" onClick={() => addEntry("experience", { title: "", organization: "", duration: "", description: "" })}>Add experience</button>
              </div>
              {(profile.experience || []).map((item, index) => (
                <div className="border rounded p-3 mb-3" key={`experience-${index}`}>
                  <div className="d-flex justify-content-between align-items-center mb-3">
                    <strong>Experience {index + 1}</strong>
                    <button className="btn btn-outline-danger btn-sm" type="button" onClick={() => removeEntry("experience", index)} aria-label={`Remove experience ${index + 1}`}>Remove</button>
                  </div>
                  <div className="row g-3">
                    <div className="col-md-6"><label className="form-label" htmlFor={`experience-title-${index}`}>Role</label><input id={`experience-title-${index}`} className="form-control" value={item.title || ""} onChange={(event) => updateEntry("experience", index, "title", event.target.value)} /></div>
                    <div className="col-md-6"><label className="form-label" htmlFor={`experience-org-${index}`}>Organization</label><input id={`experience-org-${index}`} className="form-control" value={item.organization || ""} onChange={(event) => updateEntry("experience", index, "organization", event.target.value)} /></div>
                    <div className="col-md-6"><label className="form-label" htmlFor={`experience-duration-${index}`}>Dates</label><input id={`experience-duration-${index}`} className="form-control" value={item.duration || ""} onChange={(event) => updateEntry("experience", index, "duration", event.target.value)} /></div>
                    <div className="col-12"><label className="form-label" htmlFor={`experience-description-${index}`}>Description</label><textarea id={`experience-description-${index}`} className="form-control" rows={3} value={item.description || ""} onChange={(event) => updateEntry("experience", index, "description", event.target.value)} /></div>
                  </div>
                </div>
              ))}
              {!(profile.experience || []).length && <p className="text-muted mb-0">No experience added.</p>}
            </div>
          </div>
          <button className="btn btn-primary mt-4" disabled={saving} type="submit">{saving ? "Saving..." : "Save profile"}</button>
        </div>
      </form>
    </>
  );
}
