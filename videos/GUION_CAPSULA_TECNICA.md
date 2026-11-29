# Guion · Cápsula técnica SIGRIF (8–10 min)

**Objetivo:** explicar el problema, la arquitectura real, la IA, la demo y los
límites, sin exagerar.
**Duración objetivo:** 9 min 20 s (margen hasta 10 min).
**Formato:** 1920×1080, voz en off + captura de pantalla.
**Reparto sugerido:** Matías (problema, arquitectura, cierre), David (datos e
IA), Víctor (demo, operación y seguridad). Ajustar según disponibilidad.

> **Regla de oro:** si una toma en vivo falla, no improvisar datos. Usar la
> captura de respaldo y decir que es una captura.

## Resumen de tomas

| Tiempo | Sección | Speaker | Imagen |
|---|---|---|---|
| 0:00–0:35 | Gancho y presentación | Matías | Landing + mapa |
| 0:35–1:35 | Problema, propuesta y alcance | Matías | Mapa y panel de zona |
| 1:35–3:15 | Arquitectura real | Matías | Diagrama de contenedores/despliegue |
| 3:15–4:45 | Datos y modelo | David | Tabla de métricas + mapa H3 |
| 4:45–6:45 | Demo: mapa, zona, simulador | Víctor | `/mapa`, `/zonas`, simulador |
| 6:45–8:15 | Operación, seguridad y CI/CD | Víctor | `/operaciones`, Grafana, `/docs` |
| 8:15–9:20 | Resultados, límites y cierre | Matías | Resumen + URL |

---

## 0:00–0:35 · Gancho

**Imagen:** landing de SIGRIF y transición al mapa con la capa de riesgo.

**Matías:** "Valparaíso tiene 563 zonas, 38 comunas y datos meteorológicos que
cambian cada 15 minutos. La pregunta operativa no es si hay riesgo, sino **qué
zona revisar primero y qué hacer**. Esto es SIGRIF: un prototipo académico que
convierte esos datos dispersos en una prioridad explicable."

**Texto en pantalla:** SIGRIF · Riesgo de incendios · Región de Valparaíso.

**No decir:** "somos un sistema oficial" ni "predecimos incendios".

## 0:35–1:35 · Problema, propuesta y alcance

**Imagen:** mapa de riesgo, panel de zona y tabla de zonas.

**Matías:** "Hoy la información está en la DMC, en el catastro de CONAF, en IDE
Chile y en planillas municipales. SIGRIF integra esas fuentes y entrega cuatro
cosas: un mapa de riesgo por zona, una evaluación con probabilidades y factores,
una prescripción de acciones preventivas y un centro de alertas con
responsable e historial."

"El alcance es acotado: es una demo funcional para la Región de Valparaíso, con
563 zonas y 38 comunas. No reemplaza a CONAF ni a SENAPRED. Las etiquetas del
modelo son académicas: validan la regla de entrenamiento, no el riesgo real."

**Imagen:** `08_mapa_alto.png` o zona en Alto en vivo.

**Matías:** "El valor está en la trazabilidad: cada evaluación guarda modelo,
probabilidades, factores, usuario y fecha. Y si la IA falla, la API responde 503
en vez de inventar una predicción."

## 1:35–3:15 · Arquitectura real

**Imagen:** `docs/diagramas/02_contenedores_c4.png` y luego
`04_despliegue_c4.png`.

**Matías:** "La arquitectura desplegada es una **EC2 `t3.small`** con **Amazon
Linux 2023**, **20 GB gp3** y **Docker Compose**, en `us-east-2`. No hay ECS, no
hay Fargate, no hay ALB ni RDS. Esa decisión fue deliberada por costo y
simplicidad para un prototipo de una sola instancia."

"El tráfico entra por **Nginx**, que sirve la SPA de React, termina TLS con
Let's Encrypt, aplica rate limit y proxya `/api` hacia la API. La API es
**FastAPI** y corre en blue/green: `api-blue` y `api-green`, con un upstream en
Nginx. Hoy el color activo es **blue** con la imagen
**`sigrif-backend:fase2`**."

"La API habla con **PostGIS 16**, con el servicio de **IA** y con **Cognito**
para validar tokens. La IA es un Random Forest de scikit-learn. La ingesta corre
cada 15 minutos contra la **DMC**, con **Open-Meteo** de respaldo, y publica
`lectura.creada` en **SNS**; **SQS** entrega a la IA, que evalúa y persiste. La
cola tiene DLQ y tres reintentos."

"Amazon S3 guarda el artefacto del modelo y los bundles; Bedrock hace el OCR de
fichas con **Nova Lite**; CloudWatch recibe logs y alarmas. Prometheus y Grafana
viven en el mismo host y muestran la operación."

**Texto en pantalla (opcional):** EC2 t3.small · Docker Compose · Nginx ·
FastAPI · PostGIS · SNS/SQS · Cognito · Bedrock.

**Énfasis:** "Si alguien pregunta por ECS: está en `infra/` como arquitectura
objetivo, pero **no está desplegado**. La arquitectura activa es EC2."

## 3:15–4:45 · Datos y modelo

**Imagen:** tabla de métricas (`ml/metrics.json`) y mapa con malla H3.

**David:** "El modelo operativo se llama **`random-forest-0.2.0`**. Usa seis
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

**Imagen:** `03_mapa_combustible.png` y `04_mapa_probabilidad.png`.

**David:** "La malla H3 se usa para combustible y probabilidad histórica. El
riesgo operativo sigue siendo por zona, no por celda."

## 4:45–6:45 · Demo

**Imagen:** `/mapa` con sesión de operador.

**Víctor:** "Voy a mostrar el flujo real. Abro el mapa. Puedo alternar entre
**Riesgo**, **Combustible** y **Probabilidad histórica**. La malla H3 se activa
desde zoom 12 y solo pide el bbox visible, para no descargar las 24.596 celdas."

"Busco una zona, por ejemplo **Sector Tranque de la Luz**, y abro el panel. Veo
nivel, P(Alto), las seis variables, el combustible dominante y la fuente de la
última lectura. Desde acá puedo **evaluar un escenario**."

**Acción:** usar el simulador con preset **Alto** (temperatura 36 °C, humedad
18 %, viento 65 km/h, vegetación 0,9, incendios 80, pendiente 38°). Si la zona
elegida no genera Alto, usar el preset Alto del simulador y decirlo.

**Víctor:** "El resultado trae nivel, probabilidades, factores y hasta cinco
acciones prescriptivas. La evaluación queda registrada y, si es Alto, se abre
una alerta con cooldown de seis horas por zona."

**Imagen:** `/alertas` y `/operaciones`.

**Víctor:** "En **Alertas** el operador asigna responsable, cambia estado y deja
historial. En **Operaciones** veo frescura, distribución, zonas críticas, cola
SQS, drift y las últimas ingestas. En **Prioridad** está el ranking explicable;
en **Acciones**, el registro preventivo; en **Historial**, la trazabilidad."

**No hacer:** no evaluar 20 zonas en vivo; no mostrar la contraseña al hacer
login; no abrir `ACCESOS_SISTEMA.txt` en pantalla.

## 6:45–8:15 · Operación, seguridad y CI/CD

**Imagen:** Grafana `/grafana/` con sesión; luego `/docs`; luego diagrama CI/CD.

**Víctor:** "Grafana muestra el dashboard **SIGRIF · Operación** con diez
paneles: requests por estado, latencia p95, mensajes de IA, servicios, cola SQS,
frescura, alertas y drift PSI. CloudWatch recibe los logs de API, IA, Nginx,
PostGIS e ingesta, y tiene alarmas de CPU y status check."

"En seguridad: Cognito con grupos **usuarios** y **operadores**. Sin token, la
API responde 401; con un usuario del grupo usuarios, 403 en las rutas de
operador. Nginx aplica TLS 1.2/1.3, HSTS, rate limit de 10 r/s y restringe
`/metrics` a localhost. La instancia no tiene SSH: se administra por SSM. Los
secretos están en SSM, no en el repositorio. Los contenedores corren como
usuario no root."

"En calidad: **195 pruebas backend** en la medición base, 2 omitidas, cobertura
**79,7 %**; **38 pruebas frontend**. La verificación final, con la matriz
ampliada de robustez y metamórficas, llegó a **233 aprobadas + 2 omitidas** y
**80,06 %**. El CI corre ruff, mypy, pytest, bandit y pip-audit."

"El deploy automático está preparado en `deploy.yml`, pero la organización
bloquea OIDC por SCP. Por eso el job está desactivado y el despliegue se hace
por SSM. El blue-green sí está operativo: levanta el color inactivo, espera
`/health`, cambia el upstream y verifica `X-App-Color` antes de apagar el
anterior."

## 8:15–9:20 · Resultados, límites y cierre

**Imagen:** resumen con URL, repo y métricas; volver al mapa.

**Matías:** "En resumen: SIGRIF está desplegado en una producción demostrativa en
`sigrif-valparaiso.duckdns.org`, con 563 zonas, ingesta DMC cada 15 minutos,
modelo operativo `random-forest-0.2.0` y blue-green activo en blue. El estado
del 29 de noviembre confirma 563 zonas y datos frescos."

"Los límites son claros: una sola EC2, PostGIS en el mismo host, sin backup
automático de la base, etiquetas académicas, población en 51 de 563 zonas y
deploy automático bloqueado. La evolución natural es ECS o Multi-AZ, RDS con
respaldos, migraciones con Alembic y validación con datos oficiales."

"Pero para el objetivo del curso, el sistema demuestra el ciclo completo:
datos reales, inferencia explicable, operación, alertas, reportes, seguridad y
observabilidad. Gracias."

**Cierre en pantalla:** URL + repo + "Equipo 7".

---

## Checklist antes de grabar

- [ ] `/health` responde 200 y `/api/v1/version` muestra `app_color: blue`.
- [ ] `/api/v1/status` muestra 563 zonas y `stale: false`.
- [ ] Sesión de operador iniciada en una pestaña; sesión de usuario en otra.
- [ ] Grafana abierto con sesión y dashboard `SIGRIF · Operación`.
- [ ] Diagramas 02 y 04 abiertos en el visor de imágenes.
- [ ] `ml/metrics.json` abierto en una pestaña, sin editar.
- [ ] Capturas de respaldo en `docs/evidencias/`.
- [ ] Micrófono probado; notificaciones silenciadas; zoom 110 %.
- [ ] `ACCESOS_SISTEMA.txt` fuera de la pantalla compartida.

## Frases que no se deben decir

- "Usamos ECS/Fargate en producción" → falso.
- "El modelo predice incendios reales" → falso.
- "Tenemos alta disponibilidad" → falso.
- "El deploy es automático" → falso en esta cuenta.
- "Somos un sistema oficial" → falso.
- "Cobertura de población completa" → falso: 51/563.
