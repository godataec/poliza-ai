export interface JWTPayload {
  sub: string;
  email: string;
  name: string;
  user: string;
  roles: string[];
  exp: number;
}

export interface User {
  id: string;
  openUserId: string;
  email: string;
  name: string;
  lastName?: string;
  role: string;
  isActive: boolean;
}

export interface AuthContextType {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  logout: () => void;
}
