import { createContext, useContext, useEffect, useState } from "react";
import { fetchCurrentUser } from "../services/api.js";

const AuthContext = createContext();

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem("fertility_ai_token");
    if (!token) {
      setLoading(false);
      return;
    }
    fetchCurrentUser()
      .then((res) => setUser(res.data))
      .catch(() => {
        localStorage.removeItem("fertility_ai_token");
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, []);

  const signIn = (token, userData) => {
    localStorage.setItem("fertility_ai_token", token);
    setUser(userData);
  };

  const signOut = () => {
    localStorage.removeItem("fertility_ai_token");
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, signIn, signOut, setUser }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);
