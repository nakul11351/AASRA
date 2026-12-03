import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Ambulance, MapPin, RefreshCw } from "lucide-react";

import { getMyEmergencies } from "../../services/emergencyService";
import type { Emergency } from "../../types/emergency";

export default function EmergencyHistory() {
  const [records, setRecords] = useState<Emergency[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const navigate = useNavigate();

  const loadRecords = async () => {
    try {
      setLoading(true);
      const data = await getMyEmergencies();
      setRecords(data);
      setError("");
    } catch {
      setError("Unable to load emergency history.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadRecords();
  }, []);

  return (
    <div className="dashboard-page">
      <div className="dashboard-heading">
        <div>
          <h1>Emergency History</h1>
          <p>View your previous and ongoing emergency requests.</p>
        </div>

        <button className="secondary-button" onClick={loadRecords}>
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      {loading && <p>Loading records...</p>}

      {error && <p className="error-message">{error}</p>}

      {!loading && !error && records.length === 0 && (
        <div className="empty-state">
          <Ambulance size={35} />
          <h3>No records found</h3>
        </div>
      )}

      <div className="history-list">
        {records.map((record) => (
          <div className="history-card" key={record._id}>
            <div className="history-top">
              <div>
                <h3>{record.emergency_type}</h3>
                <p>
                  Request ID: {record._id}
                </p>
              </div>

              <span className={`status-badge ${record.status.toLowerCase()}`}>
                {record.status.replace("_", " ")}
              </span>
            </div>

            <div className="history-details">
              <p>
                <MapPin size={16} />
                {record.hospital_name || "Hospital not assigned"}
              </p>

              <p>
                <Ambulance size={16} />
                {record.ambulance_id
                  ? `Ambulance: ${record.ambulance_id}`
                  : "Ambulance not assigned"}
              </p>
            </div>

            <button
              className="secondary-button"
              onClick={() =>
                navigate(`/patient/tracking/${record._id}`)
              }
            >
              View Tracking
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
