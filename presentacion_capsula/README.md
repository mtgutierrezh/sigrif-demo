# Presentación de apoyo · SIGRIF EFT (6 láminas)

Material de apoyo para la cápsula técnica. **Máximo 6 láminas**, sin texto que
no esté respaldado por el sistema real.

| Archivo | Uso |
|---|---|
| [`SIGRIF_Capsula_EFT.pdf`](SIGRIF_Capsula_EFT.pdf) | Versión para proyectar o subir. |
| [`SIGRIF_Capsula_EFT.pptx`](SIGRIF_Capsula_EFT.pptx) | Fuente editable (PowerPoint / LibreOffice / Google Slides). |
| [`build_deck.py`](build_deck.py) | Generador reproducible con python-pptx. |

**Formato:** 16:9, 13,33 × 7,5 in, tema oscuro, acento lima.
**Fecha de datos:** 29-11-2026.
**Estado:** listo para revisar; no incluye contraseñas ni tokens.

## Contenido por lámina

### 01 · Problema y valor

- Título: **"Riesgo de incendios, priorizado."**
- Idea: la información está dispersa; SIGRIF la convierte en una decisión
  operativa explicable.
- Cifras: **563 zonas**, **38 comunas**, **24.596 celdas H3**.
- Imagen: mapa con el **escenario simulado** de Sector Tranque de la Luz en
  nivel Alto, P(Alto) 1,00 y cinco acciones prescriptivas.
- Aviso: el escenario es simulado (entrada manual de variables), **no una
  predicción real**; prototipo académico que no reemplaza a CONAF ni SENAPRED.

**Fuente:** `docs/evidencias/mapa/08_mapa_alto.png`,
`EA3/EP3/evidencias/.../outputs/evaluate_zone51_alto.json`.

### 02 · Arquitectura

- Título: **"Una EC2 con Docker Compose, no un clúster"**.
- Diagrama: usuario → Nginx+React → API → IA; API/IA/ingesta → PostGIS;
  ingesta → SNS/SQS; IA → OCR; Prometheus/Grafana.
- Panel: EC2 `t3.small`, AL2023, 20 GB gp3, `us-east-2`, blue-green `blue` con
  `sigrif-backend:fase2`, SSM sin SSH, **sin ECS/Fargate/ALB/RDS/ECR**.
- Mensaje: los servicios administrados son Cognito, SNS/SQS, S3, Bedrock y
  CloudWatch; el cómputo propio está en el host.

**Fuente:** `docker-compose.prod.yml`, `nginx/nginx.prod.https.conf`,
`scripts/bluegreen_deploy.sh`, `/api/v1/version`.

### 03 · IA y datos

- Título: **"Un modelo simple, explícito y acotado"**.
- Modelo: `random-forest-0.2.0`, seis variables.
- Métricas: accuracy **0,875**, macro F1 **0,8644**, weighted F1 **0,8761**,
  CV 5-fold **0,876 ± 0,0124**, 3.000 registros (2.400/600).
- Datos: DMC cada 15 min + Open-Meteo; CONAF 2019; incendios 2010–2025; SRTM
  30 m; 563 zonas; 24.596 celdas H3; 1.978 polígonos.
- Límite: etiquetas académicas; **CRISP-DM experimental, no operativo**;
  población en **51/563** zonas.

**Fuente:** `ml/metrics.json`, `ml/model_metadata.json`, `/api/v1/ops/priority`.

### 04 · Operación y seguridad

- Título: **"Roles, TLS y observabilidad en el mismo flujo"**.
- Seguridad: Cognito + JWT RS256, grupos; 401/403; TLS 1.2/1.3 + HSTS; rate
  limit 10 r/s; `/metrics` solo localhost; SSM sin SSH; IMDSv2; contenedor no
  root; secretos en SSM; S3 privado.
- Operación: Prometheus + Grafana (10 paneles), CloudWatch (5 log groups +
  alarmas), `/operaciones`, blue-green con verificación `X-App-Color`.
- Imagen: dashboard **SIGRIF · Operación** sin recorte adicional, con las 10
  tarjetas y la fila KPI completas (captura 16-11-2026; el panel de drift
  inferior queda parcial porque la captura original termina ahí).
- Estado: blue activo, `sigrif-backend:fase2`, modelo 0.2.0.

**Fuente:** `docs/evidencias/operacion/09_grafana_dashboard.png`, `auth.py`,
`nginx.prod.https.conf`, `observability/`.

### 05 · Resultados

- Título: **"Lo que está funcionando hoy"**.
- Tarjetas: 563/38; 24.596 H3; **233 pruebas backend + 38 frontend** (2
  omitidas, 80,06 %); accuracy 0,875; blue-green `blue`; **p95 1,69 s**.
- p95: **1.689 ms** sobre las últimas **500 solicitudes a la API**, reportado
  por `/api/v1/status` (ventana móvil desde el último despliegue; no es una
  prueba de carga).
- Alertas: **0 zonas en nivel Alto** (clasificación del modelo) y **4 alertas
  abiertas** en la bandeja de gestión (creadas entre el 16 y el 25 de
  noviembre). No son el mismo contador.
- Nota: la línea base era **195 backend**; la matriz ampliada de robustez y
  metamórficas llegó a **233 + 2 omitidas** y **80,06 %**.
- Verificación: 29-11-2026 03:48 CLT, commit `cf15259`, 563 zonas, DMC hace 18
  min.
- Aviso: no se incluyen métricas de usuarios, ahorro ni impacto porque no fueron
  medidas.

**Fuente:** `/api/v1/status`, `/api/v1/version`,
`docs/evidencias/salidas/verificacion_2026-11-29.txt`, `/api/v1/ops/executive` y
el centro de alertas.

### 06 · Continuidad

- Título: **"De prototipo académico a operación real"**.
- Límites: una EC2; PostGIS en el host; sin backup automático; etiquetas
  académicas; 51/563 con población; CRISP-DM experimental; OIDC bloqueado;
  sin WAF, Alembic ni rotación formal.
- Siguientes pasos: validar con CONAF/SENAPRED; RDS + backups + Alembic;
  ECS/ALB o Multi-AZ; completar población y capas críticas.
- Cierre: no reemplaza a CONAF ni SENAPRED; URL y repo.

**Fuente:** `README.md §14`, `docs/arquitectura/ARQUITECTURA.md §11`.

## Reparto y tiempos de la cápsula

| Tiempo | Lámina | Expositor | Tema |
|---|---|---|---|
| 0:00–1:05 | 01 | Víctor | Problema, propuesta y alcance |
| 1:05–2:50 | 02 | Matías | Arquitectura desplegada |
| 2:50–4:10 | 03 | Matías | Datos y modelo |
| 4:10–5:55 | 04 | David | Despliegue, seguridad y operación |
| 5:55–8:00 | demo | Víctor | Demo del flujo real |
| 8:00–9:10 | 05 | David | Resultados y evidencia |
| 9:10–9:45 | 06 | Víctor | Límites, continuidad y cierre |

**Duración objetivo:** 9:45, dentro del rango de 8 a 10 minutos.
**Pieza separada:** el pitch ejecutivo de 2 minutos no se incluye en esta
cápsula. Tiene su propio guion en `../videos/GUION_PITCH.md` y lo narra Víctor.

## Cómo regenerar

```bash
python3 presentacion_capsula/build_deck.py
cd presentacion_capsula
soffice --headless --convert-to pdf --outdir . SIGRIF_Capsula_EFT.pptx
```

Requiere `python-pptx` y `Pillow`. Las imágenes se recortan con `ImageOps.fit`
desde `docs/evidencias/`; si se reemplaza una captura, revisar el encuadre.

## Criterios de diseño

- Una idea por lámina; el texto de apoyo no compite con la voz.
- Cifras grandes y fechadas; nada de "millones de usuarios" ni ahorros no
  medidos.
- El diagrama de arquitectura muestra la EC2 y Docker Compose, no ECS.
- La lámina de continuidad declara las brechas en vez de ocultarlas.
- Paleta: fondo `#0A0E0D`, panel `#121916`, texto `#F3F6F0`, acento `#D7FF3E`,
  alerta `#FF8A4C`.

## Pendientes

- Revisar la lámina 01 si se quiere usar una captura más reciente del mapa.
- Si se graba la cápsula antes del EFT, reemplazar la captura de Grafana por una
  del día de la grabación.
- Reparto de voces definido: Víctor, Matías y David.
- Exportar también a Google Slides si el jurado lo pide; el PPTX es la fuente.
