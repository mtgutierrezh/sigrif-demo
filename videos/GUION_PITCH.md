# Guion · Pitch SIGRIF (2 min)

**Objetivo:** que el jurado entienda el problema, vea el producto y recuerde una
sola idea: **SIGRIF convierte datos dispersos en una prioridad operativa
explicable**.
**Duración:** 2:00 exactos.
**Narrador:** una voz (sugerido: Matías). Si son dos, dividir en 1:05.

## 0:00–0:15 · Gancho

**Imagen:** mapa de riesgo con una zona en Alto.

**Voz:** "En Valparaíso, una zona puede pasar de riesgo Bajo a Alto en una
tarde. La pregunta no es si hay datos, sino **qué zona revisar primero y qué
hacer hoy**."

## 0:15–0:40 · Problema

**Imagen:** logos/iconos de DMC, CONAF, IDE y una planilla.

**Voz:** "La información está dispersa: meteorología en la DMC, combustible en
CONAF, límites en IDE Chile, historial en planillas. El operador pierde tiempo
cruzando fuentes y no tiene una recomendación trazable."

## 0:40–1:05 · Solución

**Imagen:** mapa → panel de zona → acciones.

**Voz:** "SIGRIF integra esas fuentes en un mapa de **563 zonas y 38 comunas**.
Cada zona tiene nivel, probabilidad de Alto, factores y una prescripción de
acciones. El operador puede simular escenarios, gestionar alertas y descargar
reportes PDF o CSV."

## 1:05–1:30 · IA y datos

**Imagen:** tabla de métricas y capa de combustible.

**Voz:** "El modelo operativo es un Random Forest con seis variables:
temperatura, humedad, viento, vegetación, incendios históricos y pendiente.
Obtiene **accuracy 0,875** y **macro F1 0,864** sobre 600 casos de prueba. La
ingesta usa la DMC cada 15 minutos, con Open-Meteo de respaldo."

## 1:30–1:50 · Evidencia y confianza

**Imagen:** Grafana, Swagger y diagrama de despliegue.

**Voz:** "Está desplegado en AWS, en una **EC2 `t3.small` con Docker Compose**,
no en ECS. Tiene Cognito con roles, TLS, blue-green, Prometheus/Grafana y **195
pruebas backend más 38 frontend**. Es un prototipo académico: no reemplaza a
CONAF ni a SENAPRED."

## 1:50–2:00 · Cierre

**Imagen:** URL y equipo.

**Voz:** "SIGRIF no promete predecir el futuro: ordena el presente para actuar
a tiempo. Muchas gracias."

---

## Versión de 20 segundos (ascensor)

"SIGRIF es un prototipo académico que integra meteorología, combustible e
historial de incendios para priorizar 563 zonas de Valparaíso. Da nivel,
probabilidad, factores y acciones, con alertas y reportes. Corre en AWS con
Random Forest y no reemplaza a CONAF ni SENAPRED."

## Checklist

- [ ] Decir "académico" y "no reemplaza" antes del cierre.
- [ ] No mostrar contraseñas ni tokens.
- [ ] No decir ECS/Fargate.
- [ ] No prometer "predicción de incendios".
- [ ] Cerrar con la URL: `sigrif-valparaiso.duckdns.org`.
- [ ] Medir el tiempo: si pasa de 2:05, recortar la sección de métricas.
