import axios from "axios";

export const api = axios.create({
  baseURL: "/api",
  headers: { "Content-Type": "application/json" },
});

export const createInteraction = (payload) => api.post("/interactions", payload);
export const searchHcps = (q) => api.get(`/hcps?q=${encodeURIComponent(q)}`);
export const sendChatMessage = (message, sessionId) =>
  api.post("/chat", { message, session_id: sessionId });
