const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const PHONE_RE = /^\+?[0-9]{10,15}$/;
const POLICY_RE = /^[A-Z0-9-]{6,32}$/;
const PASSWORD_RE = /^(?=.*[A-Za-z])(?=.*\d).{8,72}$/;
const ALLOWED_TYPES = ["application/pdf", "image/jpeg", "image/png", "image/jpg"];
const MAX_FILE_BYTES = 5 * 1024 * 1024;

export function sanitizeInput(value: string) {
  return value.replace(/[<>]/g, "").replace(/[\u0000-\u001F]/g, "").trim();
}

export function validateRegister(form: {
  full_name: string;
  email: string;
  phone: string;
  password: string;
  confirm_password: string;
}) {
  const errors: Record<string, string> = {};
  const name = sanitizeInput(form.full_name);
  if (name.length < 2) errors.full_name = "Enter your full name.";
  if (!EMAIL_RE.test(form.email.trim().toLowerCase())) errors.email = "Enter a valid email address.";
  const phone = form.phone.replace(/[\s-]/g, "");
  if (!PHONE_RE.test(phone)) errors.phone = "Phone must be 10-15 digits.";
  if (!PASSWORD_RE.test(form.password)) {
    errors.password = "Password must be at least 8 characters and include a letter and a number.";
  }
  if (form.password !== form.confirm_password) errors.confirm_password = "Passwords do not match.";
  return errors;
}

export function validateLogin(form: { email: string; password: string }) {
  const errors: Record<string, string> = {};
  if (!EMAIL_RE.test(form.email.trim().toLowerCase())) errors.email = "Enter a valid email address.";
  if (!form.password) errors.password = "Password is required.";
  return errors;
}

export function validateClaim(form: {
  policy_number: string;
  claim_type: string;
  incident_date: string;
  description: string;
  estimated_amount: string;
  files: File[];
}) {
  const errors: Record<string, string> = {};
  const policy = sanitizeInput(form.policy_number).toUpperCase().replace(/\s/g, "");
  if (!POLICY_RE.test(policy)) errors.policy_number = "Policy number must be 6-32 letters, numbers, or hyphens.";
  if (!["auto", "home", "health", "life", "other"].includes(form.claim_type)) {
    errors.claim_type = "Select a valid claim type.";
  }
  if (!form.incident_date) {
    errors.incident_date = "Incident date is required.";
  } else {
    const date = new Date(form.incident_date);
    const today = new Date();
    today.setHours(23, 59, 59, 999);
    if (date > today) errors.incident_date = "Incident date cannot be in the future.";
  }
  if (sanitizeInput(form.description).length < 20) {
    errors.description = "Describe what happened in at least 20 characters.";
  }
  const amount = Number(form.estimated_amount);
  if (Number.isNaN(amount) || amount < 0 || amount > 10_000_000) {
    errors.estimated_amount = "Enter a valid amount between 0 and 10,000,000.";
  }
  if (form.files.length > 5) errors.files = "You can upload up to 5 documents.";
  const invalid = form.files.find(
    (file) => !ALLOWED_TYPES.includes(file.type) || file.size > MAX_FILE_BYTES || file.size === 0
  );
  if (invalid) errors.files = "Each file must be a PDF/JPG/PNG and 5 MB or smaller.";
  return errors;
}
