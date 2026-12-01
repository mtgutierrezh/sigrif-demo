import { useEffect, useMemo, type ReactNode } from "react";
import { AuthProvider, useAuth } from "react-oidc-context";

import { setAccessToken } from "../lib/api";
import { authConfig, isAuthEnabled } from "../lib/auth";
import { SessionContext, type Session } from "./session";

function LocalSession({ children }: { children: ReactNode }) {
  const value = useMemo<Session>(
    () => ({
      status: "authenticated",
      name: "Demo local",
      email: "demo@sigrif.cl",
      role: "Operador",
      canSimulate: true,
      signIn: () => undefined,
      signOut: () => undefined,
    }),
    [],
  );

  useEffect(() => {
    setAccessToken(null);
  }, []);

  return <SessionContext.Provider value={value}>{children}</SessionContext.Provider>;
}

function OidcSession({ children }: { children: ReactNode }) {
  const auth = useAuth();
  const groups = useMemo(
    () => (auth.user?.profile["cognito:groups"] as string[] | undefined) ?? [],
    [auth.user],
  );

  useEffect(() => {
    setAccessToken(auth.user?.access_token);
  }, [auth.user]);

  const value = useMemo<Session>(
    () => ({
      status: auth.isLoading ? "loading" : auth.isAuthenticated ? "authenticated" : "anonymous",
      name: auth.user?.profile.name ?? auth.user?.profile.email,
      email: auth.user?.profile.email,
      role: groups.includes("operadores") ? "Operador" : "Usuario",
      token: auth.user?.access_token,
      canSimulate: groups.includes("operadores"),
      signIn: () => void auth.signinRedirect({ prompt: "login" }),
      signOut: () => {
        void auth
          .signoutRedirect({
            extraQueryParams: {
              client_id: authConfig.client_id,
              logout_uri: `${window.location.origin}/`,
            },
          })
          .catch(() => auth.removeUser());
      },
    }),
    [auth, groups],
  );
  return <SessionContext.Provider value={value}>{children}</SessionContext.Provider>;
}

export function SessionProvider({ children }: { children: ReactNode }) {
  if (!isAuthEnabled) {
    return <LocalSession>{children}</LocalSession>;
  }
  return (
    <AuthProvider {...authConfig}>
      <OidcSession>{children}</OidcSession>
    </AuthProvider>
  );
}
