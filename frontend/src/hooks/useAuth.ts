"use client";

import { useCallback, useEffect, useState } from "react";
import { getMe } from "@/lib/api/auth";
import { clearToken } from "@/lib/api/client";
import type { UserResponse } from "@/lib/api/types";

export function useAuth() {
  const [user, setUser] = useState<UserResponse | null>(null);
  const [loading, setLoading] = useState(true);

  const fetchUser = useCallback(async () => {
    try {
      const me = await getMe();
      setUser(me);
    } catch {
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchUser();
  }, [fetchUser]);

  const logout = useCallback(() => {
    clearToken();
    setUser(null);
  }, []);

  return { user, loading, logout, refetch: fetchUser };
}
