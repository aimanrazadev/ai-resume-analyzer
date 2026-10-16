const USER_KEY = "user";

// Reads and parses the persisted authenticated user.
export function getStoredUser() {
  try {
    const value = localStorage.getItem(USER_KEY);
    return value ? JSON.parse(value) : null;
  } catch {
    return null;
  }
}

// Persists the authenticated user in browser storage.
export function saveStoredUser(user) {
  localStorage.setItem(USER_KEY, JSON.stringify(user));
}

// Removes all persisted authentication data.
export function clearStoredUser() {
  localStorage.removeItem(USER_KEY);
}

// Returns the persisted JWT when available.
export function getStoredToken() {
  return getStoredUser()?.token || null;
}

// Returns the active user's normalized role.
export function getStoredRole() {
  const user = getStoredUser();
  return user?.role || user?.userType || null;
}
