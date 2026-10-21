import { FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { sanitizeInput, validateRegister } from "../validation";

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    full_name: "",
    email: "",
    phone: "",
    password: "",
    confirm_password: "",
  });
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [serverError, setServerError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    const nextErrors = validateRegister(form);
    setErrors(nextErrors);
    setServerError("");
    if (Object.keys(nextErrors).length) return;
    setSubmitting(true);
    try {
      await register({
        full_name: sanitizeInput(form.full_name),
        email: sanitizeInput(form.email).toLowerCase(),
        phone: form.phone.replace(/[\s-]/g, ""),
        password: form.password,
      });
      navigate("/");
    } catch (error: unknown) {
      const detail = (error as { response?: { data?: { detail?: string } } })?.response?.data?.detail;
      setServerError(typeof detail === "string" ? detail : "Unable to create your account.");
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
            <strong>Create your portal account</strong>
            <p>Self-register as a policyholder</p>
          </div>
        </div>
        <form onSubmit={onSubmit} noValidate>
          {serverError ? <p className="alert">{serverError}</p> : null}
          <label>
            Full name
            <input value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
            {errors.full_name ? <span>{errors.full_name}</span> : null}
          </label>
          <label>
            Email
            <input type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
            {errors.email ? <span>{errors.email}</span> : null}
          </label>
          <label>
            Phone
            <input value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
            {errors.phone ? <span>{errors.phone}</span> : null}
          </label>
          <label>
            Password
            <input
              type="password"
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
            />
            {errors.password ? <span>{errors.password}</span> : null}
          </label>
          <label>
            Confirm password
            <input
              type="password"
              value={form.confirm_password}
              onChange={(e) => setForm({ ...form, confirm_password: e.target.value })}
            />
            {errors.confirm_password ? <span>{errors.confirm_password}</span> : null}
          </label>
          <button type="submit" disabled={submitting}>
            {submitting ? "Creating account..." : "Register"}
          </button>
        </form>
        <p className="muted">
          Already registered? <Link to="/login">Sign in</Link>
        </p>
      </div>
    </div>
  );
}
