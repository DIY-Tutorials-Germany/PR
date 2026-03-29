import { fetcher, setToken } from "./client";
import type { TokenResponse, UserResponse } from "./types";

export async function login(
  email: string,
  password: string
): Promise<TokenResponse> {
  const data = await fetcher<TokenResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
  setToken(data.access_token);
  return data;
}

export async function register(
  email: string,
  password: string,
  fullName: string,
  company?: string
): Promise<TokenResponse> {
  const data = await fetcher<TokenResponse>("/auth/register", {
    method: "POST",
    body: JSON.stringify({
      email,
      password,
      full_name: fullName,
      company: company || undefined,
    }),
  });
  setToken(data.access_token);
  return data;
}

export async function getMe(): Promise<UserResponse> {
  return fetcher<UserResponse>("/auth/me");
}
