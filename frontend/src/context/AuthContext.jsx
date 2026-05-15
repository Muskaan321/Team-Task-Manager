import { createContext, useContext, useEffect, useState } from "react";

import { attachAuthStore } from "../services/api";
import { fetchCurrentUser, loginUser, registerUser } from "../services/authService";
import { storage } from "../services/storage";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(storage.getUser());
  const [loading, setLoading] = useState(true);

  const logout = () => {
    storage.clearSession();
    setUser(null);
  };

  const applyRefreshedTokens = (accessToken, refreshToken) => {
    const existingUser = storage.getUser();
    if (existingUser) {
      storage.setSession({ accessToken, refreshToken, user: existingUser });
    }
  };

  useEffect(() => {
    attachAuthStore({ logout, applyRefreshedTokens });
    const initialize = async () => {
      if (!storage.getAccessToken()) {
        setLoading(false);
        return;
      }
      try {
        const response = await fetchCurrentUser();
        const nextUser = response.data;
        storage.setSession({
          accessToken: storage.getAccessToken(),
          refreshToken: storage.getRefreshToken(),
          user: nextUser,
        });
        setUser(nextUser);
      } catch {
        logout();
      } finally {
        setLoading(false);
      }
    };
    initialize();
  }, []);

  const login = async (payload) => {
    const tokenResponse = await loginUser(payload);
    const accessToken = tokenResponse.data.access_token;
    const refreshToken = tokenResponse.data.refresh_token;
    storage.setSession({ accessToken, refreshToken, user: storage.getUser() || {} });
    const userResponse = await fetchCurrentUser();
    storage.setSession({ accessToken, refreshToken, user: userResponse.data });
    setUser(userResponse.data);
  };

  const signup = async (payload) => {
    await registerUser(payload);
    await login({ email: payload.email, password: payload.password });
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        isAuthenticated: Boolean(user),
        login,
        signup,
        logout,
        refreshProfile: async () => {
          const response = await fetchCurrentUser();
          storage.setSession({
            accessToken: storage.getAccessToken(),
            refreshToken: storage.getRefreshToken(),
            user: response.data,
          });
          setUser(response.data);
        },
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
