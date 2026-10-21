import { FormEvent, useState } from "react";
import { useNavigate } from "react-router-dom";
import { submitClaim } from "../api/client";
import { sanitizeInput, validateClaim } from "../validation";

export default function SubmitClaim() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    policy_number: "",
    claim_type: "auto",
    incident_date: "",
    description: "",
    estimated_amount: "",
  });
  const [files, setFiles] = useState<File[]>([]);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [serverError, setServerError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    const nextErrors = validateClaim({ ...form, files });
    setErrors(nextErrors);
    setServerError("");
    if (Object.keys(nextErrors).length) return;
    const payload = new FormData();
    payload.append("policy_number", sanitizeInput(form.policy_number).toUpperCase());
    payload.append("claim_type", form.claim_type);
    payload.append("incident_date", form.incident_date);
    payload.append("description", sanitizeInput(form.description));
    payload.append("estimated_amount", form.estimated_amount);
    files.forEach((file) => payload.append("files", file));
    setSubmitting(true);
    try {
      await submitClaim(payload);
      navigate("/");
    } catch (error: unknown) {
      const detail = (error as { response?: { data?: { detail?: unknown } } })?.response?.data?.detail;
      setServerError(typeof detail === "string" ? detail : "Claim could not be submitted. Check the form and try again.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <section>
      <header className="page-header">
        <div>
          <p className="eyebrow">Online claim</p>
          <h1>Submit an insurance claim</h1>
          <p className="muted">Upload supporting documents. You will receive a confirmation in your task list.</p>
        </div>
      </header>
      <form className="card form-grid" onSubmit={onSubmit} noValidate>
        {serverError ? <p className="alert">{serverError}</p> : null}
        <label>
          Policy number
          <input
            value={form.policy_number}
            onChange={(e) => setForm({ ...form, policy_number: e.target.value })}
            placeholder="POL-123456"
          />
          {errors.policy_number ? <span>{errors.policy_number}</span> : null}
        </label>
        <label>
          Claim type
          <select value={form.claim_type} onChange={(e) => setForm({ ...form, claim_type: e.target.value })}>
            <option value="auto">Auto</option>
            <option value="home">Home</option>
            <option value="health">Health</option>
            <option value="life">Life</option>
            <option value="other">Other</option>
          </select>
          {errors.claim_type ? <span>{errors.claim_type}</span> : null}
        </label>
        <label>
          Incident date
          <input
            type="date"
            value={form.incident_date}
            onChange={(e) => setForm({ ...form, incident_date: e.target.value })}
          />
          {errors.incident_date ? <span>{errors.incident_date}</span> : null}
        </label>
        <label>
          Estimated amount
          <input
            type="number"
            min="0"
            step="0.01"
            value={form.estimated_amount}
            onChange={(e) => setForm({ ...form, estimated_amount: e.target.value })}
          />
          {errors.estimated_amount ? <span>{errors.estimated_amount}</span> : null}
        </label>
        <label className="full">
          Description
          <textarea
            rows={5}
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
            placeholder="Describe the incident, location, and any injuries or damage."
          />
          {errors.description ? <span>{errors.description}</span> : null}
        </label>
        <label className="full">
          Supporting documents (PDF, JPG, PNG — max 5 files, 5 MB each)
          <input
            type="file"
            multiple
            accept=".pdf,.jpg,.jpeg,.png,application/pdf,image/jpeg,image/png"
            onChange={(e) => setFiles(Array.from(e.target.files || []))}
          />
          {errors.files ? <span>{errors.files}</span> : null}
          {files.length ? <small>{files.length} file(s) selected</small> : null}
        </label>
        <div className="full">
          <button type="submit" disabled={submitting}>
            {submitting ? "Submitting..." : "Submit claim"}
          </button>
        </div>
      </form>
    </section>
  );
}
