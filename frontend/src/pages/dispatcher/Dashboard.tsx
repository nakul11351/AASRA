import { useEffect, useState } from "react";
import {
  Ambulance,
  AlertTriangle,
  RefreshCw,
} from "lucide-react";
import toast from "react-hot-toast";

import {
  getDispatcherQueue,
  allocateAmbulance,
} from "../../services/emergencyService";

import type { Emergency } from "../../types/emergency";

export default function DispatcherDashboard() {
  const [emergencies, setEmergencies] = useState<Emergency[]>([]);
  const [loading, setLoading] = useState(true);
  const [assigningId, setAssigningId] = useState<string | null>(null);

  const loadQueue = async () => {
    try {
      const data = await getDispatcherQueue();
      setEmergencies(data);
    } catch (error) {
      console.error("Queue loading error:", error);
      toast.error("Unable to load emergency queue.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadQueue();

    const interval = window.setInterval(loadQueue, 15000);

    return () => window.clearInterval(interval);
  }, []);

  const handleAssign = async (emergencyId: string) => {
    try {
      setAssigningId(emergencyId);

      const result = await allocateAmbulance(emergencyId);

      toast.success(
        result.message || "Ambulance allocation processed."
      );

      await loadQueue();
    } catch (error: any) {
      console.error(
        "Ambulance allocation error:",
        error.response?.data || error
      );

      const detail = error.response?.data?.detail;

      toast.error(
        typeof detail === "string"
          ? detail
          : "Unable to allocate ambulance."
      );
    } finally {
      setAssigningId(null);
    }
  };

  const pending = emergencies.filter(
    (item) => item.status === "PENDING"
  ).length;

  const active = emergencies.filter((item) =>
    ["ASSIGNED", "ACCEPTED", "EN_ROUTE", "ARRIVED"].includes(
      item.status
    )
  ).length;

  return (
    <div className="dashboard-page">
      <div className="dashboard-heading">
        <div>
          <h1>Dispatcher Dashboard</h1>
          <p>
            Monitor emergency requests and manage ambulance allocation.
          </p>
        </div>

        <button
          className="secondary-button"
          onClick={loadQueue}
          disabled={loading}
        >
          <RefreshCw size={16} />
          Refresh Queue
        </button>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <AlertTriangle />
          <div>
            <h3>{pending}</h3>
            <p>Pending Emergencies</p>
          </div>
        </div>

        <div className="stat-card">
          <Ambulance />
          <div>
            <h3>{active}</h3>
            <p>Active Emergencies</p>
          </div>
        </div>

        <div className="stat-card">
          <RefreshCw />
          <div>
            <h3>{emergencies.length}</h3>
            <p>Total in Queue</p>
          </div>
        </div>
      </div>

      <section className="dashboard-section">
        <h2>Emergency Queue</h2>

        {loading && <p>Loading emergency queue...</p>}

        {!loading && emergencies.length === 0 && (
          <div className="empty-state">
            <Ambulance size={35} />
            <h3>No emergency requests</h3>
          </div>
        )}

        <div className="dispatcher-list">
          {emergencies.map((item) => (
            <div className="dispatcher-card" key={item._id}>
              <div className="dispatcher-card-heading">
                <div>
                  <h3>{item.emergency_type}</h3>
                  <p>Request ID: {item._id}</p>
                </div>

                <span
                  className={`status-badge ${item.status.toLowerCase()}`}
                >
                  {item.status.replace("_", " ")}
                </span>
              </div>

              <p className="priority-text">
                Priority: {item.priority ?? "Not specified"}
              </p>

              {item.description && (
                <p>{item.description}</p>
              )}

              {item.status === "PENDING" && (
                <button
                  className="primary-button"
                  disabled={assigningId === item._id}
                  onClick={() => handleAssign(item._id)}
                >
                  {assigningId === item._id
                    ? "Allocating..."
                    : "Allocate Ambulance"}
                </button>
              )}

              {item.status !== "PENDING" && (
                <p className="allocation-info">
                  Allocation/status: {item.status.replace("_", " ")}
                </p>
              )}
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
