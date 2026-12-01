import {
  AlertTriangle,
  ArrowRight,
  Bell,
  CheckCircle2,
  Flame,
  Info,
  MapPinned,
  ShieldCheck,
  Trees,
  UserRound,
} from "lucide-react";
import { Link } from "react-router-dom";

import { PageLoader } from "../components/PageLoader";
import { RiskBadge } from "../components/RiskBadge";
import { useSession } from "../components/session";
import { useRiskNotifications } from "../features/zones/useNotifications";
import { useZoneOptions } from "../features/zones/useZones";
import type { RiskLevel, ZoneOption } from "../features/zones/types";
import { formatDateTime, formatScore } from "../lib/format";
import { usePageMeta } from "../lib/usePageMeta";

const GUIDES: Record<
  "Alto" | "Medio" | "Bajo",
  { title: string; intro: string; items: string[] }
> = {
  Alto: {
    title: "Riesgo Alto",
    intro: "Si vives, trabajas o circulas cerca de esta zona, prioriza estas medidas.",
    items: [
      "No enciendas fuego ni realices quemas en el sector.",
      "Despeja al menos 10 metros de vegetación seca alrededor de tu vivienda.",
      "Ten identificada una ruta de evacuación y un punto de encuentro.",
      "Si ves humo o fuego, llama a Bomberos (132) o a CONAF (130).",
      "Sigue las instrucciones de CONAF y SENAPRED.",
    ],
  },
  Medio: {
    title: "Riesgo Medio",
    intro: "Mantén la precaución y reduce las condiciones que pueden iniciar un incendio.",
    items: [
      "Revisa si hay vegetación seca acumulada cerca de tu vivienda.",
      "Evita actividades con fuego, chispas o herramientas que generen calor.",
      "Mantén despejados los accesos y la ruta de evacuación.",
      "Reporta humo o columnas de fuego a los canales de emergencia.",
    ],
  },
  Bajo: {
    title: "Riesgo Bajo",
    intro: "Las condiciones son menos favorables, pero la prevención sigue siendo necesaria.",
    items: [
      "No quemes basura ni restos de poda.",
      "Mantén limpio el entorno inmediato de tu vivienda.",
      "Conoce la ruta de evacuación de tu sector.",
      "Sigue igualmente las indicaciones de CONAF y SENAPRED.",
    ],
  },
};

function levelKey(level: RiskLevel): "Alto" | "Medio" | "Bajo" {
  if (level === "Alto" || level === "Medio") return level;
  return "Bajo";
}

function ZoneRow({ zone }: { zone: ZoneOption }) {
  return (
    <li className="grid gap-3 border-b border-iron py-4 md:grid-cols-[1fr_auto] md:items-center">
      <div className="min-w-0">
        <div className="flex flex-wrap items-center gap-2">
          <p className="truncate text-[15px] text-bone">{zone.display_name}</p>
          <RiskBadge level={zone.risk_level} />
        </div>
        <p className="mt-1 font-mono text-[10px] text-ash">
          {zone.comuna} · P(Alto) {formatScore(zone.risk_score)} · {zone.dominant_fuel}
        </p>
      </div>
      <Link
        to={`/mapa?zona=${zone.id}`}
        className="inline-flex items-center gap-1 font-mono text-[11px] uppercase tracking-[0.06em] text-surveyor hover:text-marsh"
      >
        Ver en mapa <ArrowRight size={12} aria-hidden="true" />
      </Link>
    </li>
  );
}

export default function AccountPage() {
  const session = useSession();
  const zones = useZoneOptions();
  const notifications = useRiskNotifications(session.status === "authenticated");

  usePageMeta(
    "Mi cuenta",
    "Consulta tu perfil, las zonas en riesgo y recomendaciones de autocuidado de SIGRIF.",
  );

  if (session.status === "loading") {
    return <PageLoader />;
  }

  if (session.status === "anonymous") {
    return (
      <div className="mx-auto max-w-[900px] px-5 py-16 md:px-8 md:py-24">
        <p className="font-mono text-[12px] uppercase tracking-[0.14em] text-surveyor">Mi cuenta</p>
        <h1 className="mt-4 max-w-2xl text-[40px] leading-none tracking-[-0.03em] md:text-[54px]">
          Tu cuenta, tu entorno.
        </h1>
        <p className="mt-5 max-w-xl text-[16px] leading-relaxed text-bone-muted">
          Inicia sesión para ver tu perfil, las zonas que requieren atención y recomendaciones de
          autocuidado.
        </p>
        <button type="button" className="btn btn-primary mt-8" onClick={session.signIn}>
          <UserRound size={16} strokeWidth={1.5} aria-hidden="true" />
          Ingresar con mi cuenta
        </button>
      </div>
    );
  }

  const allZones = zones.data ?? [];
  const highZones = allZones
    .filter((zone) => zone.risk_level === "Alto")
    .sort((a, b) => b.risk_score - a.risk_score);
  const watchZones = (highZones.length ? highZones : [...allZones].sort((a, b) => b.risk_score - a.risk_score))
    .slice(0, 5);
  const hasHigh = highZones.length > 0;
  const riskEvents = notifications.data ?? [];
  const guide = GUIDES[levelKey(watchZones[0]?.risk_level ?? "Alto")];

  return (
    <div className="mx-auto max-w-[1120px] px-5 py-12 md:px-8 md:py-16">
      <p className="font-mono text-[12px] uppercase tracking-[0.14em] text-surveyor">Mi cuenta</p>
      <div className="mt-3 flex flex-wrap items-end justify-between gap-5">
        <div>
          <h1 className="text-[40px] leading-none tracking-[-0.03em] md:text-[54px]">
            Tu cuenta, tu entorno.
          </h1>
          <p className="mt-4 max-w-2xl text-bone-muted">
            Revisa tu perfil, las zonas que requieren atención y qué hacer para reducir el riesgo
            cerca de tu vivienda.
          </p>
        </div>
        <Link to="/mapa" className="btn btn-ghost">
          <MapPinned size={16} strokeWidth={1.5} aria-hidden="true" />
          Ir al mapa
        </Link>
      </div>

      <section className="mt-10 grid gap-4 md:grid-cols-[1.2fr_0.8fr]">
        <article className="border border-iron p-6">
          <div className="flex items-start gap-4">
            <span className="inline-flex size-11 shrink-0 items-center justify-center rounded-full border border-iron text-surveyor">
              <UserRound size={20} strokeWidth={1.5} aria-hidden="true" />
            </span>
            <div className="min-w-0">
              <p className="font-mono text-[10px] uppercase tracking-[0.12em] text-ash">Perfil</p>
              <h2 className="mt-1 truncate text-[24px] tracking-[-0.02em] text-bone">
                {session.name ?? "Usuario SIGRIF"}
              </h2>
              <p className="mt-1 truncate font-mono text-[12px] text-bone-muted">
                {session.email ?? "Sin correo disponible"}
              </p>
              <span className="mt-3 inline-flex border border-surveyor/50 px-2 py-1 font-mono text-[10px] uppercase tracking-[0.08em] text-surveyor">
                {session.role}
              </span>
            </div>
          </div>
        </article>

        <article className="border border-iron p-6">
          <p className="font-mono text-[10px] uppercase tracking-[0.12em] text-ash">Sesión</p>
          <p className="mt-3 text-[14px] leading-relaxed text-bone-muted">
            Tu cuenta puede consultar el mapa y las recomendaciones. Las funciones de gestión están
            reservadas al grupo operadores.
          </p>
          <button type="button" className="btn btn-ghost mt-5" onClick={session.signOut}>
            Cerrar sesión
          </button>
        </article>
      </section>

      <section className="mt-12" aria-labelledby="zonas-atencion">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <p className="font-mono text-[11px] uppercase tracking-[0.12em] text-surveyor">
              Zonas de atención
            </p>
            <h2 id="zonas-atencion" className="mt-2 text-[30px] tracking-[-0.03em] text-bone">
              {hasHigh ? "Riesgo Alto en la Región" : "Mayor probabilidad hoy"}
            </h2>
          </div>
          <p className="max-w-md font-mono text-[10px] leading-relaxed text-ash">
            {hasHigh
              ? "Zonas clasificadas como Alto por la última evaluación operativa."
              : "No hay zonas en Alto ahora. Mostramos las de mayor P(Alto) para mantener la precaución."}
          </p>
        </div>

        {zones.isLoading ? (
          <p className="mt-5 font-mono text-[12px] text-ash" role="status" aria-live="polite">
            Cargando zonas…
          </p>
        ) : zones.isError ? (
          <p className="mt-5 font-mono text-[12px] text-ember" role="alert">
            No pudimos cargar las zonas. Intenta nuevamente más tarde.
          </p>
        ) : watchZones.length ? (
          <ul className="mt-4 border-t border-iron">
            {watchZones.map((zone) => (
              <ZoneRow key={zone.id} zone={zone} />
            ))}
          </ul>
        ) : (
          <p className="mt-5 font-mono text-[12px] text-ash">No hay zonas disponibles.</p>
        )}
      </section>

      <section className="mt-12" aria-labelledby="recomendaciones">
        <div className="flex items-center gap-2">
          <ShieldCheck size={18} strokeWidth={1.5} className="text-surveyor" aria-hidden="true" />
          <h2 id="recomendaciones" className="text-[30px] tracking-[-0.03em] text-bone">
            Qué hacer para cuidarte
          </h2>
        </div>
        <p className="mt-3 max-w-2xl text-[15px] leading-relaxed text-bone-muted">
          Recomendaciones referenciales según el nivel de riesgo. No predicen la fecha ni el lugar
          de un incendio y no reemplazan a CONAF ni a SENAPRED.
        </p>

        <div className="mt-6 grid gap-4 md:grid-cols-3">
          {(Object.keys(GUIDES) as Array<keyof typeof GUIDES>).map((key) => {
            const item = GUIDES[key];
            const highlighted = key === guide.title.replace("Riesgo ", "");
            return (
              <article
                key={key}
                className={`border p-5 ${highlighted ? "border-surveyor/60 bg-surveyor/[0.03]" : "border-iron"}`}
              >
                <div className="flex items-center justify-between gap-2">
                  <h3 className="text-[22px] tracking-[-0.02em] text-bone">{item.title}</h3>
                  {highlighted ? (
                    <span className="font-mono text-[9px] uppercase tracking-[0.08em] text-surveyor">
                      Prioridad
                    </span>
                  ) : null}
                </div>
                <p className="mt-2 text-[13px] leading-relaxed text-bone-muted">{item.intro}</p>
                <ul className="mt-4 space-y-2">
                  {item.items.map((line) => (
                    <li key={line} className="flex gap-2 text-[13px] leading-relaxed text-ash">
                      <CheckCircle2 size={14} className="mt-0.5 shrink-0 text-surveyor" aria-hidden="true" />
                      {line}
                    </li>
                  ))}
                </ul>
              </article>
            );
          })}
        </div>
      </section>

      <section className="mt-12" aria-labelledby="avisos-riesgo">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div className="flex items-center gap-2">
            <Bell size={18} strokeWidth={1.5} className="text-surveyor" aria-hidden="true" />
            <h2 id="avisos-riesgo" className="text-[30px] tracking-[-0.03em] text-bone">
              Avisos de riesgo
            </h2>
          </div>
          <p className="font-mono text-[10px] text-ash">Últimos 30 días · solo lectura</p>
        </div>

        {notifications.isLoading ? (
          <p className="mt-4 font-mono text-[12px] text-ash" role="status" aria-live="polite">
            Cargando avisos…
          </p>
        ) : notifications.isError ? (
          <p className="mt-4 font-mono text-[12px] text-ember" role="alert">
            No pudimos cargar los avisos.
          </p>
        ) : riskEvents.length ? (
          <ul className="mt-4 grid gap-3">
            {riskEvents.slice(0, 8).map((event) => (
              <li key={event.id} className="border border-iron p-4">
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div className="min-w-0">
                    <p className="text-[14px] text-bone">{event.title}</p>
                    <p className="mt-1 text-[13px] leading-relaxed text-bone-muted">
                      {event.detail ?? "Cambio de nivel registrado."}
                    </p>
                  </div>
                  <span className="font-mono text-[10px] text-ash">{formatDateTime(event.created_at)}</span>
                </div>
                <Link
                  to={`/mapa?zona=${event.zone_id}`}
                  className="mt-3 inline-flex items-center gap-1 font-mono text-[10px] uppercase tracking-[0.06em] text-surveyor hover:text-marsh"
                >
                  Revisar zona <ArrowRight size={11} aria-hidden="true" />
                </Link>
              </li>
            ))}
          </ul>
        ) : (
          <p className="mt-4 border border-iron p-4 font-mono text-[12px] text-ash">
            Sin avisos de riesgo en los últimos 30 días.
          </p>
        )}
      </section>

      {session.canSimulate ? (
        <section className="mt-12 border-t border-iron pt-8" aria-labelledby="operador">
          <div className="flex items-center gap-2">
            <AlertTriangle size={18} strokeWidth={1.5} className="text-ember" aria-hidden="true" />
            <h2 id="operador" className="text-[25px] tracking-[-0.03em] text-bone">
              Herramientas de operador
            </h2>
          </div>
          <p className="mt-2 text-[14px] text-bone-muted">
            Tu cuenta también puede gestionar alertas, acciones y el estado del sistema.
          </p>
          <div className="mt-4 flex flex-wrap gap-3">
            <Link to="/operaciones" className="btn btn-ghost">
              Operaciones
            </Link>
            <Link to="/alertas" className="btn btn-ghost">
              Alertas
            </Link>
            <Link to="/acciones" className="btn btn-ghost">
              Acciones
            </Link>
          </div>
        </section>
      ) : null}

      <section className="mt-12 border-t border-iron pt-6">
        <div className="flex gap-2 text-[12px] leading-relaxed text-ash">
          <Info size={15} className="mt-0.5 shrink-0" aria-hidden="true" />
          <p>
            SIGRIF es un prototipo académico. Las recomendaciones son orientativas y no constituyen
            una orden de evacuación ni una predicción oficial. Sigue siempre a CONAF, SENAPRED y a
            la autoridad local.
          </p>
        </div>
        <div className="mt-4 flex flex-wrap gap-4 font-mono text-[10px] uppercase tracking-[0.06em] text-ash">
          <span className="inline-flex items-center gap-1">
            <Trees size={12} aria-hidden="true" /> Vegetación y combustible
          </span>
          <span className="inline-flex items-center gap-1">
            <Flame size={12} aria-hidden="true" /> Incendios históricos
          </span>
        </div>
      </section>
    </div>
  );
}
