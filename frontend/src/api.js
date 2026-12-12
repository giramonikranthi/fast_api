import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://localhost:8000",
  headers: { "Content-Type": "application/json" },
  timeout: 20000,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

export async function register(payload) {
  const { data } = await api.post("/api/auth/register", payload);
  return data;
}
export async function login(payload) {
  const { data } = await api.post("/api/auth/login", payload);
  return data;
}
export async function getMe() {
  const { data } = await api.get("/api/auth/me");
  return data.user;
}
export async function health() {
  const { data } = await api.get("/health");
  return data;
}
export default api;