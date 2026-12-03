export type EmergencyStatus =
  | "PENDING"
  | "ASSIGNED"
  | "GOING_TO_PATIENT"
  | "PATIENT_PICKED"
  | "GOING_TO_HOSPITAL"
  | "COMPLETED"
  | "CANCELLED";

export interface Emergency {
  _id: string;
  emergency_type: string;
  description?: string;
  status: EmergencyStatus;
  priority?: string;
  created_at?: string;
  ambulance_id?: string;
  hospital_name?: string;
}

export interface EmergencyRequest {
  emergency_type: string;
  description: string;
  latitude: number;
  longitude: number;
  severity: "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
}
