import { AlertTriangle, Columns3, RotateCcw } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";

import { PageLoader } from "../components/PageLoader";
import { SearchBox } from "../components/SearchBox";
import { useSession } from "../components/session";
import { TelemetryStrip } from "../components/TelemetryStrip";
import { ZoneTable } from "../components/ZoneTable";
import { useStatus, useZoneOptions } from "../features/zones/useZones";
import { zoneLabel } from "../lib/names";
import type { ZoneOption } from "../features/zones/types";
import { useDebouncedValue } from "../lib/useDebouncedValue";
import { riskRank } from "../lib/risk";

type SortKey = "risk" | "score" | "name";

const PAGE_SIZE = 12;

function sortZones(zones: ZoneOption[], key: SortKey): ZoneOption[] {
  return [...zones].sort((a, b) => {
    if (key === "name") {
      return a.name.localeCompare(b.name, "es");
    }
    if (key === "score") {
      return b.risk_score - a.risk_score;
    }
    return riskRank(b.risk_level) - riskRank(a.risk_level) || b.risk_score - a.risk_score;
  });
}

export default function ZonesPage() {
  const { canSimulate } = useSession();
  const zonesQuery = useZoneOptions();
  const statusQuery = useStatus();
  const [search, setSearch] = useState("");
  const [sort, setSort] = useState<SortKey>("risk");
  const [page, setPage] = useState(1);
  const debounced = useDebouncedValue(search);

  const visible = useMemo(() => {
    const term = debounced.trim().toLowerCase();
    const filtered = (zonesQuery.data ?? []).filter(
      (zone) =>
        term.length === 0 ||
        zoneLabel(zone.name, zone.display_name).toLowerCase().includes(term) ||
        zone.comuna.toLowerCase().includes(term),
    );
    return sortZones(filtered, sort);
  }, [debounced, sort, zonesQuery.data]);

  const pageCount = Math.max(1, Math.ceil(visible.length / PAGE_SIZE));
  const pageZones = visible.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);

  useEffect(() => {
    setPage(1);
  }, [debounced, sort]);

  useEffect(() => {
    if (page > pageCount) {
      setPage(pageCount);
    }
  }, [page, pageCount]);

  if (zonesQuery.isLoading) {
    return <PageLoader />;
  }

  if (zonesQuery.isError) {
    return (
      <div className="mx-auto flex min-h-[60dvh] max-w-[1200px] flex-col justify-center px-5 md:px-8">
        <AlertTriangle size={28} strokeWidth={1.5} className="text-ember" aria-hidden="true" />
        <h1 className="mt-4 text-[34px] leading-tight tracking-[-0.03em]">
          No pudimos cargar las zonas.
        </h1>
        <p className="mt-3 max-w-lg text-bone-muted">
          Revisa que la API esté disponible y vuelve a intentar.
        </p>
        <button
          type="button"
          className="btn btn-primary mt-6 w-fit"
          onClick={() => void zonesQuery.refetch()}
        >
          <RotateCcw size={16} strokeWidth={1.5} aria-hidden="true" />
          Reintentar
        </button>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-[1200px] px-5 py-12 md:px-8 md:py-16">
      <div className="flex flex-wrap items-end justify-between gap-6">
        <div>
          <p className="font-mono text-[12px] uppercase tracking-[0.14em] text-surveyor">
            Zonas monitoreadas
          </p>
          <h1 className="mt-3 text-[40px] leading-none tracking-[-0.03em] md:text-[58px]">
            Tabla de zonas
          </h1>
          <p className="mt-4 max-w-xl text-bone-muted">
            Compara el nivel y el score de cada zona. Abre una fila para ver el detalle, las
            variables y el historial.
          </p>
        </div>
        {canSimulate ? (
          <Link className="btn btn-ghost" to="/comparar">
            <Columns3 size={16} strokeWidth={1.5} aria-hidden="true" /> Comparar zonas
          </Link>
        ) : null}
      </div>

      <div className="mt-10 grid gap-5 md:grid-cols-[1fr_220px] md:items-end">
        <SearchBox value={search} onChange={setSearch} />
        <label className="flex flex-col gap-1">
          <span className="font-mono text-[10px] uppercase tracking-[0.1em] text-ash">Ordenar por</span>
          <select
            className="input font-mono text-[12px] [color-scheme:dark]"
            value={sort}
            onChange={(event) => setSort(event.target.value as SortKey)}
          >
            <option className="bg-obsidian text-bone" value="risk">
              Riesgo
            </option>
            <option className="bg-obsidian text-bone" value="score">
              Score
            </option>
            <option className="bg-obsidian text-bone" value="name">
              Nombre
            </option>
          </select>
        </label>
      </div>

      <div className="mt-8">
        {visible.length > 0 ? (
          <ZoneTable zones={pageZones} />
        ) : (
          <div className="border border-iron p-8">
            <p className="text-[22px] tracking-[-0.02em] text-bone">Sin resultados</p>
            <p className="mt-2 font-mono text-[12px] text-ash">
              No encontramos zonas para “{debounced}”. Prueba con otra comuna o nombre.
            </p>
          </div>
        )}
      </div>

      {visible.length > 0 ? (
        <div className="mt-6 flex flex-wrap items-center justify-between gap-4 font-mono text-[12px] text-ash">
          <p>
            Mostrando {(page - 1) * PAGE_SIZE + 1}–{Math.min(page * PAGE_SIZE, visible.length)} de{" "}
            {visible.length} zonas
          </p>
          <div className="flex gap-2">
            <button
              type="button"
              className="btn btn-ghost disabled:opacity-40"
              onClick={() => setPage((current) => Math.max(1, current - 1))}
              disabled={page <= 1}
            >
              Anterior
            </button>
            <button
              type="button"
              className="btn btn-ghost disabled:opacity-40"
              onClick={() => setPage((current) => Math.min(pageCount, current + 1))}
              disabled={page >= pageCount}
            >
              Siguiente
            </button>
          </div>
        </div>
      ) : null}

      <div className="mt-12">
        <TelemetryStrip status={statusQuery.data} />
      </div>
    </div>
  );
}
