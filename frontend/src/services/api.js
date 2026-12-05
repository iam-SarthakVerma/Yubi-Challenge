import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000",
  headers: {
    "Content-Type": "application/json",
  },
});

export const getCallHistory = async (limit = 100) => {
  const response = await api.get(`/api/history?limit=${limit}`);
  return response.data;
};

export const getCallDetails = async (callId) => {
  const response = await api.get(
    `/api/history/${encodeURIComponent(callId)}`
  );
  return response.data;
};

export const analyzeCall = async (payload) => {
  const response = await api.post("/api/analyze", payload);
  return response.data;
};

export default api;
