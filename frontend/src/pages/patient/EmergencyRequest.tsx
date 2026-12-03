import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { MapPin, Ambulance } from "lucide-react";
import toast from "react-hot-toast";

import { createEmergency } from "../../services/emergencyService";

export default function EmergencyRequest() {
  const navigate = useNavigate();

  const [type, setType] = useState("MEDICAL");
  const [description, setDescription] = useState("");
  const [severity, setSeverity] = useState<
    "LOW" | "MEDIUM" | "HIGH" | "CRITICAL"
  >("HIGH");

  const [location, setLocation] = useState<{
    latitude: number;
    longitude: number;
  } | null>(null);

  const [loading, setLoading] = useState(false);

  const getLocation = () => {
    if (!navigator.geolocation) {
      toast.error("Geolocation is not supported by this browser.");
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        setLocation({
          latitude: position.coords.latitude,
          longitude: position.coords.longitude,
        });

        toast.success("Location captured successfully.");
      },
      (error) => {
        console.error("Location error:", error);

        if (error.code === error.PERMISSION_DENIED) {
          toast.error("Location permission denied. Please allow access.");
        } else if (error.code === error.TIMEOUT) {
          toast.error("Location request timed out. Try again.");
        } else {
          toast.error("Unable to get your location.");
        }
      },
      {
        enableHighAccuracy: true,
        timeout: 15000,
        maximumAge: 0,
      }
    );
  };

  const submitRequest = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!location) {
      toast.error("Please capture your current location.");
      return;
    }

    if (!description.trim()) {
      toast.error("Please describe the emergency.");
      return;
    }

    try {
      setLoading(true);

      const response = await createEmergency({
        emergency_type: type,
        description: description.trim(),
        severity,
        latitude: location.latitude,
        longitude: location.longitude,
      });

      console.log("Emergency created:", response);

      toast.success("Emergency request submitted successfully!");

      navigate("/patient/history");

    } catch (error: any) {
      console.error(
        "Emergency submission error:",
        error.response?.data || error
      );

      const detail = error.response?.data?.detail;

      if (Array.isArray(detail)) {
        const messages = detail.map((item: any) => {
          const field = item.loc?.slice(1).join(".");
          return `${field ? field + ": " : ""}${item.msg}`;
        });

        toast.error(messages.join(", "));
      } else if (typeof detail === "string") {
        toast.error(detail);
      } else {
        toast.error("Unable to submit emergency. Please try again.");
      }

    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="dashboard-page">
      <div className="dashboard-heading">
        <div>
          <h1>Request Emergency Assistance</h1>
          <p>
            Submit your emergency details to the AASRA response team.
          </p>
        </div>
      </div>

      <form
        className="dashboard-section emergency-form"
        onSubmit={submitRequest}
      >
        <label>Emergency Type</label>

        <select
          value={type}
          onChange={(e) => setType(e.target.value)}
          required
        >
          <option value="MEDICAL">Medical Emergency</option>
          <option value="ACCIDENT">Road Accident</option>
          <option value="CARDIAC">Cardiac Emergency</option>
          <option value="TRAUMA">Trauma</option>
          <option value="OTHER">Other</option>
        </select>

        <label>Emergency Description</label>

        <textarea
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="Describe the emergency..."
          rows={5}
          required
        />

        <label>Severity</label>

        <select
          value={severity}
          onChange={(e) =>
            setSeverity(
              e.target.value as
                | "LOW"
                | "MEDIUM"
                | "HIGH"
                | "CRITICAL"
            )
          }
        >
          <option value="LOW">Low</option>
          <option value="MEDIUM">Medium</option>
          <option value="HIGH">High</option>
          <option value="CRITICAL">Critical</option>
        </select>

        <div className="location-box">
          <MapPin size={22} />

          <div>
            <strong>Current Location</strong>

            <p>
              {location
                ? `${location.latitude.toFixed(5)}, ${location.longitude.toFixed(5)}`
                : "Location not captured"}
            </p>
          </div>

          <button
            type="button"
            className="secondary-button"
            onClick={getLocation}
          >
            Get Location
          </button>
        </div>

        <button
          type="submit"
          className="primary-button submit-emergency"
          disabled={loading}
        >
          <Ambulance size={18} />

          {loading ? "Submitting..." : "Submit Emergency"}
        </button>
      </form>
    </div>
  );
}
