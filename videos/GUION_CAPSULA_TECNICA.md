# Guion · Cápsula Técnica Integrada SIGRIF (8–10 min)

**Objetivo:** explicar el problema, la arquitectura real, la IA, la demo y los
límites, sin exagerar.
**Duración objetivo:** 9 min 45 s. **Rango permitido:** 8:00–10:00.
**Formato:** video 1920×1080; mezcla de láminas, capturas de pantalla y demo
grabada. No se graba una sola toma continua: se edita.
**Reparto:** Víctor (apertura, demo y cierre), Matías (arquitectura, datos y
modelo) y David (despliegue, seguridad, operación y resultados).

> **Pieza separada:** el pitch ejecutivo de 2 minutos va aparte. No se incluye
> dentro de esta cápsula ni se graba como parte de ella.

> **Regla de oro:** si una toma en vivo falla, no improvisar datos. Usar la
> captura de respaldo y decir que es una captura.

---

## Resumen de tomas

| Tiempo | Bloque | Speaker | Apoyo |
|---|---|---|---|
| 0:00–1:05 | Problema, propuesta y alcance | Víctor | Landing + mapa |
| 1:05–2:50 | Arquitectura desplegada | Matías | `02_contenedores_c4.png` y `04_despliegue_c4.png` |
| 2:50–4:10 | Datos y modelo | Matías | Métricas + mapa H3 |
| 4:10–5:55 | Despliegue, seguridad y operación | David | `/operaciones`, Grafana, CI/CD |
| 5:55–8:00 | Demo del flujo real | Víctor | `/mapa`, simulador, `/alertas`, `/prioridad` |
| 8:00–9:10 | Resultados y evidencia | David | Tabla de carga, pruebas y recuperación |
| 9:10–9:45 | Límites, continuidad y cierre | Víctor | Lámina 06 + URL |

---

## 0:00–1:05 · Apertura: el problema

**Imagen:** landing de SIGRIF y transición al mapa con la capa de riesgo.

**Víctor:** "Valparaíso tiene 563 zonas, 38 comunas y datos meteorológicos que
cambian cada 15 minutos. Hoy esa información está repartida entre la DMC, el
catastro de CONAF, IDE Chile y planillas municipales. El operador sabe que hay
riesgo, pero no siempre sabe **qué zona revisar primero ni qué acción dejar
registrada**."

"SIGRIF integra esas fuentes en un mapa de riesgo por zona, con nivel,
probabilidad de Alto, factores explicables y una prescripción de acciones
preventivas. Es un prototipo académico: no reemplaza a CONAF ni a SENAPRED y no
promete predecir un incendio. Lo que sí hace es ordenar el presente para actuar
a tiempo."

**Texto en pantalla:** SIGRIF · Riesgo de incendios · Región de Valparaíso.

**No decir:** "somos un sistema oficial" ni "predecimos incendios".

---

## 1:05–2:50 · Arquitectura desplegada

**Imagen:** `docs/diagramas/02_contenedores_c4.png` y luego
`docs/diagramas/04_despliegue_c4.png`.

**Matías:** "La arquitectura desplegada es una **EC2 `t3.small`** con **Amazon
Linux 2023**, **20 GB gp3** y **Docker Compose**, en `us-east-2`. No hay ECS, no
hay Fargate, no hay ALB ni RDS. Fue una decisión deliberada por costo y
simplicidad para un prototipo de una sola instancia."

"El tráfico entra por **Nginx**, que sirve la SPA de React, termina TLS con
Let's Encrypt, aplica rate limit y proxya `/api` hacia la API. La API es
**FastAPI** y corre en blue-green: `api-blue` y `api-green`, con un upstream en
Nginx. Hoy el color activo es **blue** con la imagen
**`sigrif-backend:fase2`**."

"El blue-green levanta el color inactivo, espera `/health`, cambia el upstream y
verifica `X-App-Color` antes de apagar el anterior. Si el health check falla,
restaura el color anterior."

"La API habla con **PostGIS 16**, con el servicio de **IA** y con **Cognito**
para validar tokens. La IA es un Random Forest de scikit-learn. La ingesta corre
cada 15 minutos contra la **DMC**, con **Open-Meteo** de respaldo, y publica
`lectura.creada` en **SNS**; **SQS** entrega a la IA, que evalúa y persiste. La
cola tiene DLQ y tres reintentos."

"Amazon S3 guarda el artefacto del modelo y los bundles; Bedrock hace el OCR de
fichas con **Nova Lite**; CloudWatch recibe logs y alarmas. Prometheus y Grafana
viven en el mismo host y muestran la operación."

**Énfasis:** "Si alguien pregunta por ECS: está en `infra/` como arquitectura
objetivo, pero **no está desplegado**. La arquitectura activa es EC2."

---

## 2:50–4:10 · Datos y modelo

**Imagen:** tabla de métricas (`ml/metrics.json`) y mapa con malla H3.

**Matías:** "El modelo operativo se llama **`random-forest-0.2.0`**. Usa seis
variables: temperatura, humedad relativa, viento, vegetación combustible,
incendios históricos y pendiente. Se entrenó con 3.000 registros: 2.400 para
entrenar y 600 para probar, semilla 42."

"En el conjunto de prueba: **accuracy 0,875**, **macro F1 0,8644** y
**weighted F1 0,8761**. La validación cruzada de cinco folds dio F1 macro
**0,876** con desviación **0,0124**. La clase Alto tiene recall 0,875 y F1
0,8203; la matriz de confusión está en el informe."

"Estas métricas hay que leerlas con cuidado: las etiquetas son académicas.
Validan que el modelo aprendió nuestra regla, no que prediga el riesgo oficial.
Por eso el sistema muestra la fuente y la frescura, y por eso el modelo
**CRISP-DM** de `ml/real_model.*` queda como **experimental y no operativo**."

"En datos: **563 zonas**, **24.596 celdas H3 resolución 8**, **1.978 polígonos
forestales**, CONAF 2019, incendios 2010–2025 y SRTM 30 m. La población solo
está disponible en **51 de 563 zonas**; el resto se muestra como 'sin dato'."

"La malla H3 se usa para combustible y probabilidad histórica. El riesgo
operativo sigue siendo por zona, no por celda."

---

## 4:10–5:55 · Despliegue, seguridad y operación

**Imagen:** `/operaciones`, Grafana `/grafana/` y diagrama CI/CD.

**David:** "El despliegue se hace por **SSM**, sin SSH a la instancia. El
blue-green levanta el color inactivo, espera `/health`, cambia el upstream de
Nginx y verifica `X-App-Color` antes de apagar el anterior. La calidad corre en
GitHub Actions con ruff, mypy, pytest, bandit y pip-audit. El job de despliegue
automático está preparado en `deploy.yml`, pero la organización bloquea OIDC por
SCP; por eso está desactivado y el despliegue real se hace por SSM."

"En seguridad: Cognito con grupos **usuarios** y **operadores**. Sin token, la
API responde 401; con un usuario del grupo usuarios, 403 en las rutas de
operador. Nginx aplica TLS 1.2/1.3, HSTS, rate limit de 10 r/s y restringe
`/metrics` a localhost. Los secretos están en SSM, no en el repositorio. Los
contenedores corren como usuario no root y la instancia se administra por SSM."

"En observabilidad: CloudWatch recibe los logs de API, IA, Nginx, PostGIS e
ingesta, con alarmas de CPU y status check. Prometheus y Grafana muestran diez
paneles: requests por estado, latencia p95, mensajes de IA, servicios, cola SQS,
frescura, alertas y drift PSI. El dashboard se llama **SIGRIF · Operación**. La
idea es simple: si algo se degrada, el operador lo ve antes de que el usuario lo
note."

---

## 5:55–8:00 · Demo del flujo real

**Imagen:** `/mapa` con sesión de operador. Pestañas preabiertas para no perder
tiempo.

**Víctor:** "Voy a mostrar el flujo real. Abro el mapa. Puedo alternar entre
**Riesgo**, **Combustible** y **Probabilidad histórica**. La malla H3 se activa
desde zoom 12 y solo pide el bbox visible, para no descargar las 24.596 celdas."

"Busco una zona, por ejemplo **Sector Tranque de la Luz**, y abro el panel. Veo
nivel, P(Alto), las seis variables, el combustible dominante y la fuente de la
última lectura. Desde acá puedo **evaluar un escenario**."

**Acción:** usar el simulador con preset **Alto** (temperatura 36 °C, humedad
18 %, viento 65 km/h, vegetación 0,9, incendios 80, pendiente 38°).

**Víctor:** "El resultado trae nivel, probabilidades, factores y hasta cinco
acciones prescriptivas. La evaluación queda registrada y, si es Alto, se abre
una alerta con cooldown de seis horas por zona."

"Si el resultado no es Alto, lo digo: el modelo es probabilístico y el escenario
no siempre cruza el umbral. Lo importante es mostrar la probabilidad y los
factores, no forzar una etiqueta."

**Imagen:** `/alertas`, `/operaciones`, `/prioridad`, `/acciones` y `/historial`.

**Víctor:** "En **Alertas** el operador asigna responsable, cambia estado y deja
historial. En **Operaciones** veo frescura, distribución, zonas críticas, cola
SQS, drift y las últimas ingestas. En **Prioridad** está el ranking explicable;
en **Acciones**, el registro preventivo; en **Historial**, la trazabilidad. No
voy a abrir todas las pantallas: lo importante es que el flujo completo queda
registrado."

**No hacer:** no evaluar 20 zonas en vivo; no mostrar la contraseña al hacer
login; no abrir `ACCESOS_SISTEMA.txt` en pantalla.

---

## 8:00–9:10 · Resultados y evidencia

**Imagen:** lámina 05, tabla de carga y evidencia de recuperación.

**David:** "En resultados: **233 pruebas backend aprobadas**, 2 omitidas,
cobertura **80,06 %**; **38 pruebas frontend**. La integración dio **12/12** y el
E2E **4/4**: login Cognito, mapa y panel, PDF/CSV y vistas de operador."

"En carga controlada, con un usuario el p95 fue **434 ms**; con cinco usuarios,
**692 ms**; con diez hicimos una sonda de 20 segundos con p95 de **1,7 s**. La
etapa de veinte usuarios no se ejecutó porque la CPU llegó a **84,41 %** y la
guarda la detuvo. No hubo errores en las etapas ejecutadas."

"En recuperación, restauramos **72 MB en 68,6 segundos**; el proceso completo,
con dump y restore, tomó **103 segundos**. El RTO medido es 103 segundos. El RPO
no está garantizado: el respaldo es manual y recomendamos un `pg_dump` diario
para bajarlo a 24 horas."

"El sistema está en **blue** con `sigrif-backend:fase2`, 563 zonas y datos
frescos."

---

## 9:10–9:45 · Límites, continuidad y cierre

**Imagen:** lámina 06, URL y repo.

**Víctor:** "Los límites son claros: una sola EC2, PostGIS en el mismo host, sin
backup automático, etiquetas académicas, población en 51 de 563 zonas y deploy
automático bloqueado. La evolución natural es validar con CONAF y SENAPRED,
pasar a RDS con respaldos y Alembic, y escalar a ECS o Multi-AZ."

"Para el objetivo del curso, el sistema demuestra el ciclo completo: datos
reales, inferencia explicable, operación, alertas, reportes, seguridad y
observabilidad. SIGRIF no promete predecir el futuro: ordena el presente para
actuar a tiempo. Gracias."

**Cierre en pantalla:** URL + repo + "Equipo 7".

---

## Checklist antes de grabar

- [ ] `/health` responde 200 y `/api/v1/version` muestra `app_color: blue`.
- [ ] `/api/v1/status` muestra 563 zonas y `stale: false`.
- [ ] Sesión de operador iniciada en una pestaña; sesión de usuario en otra.
- [ ] Grafana abierto con sesión y dashboard `SIGRIF · Operación`.
- [ ] Diagramas 02 y 04 abiertos en el visor de imágenes.
- [ ] `ml/metrics.json` abierto en una pestaña, sin editar.
- [ ] Pestañas de `/mapa`, `/alertas`, `/prioridad`, `/acciones` e `/historial` preabiertas.
- [ ] Capturas de respaldo en `docs/evidencias/`.
- [ ] Micrófono probado; notificaciones silenciadas; zoom 110 %.
- [ ] `ACCESOS_SISTEMA.txt` fuera de la pantalla compartida.
- [ ] Cronómetro visible: avisar a los 8:00 y cerrar antes de 10:00.

## Frases que no se deben decir

- "Usamos ECS/Fargate en producción" → falso.
- "El modelo predice incendios reales" → falso.
- "Tenemos alta disponibilidad" → falso.
- "El deploy es automático" → falso en esta cuenta.
- "Somos un sistema oficial" → falso.
- "Cobertura de población completa" → falso: 51/563.
- "El pitch va dentro de la cápsula" → falso: es una pieza aparte.
