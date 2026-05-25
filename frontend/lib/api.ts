import axios from "axios";

export const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL + "/api/v1",
});

api.interceptors.request.use((config) => {
  const token = typeof window !== "undefined" ? localStorage.getItem("token") : null;
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (r) => r,
  (err) => {
    if (err.response?.status === 401 && typeof window !== "undefined") {
      localStorage.removeItem("token");
      window.location.href = "/";
    }
    return Promise.reject(err);
  }
);

// --- Auth ---
export const login = (email: string, password: string) =>
  api.post<{ access_token: string }>("/auth/login", new URLSearchParams({ username: email, password }));

export const getMe = () => api.get("/auth/me");

// --- Projects ---
export const getProjects = () => api.get("/projects/");
export const createProject = (data: { name: string; description?: string }) => api.post("/projects/", data);
export const getProject = (id: string) => api.get(`/projects/${id}`);

// --- Artifacts ---
export const getArtifacts = (params?: Record<string, string>) => api.get("/artifacts/", { params });
export const createArtifact = (projectId: string, data: object) =>
  api.post("/artifacts/", data, { params: { project_id: projectId } });
export const reviewArtifact = (id: string, decision: string, comment?: string) =>
  api.post(`/artifacts/${id}/review`, { decision, comment });
export const upvoteArtifact = (id: string) => api.post(`/artifacts/${id}/upvote`);
export const getArtifactReviews = (id: string) => api.get(`/artifacts/${id}/reviews`);

// --- Search ---
export const searchArtifacts = (projectId: string, query: string, limit = 5) =>
  api.post("/search/", { project_id: projectId, query, limit });

// --- Users ---
export const getUsers = () => api.get("/users/");
