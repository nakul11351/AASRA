import { useState } from "react";
import { MapPin, Loader2 } from "lucide-react";

interface LocationData {
  latitude: number;
  longitude: number;
}

function LocationPicker() {
  const [location, setLocation] = useState<LocationData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const getCurrentLocation = () => {
    if (!navigator.geolocation) {
      setError("Geolocation is not supported by your browser.");
      return;
    }

    setLoading(true);
    setError("");

    navigator.geolocation.getCurrentPosition(
      (position) => {
        const latitude = position.coords.latitude;
        const longitude = position.coords.longitude;

        setLocation({ latitude, longitude });
        setLoading(false);

        console.log("Latitude:", latitude);
        console.log("Longitude:", longitude);
      },
      (error) => {
        setError(error.message);
        setLoading(false);
      },
      {
        enableHighAccuracy: true,
        timeout: 15000,
        maximumAge: 0,
      }
    );
  };

  return (
    <div>
      <button type="button" onClick={getCurrentLocation} disabled={loading}>
        {loading ? (
          <Loader2 size={18} />
        ) : (
          <MapPin size={18} />
        )}

        {loading ? "Getting location..." : "Get Current Location"}
      </button>

      {location && (
        <div>
          <p>Latitude: {location.latitude}</p>
          <p>Longitude: {location.longitude}</p>
        </div>
      )}

      {error && <p>{error}</p>}
    </div>
  );
}

export default LocationPicker;
