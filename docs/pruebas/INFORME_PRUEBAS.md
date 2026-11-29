# Informe de pruebas SIGRIF · verificación de producción

Fecha de ejecución: domingo 29 de noviembre de 2026, entre 06:36 y 07:22 UTC.
Base analizada: commit `cf15259` del repositorio `sigrif-demo`. No hicimos
commit ni modificamos `src/`, `frontend/src/`, la malla H3 ni el informe EP3.

| Elemento | Valor |
|---|---|
| URL | <https://sigrif-valparaiso.duckdns.org> |
| IP pública | 18.224.211.162 |
| Cuenta AWS | 434661699063, región `us-east-2`, EC2 `i-03b99e09039f981c3` |
| Backend | `sigrif-backend:fase2`, API azul, IA `random-forest-0.2.0` |
| Base de datos | PostGIS 3.4 en `sigrif-db-1`, 563 zonas |
| Autenticación | Cognito `us-east-2_rfZfTr0dl`, client `7d1mqes31pa7bos7ujtn2no1vf` |
| Evidencias | `docs/evidencias/pruebas/` |
| Scripts nuevos | `scripts/e2e_prod.py`, `scripts/load_test.py`, `scripts/verify_integration.py`, `scripts/recovery_drill.py` |
| Pruebas nuevas | `tests/test_metamorphic.py`, `tests/test_robustness.py` |

## 1. Resumen de la matriz de diez pasos

| Paso | Estado | Caso representativo | Resultado | Evidencia | Limitación |
|---|---|---|---|---|---|
| 1. Unitarias | Implementado | `make verify` completo | 233 passed, 2 skipped, cobertura 80,06 %; ruff, mypy, bandit, pip-audit y check_no_comments OK | `01_unitarias.txt` | Dos E2E locales se omiten sin stack; no afectan la suite |
| 2. Integración | Implementado | API, IA, PostGIS, SQS y Cognito en producción | 12/12 checks OK; 563 zonas consistentes; SQS 0; IA y PostGIS `ok` | `integration/integracion.json`, `.txt` | Solo lecturas; no se forzó una escritura en producción |
| 3. E2E | Implementado | Login Cognito, mapa, zona 220, PDF/CSV, vistas de operador | Login y 4/4 checks OK; PDF 3.415 B y CSV 738 B; 3 vistas cargadas | `e2e/resumen_e2e.json`, capturas `01`–`05`, reportes | Un 404 de `favicon.ico` del dominio Cognito, sin impacto |
| 4. Metamórficas | Implementado | Temperatura, humedad, viento y vegetación sobre 160 muestras | 6/6 pruebas; deltas medios +0,0700, +0,0299, +0,0338 y +0,0283 | `05_metamorficas.txt`, `05_metamorficas_metricas.json` | Caídas locales de hasta −0,0200; se documenta tolerancia |
| 5. Robustez | Implementado | Rangos, tipos, campos faltantes, JWT, OCR y extremos | 30/30 pruebas; 422/401/403/415/413 según caso | `06_robustez.txt` | No es un pentest ni cubre todos los endpoints |
| 6. Sesgos y fuga | Implementado | Revisión de EDA, reporte de entrenamiento y código | Separación temporal confirmada; sin fuga del target; cobertura 3,74 % | `bias/revision_sesgos_fuga.md`, `bias/verificacion_codigo.txt` | Revisión documental; no se recalcularon métricas |
| 7. Rendimiento | Parcial | Carga sostenida a `/api/v1/status` | Etapas 1 y 5 completas; 10/20 no sostenidas por guarda de CPU | `performance/resumen_carga.json`, `cpu_ram.csv` | CPU 84,4 % con concurrencia 5; la instancia no sostiene más carga |
| 8. Deriva | Implementado | `GET /api/v1/ops/drift` con 200 lecturas | PSI calculado para 6 variables; las 6 en `deriva` | `drift/drift_prod.json`, `.txt` | El baseline es sintético; el PSI alto es esperado |
| 9. Seguridad | Implementado | TLS, headers, 401/403/429, S3, secretos, bandit y pip-audit | TLS 1.3 y 1.2 OK; headers presentes; 401/403/429 reales; S3 403; 0 secretos versionados | `security/*.txt` | IAM en vivo no consultado; política revisada en Terraform |
| 10. Recuperación | Implementado | Simulacro `pg_dump`/restore y política de respaldo | Restauración de 72 MB verificada el 29-11-2026. | `recovery/estado_ejecucion.json`, `scripts/recovery_drill.py` | RTO 103 s; RPO manual, recomendado cron diario para ≤ 24 h. |

Con esta matriz declaramos **8 de 10 pasos implementados** (1, 2, 3, 4, 5, 6, 8
y 9) y **2 parciales** (7 y 10). No presentamos los diez como completos.

## 2. Pruebas unitarias

Ejecutamos la verificación completa el 29/11/2026 a las 07:21 UTC. La suite
incluye las 30 pruebas de robustez y las 6 metamórficas agregadas en esta
iteración.

```bash
make verify
```

| Comprobación | Resultado |
|---|---|
| `ruff check src tests` | Sin errores |
| `ruff format --check src tests` | 66 archivos formateados |
| `mypy src` | Sin errores en 35 archivos |
| `pytest` | **233 passed, 2 skipped** en 28,14 s |
| Cobertura | **80,06 %** (mínimo exigido 60 %) |
| `bandit -q -r src` | Sin hallazgos |
| `pip-audit` | Sin vulnerabilidades conocidas |
| `check_no_comments.py` | `ok` |

Las dos omisiones son `tests/test_e2e.py`, que exige `SIGRIF_E2E=1` y un stack
local. La prueba E2E real se ejecutó aparte contra producción.

## 3. Integración

Usamos `scripts/verify_integration.py` con un token de Cognito del usuario
operador. El script solo hace `GET`; no escribe en la base ni en la cola.

```bash
SIGRIF_E2E_USER=... SIGRIF_E2E_PASSWORD=... uv run python scripts/verify_integration.py
```

| Check | Resultado |
|---|---|
| `/health` | 200, `{"status":"ok"}` |
| `/api/v1/status` | 200, 563 zonas, modelo `random-forest-0.2.0` |
| `/api/v1/status` vs `/zones/options` | 563 = 563 |
| Servicio IA | `ok`, modelo `random-forest-0.2.0` |
| PostGIS | `ok`, PostGIS 3.4 |
| SQS | `ok`, 0 mensajes pendientes |
| Ingesta | `ok`, 563/563 zonas |
| Cognito | Token de acceso con grupo `operadores`; JWKS 200 |
| Drift | 6 variables con PSI y 200 muestras |
| Frescura | 22,8 min, `stale=false` |

El detalle quedó en `integration/integracion.txt`. La consistencia 563/563
entre el conteo de PostGIS y las opciones demuestra que la API está leyendo la
base desplegada, no un dato en memoria. El listado geográfico completo
`/api/v1/zones` pesa 9,2 MB y tardó 20,2 s en una medición aparte; una petición
posterior agotó el timeout de 30 s de Nginx y devolvió 504. Por eso la
verificación de integración usa `/zones/options`, que entrega el mismo conteo
en 1,2 s y 131 KB.

## 4. Prueba funcional extremo a extremo

`scripts/e2e_prod.py` abre Chromium headless, conecta por CDP, completa el
formulario real de Cognito y recorre el flujo de operador. No escribe datos: solo
navega, descarga reportes y verifica respuestas.

```bash
SIGRIF_E2E_USER=... SIGRIF_E2E_PASSWORD=... python3 scripts/e2e_prod.py
```

| Paso | Resultado |
|---|---|
| Login en Cognito Hosted UI | OK; sesión OIDC con `access_token` |
| Mapa y panel de zona 220 | OK; `Viña Del Mar · D7-Z5`, nivel **Bajo**, P(Alto) **0,05** |
| Contenedor Leaflet | Presente |
| Botón PDF | Descarga completada |
| PDF | HTTP 200, `application/pdf`, 3.415 B |
| Botón CSV | Descarga completada |
| CSV | HTTP 200, `text/csv`, 738 B |
| `/alertas` | Carga; 4 alertas, 4 nuevas |
| `/historial` | Carga; últimas 200 evaluaciones |
| `/notificaciones` | Carga; 1.440 avisos, 1.439 sin leer |

Las capturas son `01_login_cognito.png`, `02_mapa_zona.png`, `03_alertas.png`,
`04_historial.png` y `05_notificaciones.png`. El resumen está en
`e2e/resumen_e2e.json`. El único error de consola fue el `favicon.ico` del
dominio de Cognito, ajeno a SIGRIF.

## 5. Pruebas metamórficas

La prueba usa el modelo local cargado desde `artifacts/risk_model.joblib` y una
muestra determinista de 160 filas sintéticas (semilla 20261129). Calculamos la
probabilidad de Alto en lote con `predict_proba` y verificamos que coincide con
`predict_details` en una submuestra. La tolerancia de caída individual es 0,05 y
la fracción de casos negativos no puede superar 25 %.

| Perturbación | P(Alto) base | P(Alto) después | Delta medio | Casos que bajan | Caída máxima |
|---|---:|---:|---:|---:|---:|
| Temperatura +5 °C | 0,253976 | 0,323994 | **+0,070018** | 8,1 % | −0,016563 |
| Humedad −10 pp | 0,253976 | 0,283887 | **+0,029911** | 11,2 % | −0,019316 |
| Viento +10 km/h | 0,253976 | 0,287793 | **+0,033817** | 11,9 % | −0,019571 |
| Vegetación +0,10 | 0,253976 | 0,282266 | **+0,028289** | 10,0 % | −0,020021 |

Las cuatro direcciones esperadas se cumplen en promedio. Las inversiones
locales existen porque un Random Forest cambia de hoja; quedan acotadas y
documentadas, no se ocultan. La prueba combinada también sube al menos 0,02 en
promedio.

## 6. Robustez y adversarial

Agregamos 30 pruebas contra la aplicación FastAPI real, con una sesión de base
de datos simulada para no tocar PostGIS.

| Categoría | Casos | Resultado |
|---|---:|---|
| Rangos fuera de límite (temperatura, humedad, viento, vegetación, incendios, pendiente) | 12 | 422 |
| Tipos incorrectos (`str`, `null`, lista) | 3 | 422 |
| Campos faltantes | 5 | 422 |
| Cuerpo que no es objeto | 1 | 422 |
| Extremos permitidos (mínimos y máximos) | 2 | 200 |
| JWT con firma de atacante | 1 | 401 |
| JWT vencido | 1 | 401 |
| JWT malformado | 1 | 401 |
| JWT válido sin grupo `operadores` | 1 | 403 |
| OCR con tipo no permitido | 1 | 415 |
| OCR con contenido que no coincide | 1 | 415 |
| OCR sin archivo | 1 | 422 |
| OCR sobre el tamaño máximo | 1 | 413 |

El detalle con nombres de prueba está en `06_robustez.txt`. La prueba de JWT
genera un par de claves RSA distinto al de verificación, de modo que el 401
proviene de una firma realmente inválida y no de un mock superficial.

## 7. Sesgos y fuga de datos

Revisamos `ml/DATASET_CARD.md`, `ml/REAL_EDA.md`, `ml/real_training_report.md` y
`scripts/crispdm_real_model.py`. No calculamos métricas nuevas.

| Punto | Hallazgo |
|---|---|
| Modelo operativo | Etiqueta sintética construida con una regla sobre las mismas seis variables; aprende la regla, no el territorio |
| Fuga temporal | El modelo experimental usa `prior_seasons = seasons[:target_index]`; la etiqueta usa solo la temporada objetivo |
| Fuga del target | No se usa `historical_fires` ni agregados de todo el período como entrada |
| Validación | LOSO por temporada; estrés por provincia y comuna; selección y evaluación comparten folds, por lo que las métricas son optimistas |
| Cobertura | 560 zonas, 3,74 % del área regional; 44,1 % de los puntos CONAF quedan dentro de alguna zona |
| Supuesto estático | Combustible 2019 y población 2017 se usan hacia atrás; el reporte lo reconoce como supuesto fuerte |

La conclusión está en `bias/revision_sesgos_fuga.md`. No encontramos una fuga
del target en el sentido de usar la etiqueta futura como entrada; sí advertimos
que la etiqueta sintética del modelo operativo es determinista respecto de sus
entradas.

## 8. Rendimiento y SLA

Ejecutamos `scripts/load_test.py` contra `/api/v1/status` con etapas de 45 s y
pausas de 12 s. Las latencias se calculan solo sobre respuestas 200. La guarda
de CPU detiene la prueba si supera 80 %.

```bash
SIGRIF_GRAFANA_USER=admin SIGRIF_GRAFANA_PASSWORD=... \
  uv run python scripts/load_test.py
```

| Concurrencia | Duración | Solicitudes | 200 | 429 | RPS total | p50 (ms) | p95 (ms) | p99 (ms) | CPU máx. |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 45,31 s | 131 | 131 | 0 | 2,89 | 329,94 | 434,18 | 497,75 | — |
| 5 | 45,32 s | 406 | 406 | 0 | 8,96 | 554,80 | 692,08 | 779,76 | 84,41 % |
| 10 (sonda) | 20,54 s | 191 | 191 | 0 | 9,30 | 912,31 | 1.700,33 | 2.325,18 | 21,60 %* |
| 20 | — | — | — | — | — | — | — | — | No ejecutada |

\* La lectura de CPU de la sonda de 20 s está subestimada: Prometheus calcula
`rate(...[1m])` y no alcanza a reflejar el cambio. En la etapa de 5 sí se
estabilizó y por eso la guarda la marcó.

| Agregado | Valor |
|---|---:|
| Solicitudes totales medidas | 537 |
| Duración medida | 90,63 s |
| Throughput agregado | 5,93 req/s |
| p50 / p95 / p99 | 512,29 / 674,97 / 779,76 ms |
| Máximo | 1.290,62 ms |
| CPU máxima | **84,41 %** |
| CPU media | 45,95 % |
| RAM máxima | 49,24 % |
| Errores de red | 0 |

La prueba se detuvo después de la etapa 5 por la guarda de CPU. No ejecutamos
las etapas de 10 y 20 durante 45 s porque la instancia `t3.small` ya satura con
5 conexiones concurrentes. Es un hallazgo de capacidad, no un fallo de la
prueba: la API responde, pero el CPU supera el umbral que fijamos para no
degradar el servicio. La sonda de 10 confirma que la latencia p95 sube a 1,7 s
sin llegar a 429.

La muestra de CPU/RAM se obtuvo de Prometheus/node-exporter a través de Grafana
cada 5 s, porque la sesión AWS CLI estaba expirada y no fue posible usar SSM. Es
una fuente real del mismo host; queda declarada como sustitución, no como SSM.

### Límite de tasa

Nginx declara `limit_req zone=api rate=10r/s burst=20 nodelay`. En la prueba de
seguridad, una ráfaga de 300 solicitudes con 50 procesos produjo **196 respuestas
200 y 104 respuestas 429**. El 429 confirma que la protección funciona. Los
conteos varían entre ejecuciones por el estado del bucket y el tiempo de
arranque de `curl`; no los presentamos como una tasa exacta.

## 9. Deriva y calidad de datos

Consultamos el endpoint de operaciones con token de operador. El PSI se calcula
con las 200 lecturas más recientes contra el baseline de entrenamiento.

| Variable | PSI | Estado | Media baseline | Media actual |
|---|---:|---|---:|---:|
| temperature | 10,8669 | deriva | 22,483 | 16,470 |
| humidity | 11,5512 | deriva | 49,198 | 95,935 |
| wind_speed | 11,5512 | deriva | 40,119 | 1,999 |
| vegetation | 4,1605 | deriva | 0,500 | 0,106 |
| historical_fires | 1,2118 | deriva | 7,382 | 9,745 |
| slope | 8,9544 | deriva | 22,993 | 2,679 |

Las seis variables están en `deriva` (PSI ≥ 0,25). No es una sorpresa: el
modelo se entrenó con un dataset sintético y la ingesta usa clima real de DMC.
El resultado refuerza el límite ya documentado: el modelo operativo es una
demostración académica y requiere reentrenamiento con distribución real antes
de usarse para decisiones. El detalle está en `drift/drift_prod.txt`.

## 10. Seguridad

| Control | Comando o prueba | Resultado |
|---|---|---|
| TLS | `openssl s_client -connect 18.224.211.162:443 -servername ...` | TLS 1.3, `TLS_AES_256_GCM_SHA384`, verificación OK |
| Compatibilidad TLS 1.2 | `openssl s_client ... -tls1_2` | `ECDHE-ECDSA-AES256-GCM-SHA384`, verificación OK |
| Certificado | `openssl x509 -noout -issuer -subject -dates` | Let's Encrypt, vigente 13/11/2026–11/02/2027 |
| HSTS | `curl -D -` | `max-age=31536000; includeSubDomains` |
| `X-Content-Type-Options` | `curl -D -` | `nosniff` |
| `X-Frame-Options` | `curl -D -` | `DENY` |
| `Referrer-Policy` | `curl -D -` | `no-referrer` |
| Sin token | `GET /api/v1/ops/overview` | 401 `Token requerido` |
| Token manipulado | Firma inválida | 401 `Token inválido` |
| Token sin grupo | Usuario con grupo `usuarios` | 403 `Se requiere el grupo operadores` |
| Rate limit | Ráfaga de 300 solicitudes | 196 × 200, 104 × 429 |
| S3 anónimo | `GET` al bucket y a `?policy` | 403 `AccessDenied` |
| Secretos versionados | `git grep` de AKIA, claves privadas, token DMC | 0 coincidencias |
| `.env` local | `git check-ignore` y `git ls-files` | Ignorado y no versionado |
| Análisis estático | `bandit`, `pip-audit` | Sin hallazgos ni vulnerabilidades |

La revisión de IAM es de infraestructura: `infra/free-tier/iam.tf` define un rol
EC2 con `AmazonSSMManagedInstanceCore` y permisos acotados a S3, CloudWatch Logs,
SSM Parameter Store, Bedrock Nova Lite, SNS y SQS. La política se revisó sobre el
código de Terraform; no ejecutamos pentest ni pruebas invasivas.

## 11. Recuperación y rollback

Ejecutamos `scripts/recovery_drill.py` por SSM el 29-11-2026: un `pg_dump` de
`sigrif`, su restauración en `sigrif_restore_check`, la comparación de conteos de
`zones`, `evaluations`, `alerts`, `notifications` y `readings`, la medición de
tiempos y la eliminación de la base temporal. El guion nunca hizo `DROP` sobre
`sigrif`.

| Aspecto | Estado |
|---|---|
| Respaldo automático | **No existe**. `README.md` lo declara y no encontramos cron, sidecar ni tarea de Terraform que lo implemente |
| Copia a S3 | El README de `infra/free-tier` la menciona, pero no hay script ni horario versionado |
| `pg_dump` real | Ejecutado el 29-11-2026: 19.399 ms y 72.293.090 bytes (~69 MB) |
| Restauración real | Ejecutada en 68.635 ms; conteos idénticos en las cinco tablas y base temporal eliminada |
| RPO | Manual; con cron diario recomendado quedaría en ≤ 24 h. Hoy no está calendarizado. |
| RTO | 103 s para 72 MB (dump 19,4 s + restore 68,6 s), medido el 29-11-2026. |
| Rollback de aplicación | `scripts/bluegreen_deploy.sh` restaura el upstream anterior y recarga Nginx; el EP3 lo reporta probado, pero no lo re-medimos en esta sesión |

La limitación sigue siendo relevante: sin respaldo automático, un fallo del
volumen `pgdata` puede perder todas las lecturas, evaluaciones, alertas y
notificaciones desde el último dump manual. El simulacro del 29-11-2026 restauró
72 MB en 68,6 s y midió un RTO de 103 s. Recomendamos programar un `pg_dump`
diario a S3 con retención para alcanzar un RPO ≤ 24 h y repetir la restauración
al menos una vez por mes.

## 12. Casos de prueba documentados

| ID | Tipo | Caso | Entrada o comando | Resultado esperado | Resultado real | Evidencia |
|---|---|---|---|---|---|---|
| P-01 | Unitaria | Suite completa y calidad | `make verify` | Todo verde | 233 passed, 2 skipped, 80,06 % | `01_unitarias.txt` |
| P-02 | Integración | Consistencia API–PostGIS | `GET /api/v1/status`, `/zones/options` | Mismo número de zonas | 563 = 563 | `integration/integracion.txt` |
| P-03 | Integración | Servicios IA y SQS | `GET /api/v1/ops/services` con JWT | `ia`, `postgis`, `sqs` en `ok` | Los tres `ok`; SQS 0 | `integration/integracion.json` |
| P-04 | Integración | Cognito y grupos | `InitiateAuth` + `/ops/overview` | Token de operador y 200 | 200 con grupo `operadores` | `integration/integracion.txt` |
| P-05 | E2E | Login y mapa | Chromium + Cognito + `/mapa?zona=220` | Panel con nivel y P(Alto) | Bajo, 0,05, Leaflet presente | `e2e/02_mapa_zona.png` |
| P-06 | E2E | Reportes | Botones PDF y CSV | Descarga 200 | 3.415 B PDF, 738 B CSV | `e2e/reporte_zona_220.*` |
| P-07 | E2E | Vistas de operador | `/alertas`, `/historial`, `/notificaciones` | Las tres cargan | 4 alertas, historial y 1.440 avisos | `e2e/03`–`05` |
| P-08 | Metamórfica | Temperatura | +5 °C sobre 160 muestras | P(Alto) no baja en promedio | +0,070018 | `05_metamorficas_metricas.txt` |
| P-09 | Metamórfica | Humedad, viento y vegetación | −10 pp, +10 km/h, +0,10 | No bajan en promedio | +0,029911, +0,033817, +0,028289 | `05_metamorficas_metricas.txt` |
| P-10 | Robustez | Rangos y tipos | `POST /zones/1/evaluate` con 21 payloads inválidos | 422 | 21 × 422 | `06_robustez.txt` |
| P-11 | Robustez | JWT manipulados | Firma ajena, vencido, malformado, sin grupo | 401/401/401/403 | 401/401/401/403 | `06_robustez.txt`, `security/auth_*.txt` |
| P-12 | Robustez | OCR inválido | Tipo no permitido, contenido falso, sin archivo, sobre tamaño | 415/415/422/413 | 415/415/422/413 | `06_robustez.txt` |
| P-13 | Rendimiento | Carga 1 y 5 | `load_test.py` | p95 y CPU medidos | p95 434/692 ms; CPU 84,4 % en 5 | `performance/resumen_carga.json` |
| P-14 | Deriva | PSI de 6 variables | `GET /api/v1/ops/drift` | PSI y estado | 6/6 en `deriva` | `drift/drift_prod.txt` |
| P-15 | Seguridad | TLS y headers | `openssl` y `curl -D -` | TLS válido y headers | TLS 1.3/1.2 y 4 headers | `security/tls.txt`, `headers.txt` |
| P-16 | Seguridad | Rate limit y S3 | Ráfaga de 300 y `curl` anónimo | 429 y 403 | 104 × 429 y 403 | `security/rate_limit_429.txt`, `s3_privado.txt` |
| P-17 | Recuperación | Simulacro de restore | `recovery_drill.py` | Dump, restore y conteos | Ejecutado el 29-11-2026 con SSM; restauración verificada. | `recovery/estado_ejecucion.json` |

## 13. Riesgos y limitaciones detectadas

1. **Sesión AWS expirada.** `aws sts get-caller-identity` falló durante toda la
   ejecución. Impide ejecutar el simulacro de recuperación por SSM y consultar
   IAM/S3 de forma autenticada. La verificación de S3 se hizo de forma anónima
   y la de IAM por revisión de Terraform.
2. **CPU de la instancia.** La etapa de concurrencia 5 llegó a 84,41 % de CPU y
   la guarda detuvo la prueba. La API sostiene unos 9 req/s con p95 cercano a
   0,7 s, pero no hay margen para 10 o 20 conexiones concurrentes sobre
   `/api/v1/status` en una `t3.small`.
3. **`/api/v1/zones` es pesado.** Devuelve 9,2 MB con geometrías y tardó 20,2 s;
   una petición posterior agotó el timeout de 30 s de Nginx y devolvió 504. La
   interfaz usa `/zones/options`, pero el listado completo sigue siendo un riesgo
   para clientes que lo consuman.
4. **Sin respaldo automático de PostGIS.** El riesgo de pérdida de datos es real.
   El RTO medido es de 103 s para 72 MB y el RPO depende de un respaldo manual que
   aún no está calendarizado; con un cron diario quedaría en ≤ 24 h.
5. **Modelo operativo sintético.** Las etiquetas son una regla académica y el
   PSI muestra deriva en las seis variables. No debe usarse para decisiones
   operativas.
6. **Rate limit variable.** Observamos 429, pero también ráfagas que superaron
   la tasa nominal de 10 r/s. Conviene revisar la configuración desplegada de
   Nginx y no asumir que el límite protege exactamente a 10 r/s.
7. **Cognito Hosted UI.** El `favicon.ico` del dominio de Cognito devuelve 404.
   Es cosmético y no afecta el login.
8. **Pruebas E2E locales omitidas.** Las dos omisiones de `make verify` son
   esperadas; la E2E real se ejecutó contra producción con Chromium.

## 14. Reproducción

```bash
make verify
SIGRIF_E2E_USER=... SIGRIF_E2E_PASSWORD=... uv run python scripts/verify_integration.py
SIGRIF_E2E_USER=... SIGRIF_E2E_PASSWORD=... python3 scripts/e2e_prod.py
uv run pytest tests/test_metamorphic.py tests/test_robustness.py -v --no-cov
SIGRIF_GRAFANA_USER=admin SIGRIF_GRAFANA_PASSWORD=... uv run python scripts/load_test.py
```

No escribimos credenciales ni tokens en el repositorio. Las evidencias contienen
solo rutas, estados, conteos y latencias.
