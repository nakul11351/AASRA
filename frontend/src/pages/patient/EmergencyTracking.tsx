import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { Ambulance, RefreshCw } from "lucide-react";

import { getEmergencyById } from "../../services/emergencyService";
import type { Emergency } from "../../types/emergency";

const steps = [
  "PENDING",
  "ASSIGNED",
  "ACCEPTED",
  "EN_ROUTE",
  "ARRIVED",
  "COMPLETED",
];

export default function EmergencyTracking() {
  const { id } = useParams<{ id: string }>();

  const [emergency, setEmergency] = useState<Emergency | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadTracking = async () => {
    if (!id) return;

    try {
      const data = await getEmergencyById(id);
      setEmergency(data);
      setError("");
    } catch {
      setError("Unable to load tracking information.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadTracking();

    const interval = window.setInterval(loadTracking, 10000);

    return () => window.clearInterval(interval);
  }, [id]);

  if (loading) {
    return <div className="dashboard-page">Loading tracking...</div>;
  }

  if (error || !emergency) {
    return <div className="dashboard-page error-message">{error || "Emergency not found."}</div>;
  }

  const currentStep = steps.indexOf(emergency.status);

  return (
    <div className="dashboard-page">
      <h1>Emergency Tracking</h1>
      <p>Request ID: {emergency._id}</p>

      <div className="tracking-card">
        <Ambulance size={35} />

        <h2>{emergency.emergency_type}</h2>

        <span className={`status-badge ${emergency.status.toLowerCase()}`}>
          {emergency.status.replace("_", " ")}
        </span>

        <p>
          Ambulance: {emergency.ambulance_id || "Not assigned"}
        </p>

        <p>
          Hospital: {emergency.hospital_name || "Not assigned"}
        </p>

        <button className="secondary-button" onClick={loadTracking}>
          <RefreshCw size={16} />
          Refresh Status
        </button>
      </div>

      <section className="dashboard-section tracking-timeline">
        <h2>Request Progress</h2>

        {steps.map((step, index) => (
          <div className="timeline-step" key={step}>
            <div
              className={
                currentStep >= index
                  ? "timeline-dot active"
                  : "timeline-dot"
              }
            />

            <div>
              <strong>{step.replace("_", " ")}</strong>
              <p>
                {currentStep > index
                  ? "Completed"
                  : currentStep === index
                    ? "Current status"
                    : "Waiting"}
              </p>
            </div>
          </div>
        ))}

        {emergency.status === "CANCELLED" && (
          <p className="error-message">This emergency request was cancelled.</p>
        )}
      </section>
    </div>
  );
}
