import { FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { sanitizeInput, validateLogin } from "../validation";

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ email: "", password: "" });
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [serverError, setServerError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    const nextErrors = validateLogin(form);
    setErrors(nextErrors);
    setServerError("");
    if (Object.keys(nextErrors).length) return;
    setSubmitting(true);
    try {
      await login(sanitizeInput(form.email).toLowerCase(), form.password);
      navigate("/");
    } catch (error: unknown) {
      const message =
        (error as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        "Unable to sign in. Check your details and try again.";
      setServerError(typeof message === "string" ? message : "Unable to sign in.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-card">
        <div className="brand compact">
          <span className="brand-mark">HM</span>
          <div>
            <strong>Harbor Mutual</strong>
            <p>Sign in to manage claims</p>
          </div>
        </div>
        <form onSubmit={onSubmit} noValidate>
          {serverError ? <p className="alert">{serverError}</p> : null}
          <label>
            Email
            <input
              type="email"
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              autoComplete="email"
            />
            {errors.email ? <span>{errors.email}</span> : null}
          </label>
          <label>
            Password
            <input
              type="password"
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              autoComplete="current-password"
            />
            {errors.password ? <span>{errors.password}</span> : null}
          </label>
          <button type="submit" disabled={submitting}>
            {submitting ? "Signing in..." : "Sign in"}
          </button>
        </form>
        <p className="muted">
          New policyholder? <Link to="/register">Create an account</Link>
        </p>
      </div>
    </div>
  );
}
