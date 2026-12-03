import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Activity,
  Ambulance,
  Clock,
  PlusCircle,
  History,
} from "lucide-react";

import { getMyEmergencies } from "../../services/emergencyService";
import type { Emergency } from "../../types/emergency";

export default function PatientDashboard() {
  const navigate = useNavigate();

  const [emergencies, setEmergencies] = useState<Emergency[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    loadEmergencies();
  }, []);

  const loadEmergencies = async () => {
    try {
      setLoading(true);
      const data = await getMyEmergencies();
      setEmergencies(data);
      setError("");
    } catch {
      setError("Unable to load emergency records.");
    } finally {
      setLoading(false);
    }
  };

  const activeCount = emergencies.filter(
    (item) =>
      !["COMPLETED", "CANCELLED"].includes(item.status)
  ).length;

  const completedCount = emergencies.filter(
    (item) => item.status === "COMPLETED"
  ).length;

  return (
    <div className="dashboard-page">
      <div className="dashboard-heading">
        <div>
          <h1>Patient Dashboard</h1>
          <p>Manage your emergency requests and medical assistance.</p>
        </div>

        <button
          className="primary-button"
          onClick={() => navigate("/patient/emergency")}
        >
          <PlusCircle size={18} />
          Request Emergency
        </button>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <Activity />
          <div>
            <h3>{emergencies.length}</h3>
            <p>Total Requests</p>
          </div>
        </div>

        <div className="stat-card">
          <Clock />
          <div>
            <h3>{activeCount}</h3>
            <p>Active Requests</p>
          </div>
        </div>

        <div className="stat-card">
          <Ambulance />
          <div>
            <h3>{completedCount}</h3>
            <p>Completed Requests</p>
          </div>
        </div>
      </div>

      <section className="dashboard-section">
        <div className="section-heading">
          <h2>Recent Emergencies</h2>

          <button
            className="secondary-button"
            onClick={() => navigate("/patient/history")}
          >
            <History size={16} />
            View History
          </button>
        </div>

        {loading && <p>Loading emergencies...</p>}

        {error && (
          <div className="error-message">
            {error}
            <button onClick={loadEmergencies}>Retry</button>
          </div>
        )}

        {!loading && !error && emergencies.length === 0 && (
          <div className="empty-state">
            <Ambulance size={35} />
            <h3>No emergency requests</h3>
            <p>Your emergency requests will appear here.</p>
          </div>
        )}

        <div className="emergency-list">
          {emergencies.slice(0, 5).map((item) => (
            <div className="emergency-card" key={item._id}>
              <div>
                <h3>{item.emergency_type}</h3>
                <p>
                  {item.created_at
                    ? new Date(item.created_at).toLocaleString()
                    : "Date unavailable"}
                </p>
              </div>

              <span className={`status-badge ${item.status.toLowerCase()}`}>
                {item.status.replace("_", " ")}
              </span>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
