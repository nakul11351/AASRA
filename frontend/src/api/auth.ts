import api from "./client";

export interface SignupData {
  name: string;
  email: string;
  password: string;
}

export interface LoginData {
  email: string;
  password: string;
}

export interface SignupResponse {
  message: string;
  user_id: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  role: string;
}

export const signupUser = async (data: SignupData) => {
  const response = await api.post<SignupResponse>(
    "/auth/signup",
    data
  );

  return response.data;
};

export const loginUser = async (data: LoginData) => {
  const response = await api.post<LoginResponse>(
    "/auth/login",
    data
  );

  return response.data;
};
