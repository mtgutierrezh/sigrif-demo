import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { useSession } from "../components/session";
import { useRiskNotifications } from "../features/zones/useNotifications";
import { useZoneOptions } from "../features/zones/useZones";
import AccountPage from "./AccountPage";

vi.mock("../components/session", () => ({ useSession: vi.fn() }));
vi.mock("../features/zones/useZones", () => ({ useZoneOptions: vi.fn() }));
vi.mock("../features/zones/useNotifications", () => ({ useRiskNotifications: vi.fn() }));
vi.mock("../lib/usePageMeta", () => ({ usePageMeta: vi.fn() }));

const mockSession = vi.mocked(useSession);
const mockZones = vi.mocked(useZoneOptions);
const mockNotifications = vi.mocked(useRiskNotifications);

const USER = {
  status: "authenticated" as const,
  name: "Vecina Demo",
  email: "usuario@sigrif.cl",
  role: "Usuario" as const,
  canSimulate: false,
  signIn: vi.fn(),
  signOut: vi.fn(),
};

const ZONE = {
  id: 7,
  name: "Sector Alto",
  display_name: "Sector Alto",
  comuna: "Valparaíso",
  risk_level: "Alto" as const,
  risk_score: 0.91,
  vegetation: 0.8,
  historical_fires: 12,
  slope: 20,
  dominant_fuel: "Bosque nativo",
  updated_at: "2026-12-01T10:00:00Z",
  population: 1200,
};

const EVENT = {
  id: 3,
  zone_id: 7,
  zone_name: "Sector Alto",
  comuna: "Valparaíso",
  event_type: "cambio_nivel",
  level_from: "Medio" as const,
  level_to: "Alto" as const,
  title: "El nivel de riesgo sube de Medio a Alto",
  detail: "Sector Alto (Valparaíso) pasó de Medio a Alto.",
  created_at: "2026-12-01T10:00:00Z",
};

function renderPage() {
  return render(
    <MemoryRouter>
      <AccountPage />
    </MemoryRouter>,
  );
}

beforeEach(() => {
  vi.clearAllMocks();
  mockZones.mockReturnValue({ data: [ZONE], isLoading: false, isError: false } as never);
  mockNotifications.mockReturnValue({ data: [EVENT], isLoading: false, isError: false } as never);
});

describe("AccountPage", () => {
  it("invita a iniciar sesión cuando no hay cuenta", () => {
    mockSession.mockReturnValue({
      ...USER,
      status: "anonymous",
      name: undefined,
      email: undefined,
      role: "Usuario",
    });

    renderPage();

    expect(screen.getByRole("button", { name: /Ingresar con mi cuenta/i })).toBeInTheDocument();
    expect(screen.queryByText("Avisos de riesgo")).not.toBeInTheDocument();
  });

  it("muestra perfil, zona Alto, recomendaciones y avisos al usuario común", () => {
    mockSession.mockReturnValue(USER);

    renderPage();

    expect(screen.getByText("Vecina Demo")).toBeInTheDocument();
    expect(screen.getByText("usuario@sigrif.cl")).toBeInTheDocument();
    expect(screen.getByText("Usuario")).toBeInTheDocument();
    expect(screen.getByText("Sector Alto")).toBeInTheDocument();
    expect(screen.getByText("Qué hacer para cuidarte")).toBeInTheDocument();
    expect(screen.getByText("No enciendas fuego ni realices quemas en el sector.")).toBeInTheDocument();
    expect(screen.getByText("Sector Alto (Valparaíso) pasó de Medio a Alto.")).toBeInTheDocument();
    expect(screen.queryByText("Herramientas de operador")).not.toBeInTheDocument();
  });

  it("muestra las herramientas de operador solo al grupo operadores", () => {
    mockSession.mockReturnValue({ ...USER, role: "Operador", canSimulate: true });

    renderPage();

    expect(screen.getByText("Herramientas de operador")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Operaciones" })).toBeInTheDocument();
  });

  it("muestra estados de error sin romper la página", () => {
    mockSession.mockReturnValue(USER);
    mockZones.mockReturnValue({ data: undefined, isLoading: false, isError: true } as never);
    mockNotifications.mockReturnValue({ data: undefined, isLoading: false, isError: true } as never);

    renderPage();

    expect(screen.getByText("No pudimos cargar las zonas. Intenta nuevamente más tarde.")).toBeInTheDocument();
    expect(screen.getByText("No pudimos cargar los avisos.")).toBeInTheDocument();
  });
});
