import { useMemo, useState } from "react";
import { AuthContext } from "./authContextValue";
import { clearStoredUser, getStoredUser, saveStoredUser } from "./storage";

// Provides the persisted user, role, login, and logout actions to the app.
export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => getStoredUser());

  const value = useMemo(() => {
    const role = user?.role || user?.userType || null;

    return {
      user,
      role,
      // Persists a newly authenticated user in context and browser storage.
      login(nextUser) {
        saveStoredUser(nextUser);
        setUser(nextUser);
      },
      // Clears the authenticated user from context and browser storage.
      logout() {
        clearStoredUser();
        setUser(null);
      },
    };
  }, [user]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
