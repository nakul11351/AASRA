import {
  createContext,
  useContext,
  useState,
  type ReactNode,
} from "react";

import {
  loginUser,
  signupUser,
  type LoginData,
  type SignupData,
} from "../api/auth";

interface AuthContextType {
  token: string | null;
  role: string | null;
  isAuthenticated: boolean;
  login: (data: LoginData) => Promise<string>;
  signup: (data: SignupData) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(
  undefined
);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(
    () => localStorage.getItem("aasra_token")
  );

  const [role, setRole] = useState<string | null>(
    () => localStorage.getItem("aasra_role")
  );

  const login = async (data: LoginData): Promise<string> => {
    const response = await loginUser(data);

    localStorage.setItem("aasra_token", response.access_token);
    localStorage.setItem("aasra_role", response.role);

    setToken(response.access_token);
    setRole(response.role);

    return response.role;
  };

  const signup = async (data: SignupData) => {
    await signupUser(data);
  };

  const logout = () => {
    localStorage.removeItem("aasra_token");
    localStorage.removeItem("aasra_role");

    setToken(null);
    setRole(null);
  };

  return (
    <AuthContext.Provider
      value={{
        token,
        role,
        isAuthenticated: Boolean(token),
        login,
        signup,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error("useAuth must be used inside AuthProvider");
  }

  return context;
}
