import { Routes, Route, Navigate } from "react-router-dom";

import LandingPage from "../pages/LandingPage";
import Login from "../pages/auth/Login";
import Signup from "../pages/auth/Signup";

import ProtectedRoute from "./ProtectedRoute";

// Patient pages
import PatientDashboard from "../pages/patient/Dashboard";
import EmergencyRequest from "../pages/patient/EmergencyRequest";
import EmergencyHistory from "../pages/patient/EmergencyHistory";
import EmergencyTracking from "../pages/patient/EmergencyTracking";

// Other dashboards
import AdminDashboard from "../pages/admin/Dashboard";
import DispatcherDashboard from "../pages/dispatcher/Dashboard";
import DriverDashboard from "../pages/driver/Dashboard";
import HospitalDashboard from "../pages/hospital/Dashboard";

export default function AppRoutes() {
  return (
    <Routes>
      {/* Public Routes */}
      <Route path="/" element={<LandingPage />} />
      <Route path="/login" element={<Login />} />
      <Route path="/signup" element={<Signup />} />

      {/* Patient Routes */}
      <Route element={<ProtectedRoute allowedRoles={["PATIENT"]} />}>
        <Route
          path="/patient/dashboard"
          element={<PatientDashboard />}
        />

        <Route
          path="/patient/emergency"
          element={<EmergencyRequest />}
        />

        <Route
          path="/patient/history"
          element={<EmergencyHistory />}
        />

        <Route
          path="/patient/tracking/:id"
          element={<EmergencyTracking />}
        />
      </Route>

      {/* Admin Routes */}
      <Route element={<ProtectedRoute allowedRoles={["ADMIN"]} />}>
        <Route
          path="/admin/dashboard"
          element={<AdminDashboard />}
        />
      </Route>

      {/* Dispatcher Routes */}
      <Route element={<ProtectedRoute allowedRoles={["DISPATCHER"]} />}>
        <Route
          path="/dispatcher/dashboard"
          element={<DispatcherDashboard />}
        />
      </Route>

      {/* Driver Routes */}
      <Route element={<ProtectedRoute allowedRoles={["DRIVER"]} />}>
        <Route
          path="/driver/dashboard"
          element={<DriverDashboard />}
        />
      </Route>

      {/* Hospital Routes */}
      <Route element={<ProtectedRoute allowedRoles={["HOSPITAL"]} />}>
        <Route
          path="/hospital/dashboard"
          element={<HospitalDashboard />}
        />
      </Route>

      {/* Fallback Route */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
