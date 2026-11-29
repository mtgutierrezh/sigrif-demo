# Diagramas C4 de SIGRIF

Nueve vistas de la arquitectura **realmente desplegada** al 29-11-2026. Las
fuentes están en PlantUML/C4 y se exportan a PNG (documentos) y SVG (edición).

| # | Diagrama | Qué muestra | Fuente | Exportados |
|---|---|---|---|---|
| 01 | Contexto | Actores, SIGRIF y sistemas externos: DMC, Open-Meteo, CONAF/IDE, Cognito, Bedrock y SNS/SQS. | [`01_contexto_c4.puml`](01_contexto_c4.puml) | [PNG](01_contexto_c4.png) · [SVG](01_contexto_c4.svg) |
| 02 | Contenedores | Nginx+React, API, IA, ingesta, PostGIS, Prometheus, Grafana y node-exporter dentro de la EC2; servicios AWS administrados. | [`02_contenedores_c4.puml`](02_contenedores_c4.puml) | [PNG](02_contenedores_c4.png) · [SVG](02_contenedores_c4.svg) |
| 03a | Componentes de la API | Routers, auth, evaluación, cliente IA, alertas, prioridad, reportes y repositorio. | [`03a_componentes_api_c4.puml`](03a_componentes_api_c4.puml) | [PNG](03a_componentes_api_c4.png) |
| 03b | Componentes del servicio IA | Cargador del modelo, predictor, explicación, OCR, consumidor SQS y métricas. | [`03b_componentes_ia_c4.puml`](03b_componentes_ia_c4.puml) | [PNG](03b_componentes_ia_c4.png) |
| 04 | Despliegue | EC2 `t3.small`, AL2023, EBS 20 GB, Docker Compose, blue/green, Elastic IP, SSM y servicios AWS. | [`04_despliegue_c4.puml`](04_despliegue_c4.puml) | [PNG](04_despliegue_c4.png) · [SVG](04_despliegue_c4.svg) |
| 05 | CI/CD | `ci.yml`, `deploy.yml`, GHCR, S3, SSM, blue-green y el bloqueo OIDC por SCP. | [`05_ci_cd_c4.puml`](05_ci_cd_c4.puml) | [PNG](05_ci_cd_c4.png) · [SVG](05_ci_cd_c4.svg) |
| 06a | Secuencia de evaluación | Consulta autenticada, inferencia, persistencia y alerta. | [`06a_secuencia_consulta.puml`](06a_secuencia_consulta.puml) | [PNG](06a_secuencia_consulta.png) |
| 06b | Secuencia de OCR e ingesta | OCR con Bedrock, ficha confirmada e ingesta asíncrona con SNS/SQS. | [`06b_secuencia_ocr_ingesta.puml`](06b_secuencia_ocr_ingesta.puml) | [PNG](06b_secuencia_ocr_ingesta.png) |
| 07 | Flujo de código del servicio IA | `predict_risk` → `predict` → `predict_details` → `feature_vector`; OCR → `extract_text` → Bedrock. | [`07_flujo_codigo_ia.puml`](07_flujo_codigo_ia.puml) | [PNG](07_flujo_codigo_ia.png) |

Las vistas combinadas `03_componentes_c4.*` y `06_secuencia_evaluacion.*` se
conservan como referencia, pero el informe usa las versiones divididas para
mantener la fuente legible al imprimir.

## Lectura rápida

- **01 Contexto:** responde *quién usa SIGRIF y de qué sistemas depende*.
- **02 Contenedores:** responde *qué procesos corren y dónde*. Es la vista que
  desmiente que haya ECS/Fargate: todo el cómputo propio está en una EC2 con
  Docker Compose; SNS, SQS, S3, Cognito, Bedrock y CloudWatch son administrados.
- **03 Componentes:** responde *cómo se organiza la API y el servicio IA*.
- **04 Despliegue:** responde *en qué infraestructura corre y cómo se administra*.
- **05 CI/CD:** responde *qué se automatiza y qué está bloqueado*. El job de
  deploy está condicionado a `DEPLOY_ENABLED=true`; el OIDC no se pudo crear.
- **06 Secuencia:** responde *qué pasa en una evaluación y en una ingesta*.

## Cómo regenerar

Con PlantUML instalado (o el `plantuml.jar` usado en el curso):

```bash
cd docs/diagramas
plantuml -tpng *.puml
plantuml -tsvg *.puml
```

Con el jar:

```bash
java -jar plantuml.jar -tpng *.puml
java -jar plantuml.jar -tsvg *.puml
```

Las fuentes usan la librería estándar **C4-PlantUML** incluida en PlantUML
(`!include <C4/C4_Context>`, etc.). No requieren internet.

## Procedencia y decisiones

Se revisaron las fuentes de `EA1/EV1/diagramas/drawio` y
`EA2/EV2/diagramas_c4`. Los diagramas de EP2 describen una arquitectura
**ECS/Fargate + CloudFront + RDS + ALB**, que no corresponde al despliegue
vigente; por eso no se copiaron como si fueran actuales. Se conservaron del
trabajo previo el estilo C4, los nombres de actores y el flujo de evaluación.

Los diagramas nuevos se construyeron leyendo el código y la infraestructura:

- `docker-compose.prod.yml`, `nginx/nginx.prod.https.conf`,
  `scripts/bluegreen_deploy.sh`;
- `infra/free-tier/{compute,iam,messaging,observability,storage,cognito}.tf`;
- `src/sigrif/api/main.py`, `src/sigrif/ia/*`, `src/sigrif/ingest/*`,
  `src/sigrif/events.py`, `src/sigrif/worker/main.py`;
- estado en vivo (`/api/v1/version`, `/api/v1/status`) y evidencias de
  `EA3/EP3/evidencias/2026-11-16-final/`.

**No se agregaron componentes que no existan.** En particular:

- no hay ECS, Fargate, ALB, RDS, ECR, NAT, CloudFront ni Route 53;
- no hay cola RabbitMQ ni Kafka: el bus es SNS + SQS;
- no hay un servicio de autenticación propio: es Cognito;
- el OCR es Bedrock Nova Lite, no un modelo local;
- el modelo operativo es `random-forest-0.2.0`; el CRISP-DM es experimental.

## Notas de mantenimiento

- Si cambia la imagen activa o el color de blue-green, actualizar la etiqueta
  del diagrama 04 y el estado de `README.md`.
- Si se habilita OIDC y `DEPLOY_ENABLED=true`, actualizar el diagrama 05 y
  quitar la nota de bloqueo.
- Si se migra a ECS/RDS, recién entonces reutilizar los diagramas de EP2 como
  base de la nueva vista de despliegue.
