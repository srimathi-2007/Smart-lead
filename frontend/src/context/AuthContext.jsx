import { createContext, useCallback, useEffect, useState } from 'react';
import { authService } from '../services/authService';

export const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const raw = localStorage.getItem('smartlead_user');
    try {
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  });
  const [loading, setLoading] = useState(Boolean(localStorage.getItem('smartlead_token')));

  const refreshProfile = useCallback(async () => {
    const token = localStorage.getItem('smartlead_token');
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const me = await authService.getMe();
      setUser(me);
      localStorage.setItem('smartlead_user', JSON.stringify(me));
    } catch {
      localStorage.removeItem('smartlead_token');
      localStorage.removeItem('smartlead_user');
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshProfile();
  }, [refreshProfile]);

  const login = async (email, password) => {
    const data = await authService.login(email, password);
    localStorage.setItem('smartlead_token', data.access_token);
    localStorage.setItem('smartlead_user', JSON.stringify(data.user));
    setUser(data.user);
    return data.user;
  };

  const register = async (payload) => {
    const created = await authService.register(payload);
    return created;
  };

  const logout = () => {
    localStorage.removeItem('smartlead_token');
    localStorage.removeItem('smartlead_user');
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout, refreshProfile }}>
      {children}
    </AuthContext.Provider>
  );
}
