import api from "../api/client";

import type {
  Emergency,
  EmergencyRequest,
} from "../types/emergency";

// Create emergency
export const createEmergency = async (
  data: EmergencyRequest
) => {
  const response = await api.post("/emergencies/", data);
  return response.data;
};

// Get logged-in patient's emergencies
export const getMyEmergencies = async (): Promise<Emergency[]> => {
  const response = await api.get("/emergencies/my");

  const data = response.data;

  if (Array.isArray(data)) return data;
  if (Array.isArray(data?.emergencies)) return data.emergencies;
  if (Array.isArray(data?.requests)) return data.requests;
  if (Array.isArray(data?.items)) return data.items;

  console.error("Unexpected emergency response:", data);
  return [];
};

// Get emergency by ID
export const getEmergencyById = async (
  id: string
): Promise<Emergency> => {
  const response = await api.get(`/emergencies/${id}`);
  return response.data;
};

// Get dispatcher queue
export const getDispatcherQueue = async (): Promise<Emergency[]> => {
  const response = await api.get("/emergencies/");

  return Array.isArray(response.data)
    ? response.data
    : [];
};

// Automatically allocate an ambulance
export const allocateAmbulance = async (
  emergencyId: string
) => {
  const response = await api.post("/dispatch/allocate", {
    emergency_id: emergencyId,
  });

  return response.data;
};
