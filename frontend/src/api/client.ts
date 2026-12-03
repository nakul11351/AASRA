
import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000",
  headers: {
    "Content-Type": "application/json",
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("aasra_token");

  if (token) {
    config.headers.set("Authorization", `Bearer ${token}`);
  } else {
    console.warn("AASRA: No authentication token found.");
  }

  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      console.error(
        "AASRA authentication failed:",
        error.response.data
      );
    }

    return Promise.reject(error);
  }
);

export default api;

