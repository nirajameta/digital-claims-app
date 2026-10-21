import axios from "axios";

const api = axios.create({
  baseURL: "",
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export type User = {
  id: string;
  email: string;
  full_name: string;
  phone: string;
  is_active: boolean;
};

export type AuthResponse = {
  access_token: string;
  token_type: string;
  user: User;
};

export type NotificationItem = {
  id: string;
  claim_id: string | null;
  title: string;
  message: string;
  is_read: boolean;
  created_at: string;
};

export type ClaimDocument = {
  id: string;
  original_filename: string;
  content_type: string;
  size_bytes: number;
};

export type Claim = {
  id: string;
  reference_number: string;
  policy_number: string;
  claim_type: string;
  incident_date: string;
  description: string;
  estimated_amount: string;
  status: string;
  confirmation_message: string;
  created_at: string;
  documents: ClaimDocument[];
};

export async function register(payload: {
  email: string;
  password: string;
  full_name: string;
  phone: string;
}) {
  const { data } = await api.post<AuthResponse>("/api/auth/register", payload);
  return data;
}

export async function login(payload: { email: string; password: string }) {
  const { data } = await api.post<AuthResponse>("/api/auth/login", payload);
  return data;
}

export async function me() {
  const { data } = await api.get<User>("/api/auth/me");
  return data;
}

export async function listNotifications() {
  const { data } = await api.get<NotificationItem[]>("/api/notifications");
  return data;
}

export async function markNotificationRead(id: string) {
  const { data } = await api.patch<NotificationItem>(`/api/notifications/${id}/read`);
  return data;
}

export async function markAllNotificationsRead() {
  await api.post("/api/notifications/read-all");
}

export async function listClaims() {
  const { data } = await api.get<Claim[]>("/api/claims");
  return data;
}

export async function getClaim(id: string) {
  const { data } = await api.get<Claim>(`/api/claims/${id}`);
  return data;
}

export async function submitClaim(form: FormData) {
  const { data } = await api.post<Claim>("/api/claims", form);
  return data;
}

export default api;
