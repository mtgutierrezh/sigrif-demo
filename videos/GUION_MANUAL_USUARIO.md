# Guion · Manual de usuario SIGRIF (3–5 min)

**Audiencia:** usuario final y operador que ven SIGRIF por primera vez.
**Duración objetivo:** 4 min 30 s (máximo 5 min).
**Narrador:** una voz clara y pausada (sugerido: Víctor).
**Formato:** captura de pantalla + cursor visible; zoom 110 %.

> **Antes de grabar:** inicia sesión con el usuario de prueba y ten a mano
> `EA3/EP3/ACCESOS_SISTEMA.txt` **fuera de la pantalla**. Nunca escribas la
> contraseña en cámara.

## 0:00–0:20 · Qué es y cómo entrar

**Imagen:** landing.

**Voz:** "SIGRIF es el sistema de riesgo de incendios forestales de la Región de
Valparaíso. Se entra en **sigrif-valparaiso.duckdns.org**. La portada explica el
alcance y advierte que no reemplaza las alertas oficiales de CONAF ni
SENAPRED."

**Acción:** clic en **Ingresar**. Mostrar la pantalla de Cognito, escribir el
usuario y dejar la contraseña fuera de plano (o usar gestor de contraseñas).

**Voz:** "El acceso usa Cognito. Hay dos grupos: **usuarios**, que consulta el
mapa y el riesgo; y **operadores**, que además evalúa, simula, gestiona alertas
y descarga reportes."

## 0:20–1:10 · Mapa y capas

**Imagen:** `/mapa`.

**Voz:** "Este es el mapa. Arriba a la izquierda están las capas: **Riesgo**,
**Combustible** y **Probabilidad histórica**. La probabilidad histórica es
experimental y está marcada como no operativa."

**Acción:** alternar Riesgo → Combustible → Riesgo.

**Voz:** "La malla H3 se activa desde zoom 12 y solo carga las celdas visibles.
El color indica el nivel o el combustible dominante. La leyenda de la izquierda
explica cada color."

**Acción:** hacer zoom, abrir la leyenda, activar la malla.

**Voz:** "Puedo buscar una comuna o sector en el buscador, o usar **Cerca de
mí**. Ese botón pide permiso al navegador, elige la zona más cercana y **no
envía ni guarda tus coordenadas**."

## 1:10–2:00 · Panel de zona y evaluación

**Imagen:** panel derecho de una zona.

**Voz:** "Al seleccionar una zona veo el nivel, la probabilidad de Alto, las seis
variables de la última lectura, el combustible dominante y la fuente. Si la
zona no tiene lectura, aparece **Sin dato**; el sistema no rellena con valores
inventados."

**Acción:** abrir **Evaluar escenario y prescripción**.

**Voz:** "Como operador puedo mover las variables o usar un preset **Bajo**,
**Medio** o **Alto**. Al evaluar, la API llama al modelo, guarda la evaluación y
devuelve nivel, probabilidades, factores y hasta cinco acciones."

**Acción:** preset Alto → Evaluar. Mostrar resultado y acciones.

**Voz:** "Si el nivel es Alto, se abre una alerta. El resultado queda en el
historial con fecha, modelo y usuario."

**Nota:** si la zona elegida no produce Alto, usar el preset Alto del simulador
y decir "este es un escenario simulado, no una lectura real".

## 2:00–2:50 · Alertas y notificaciones

**Imagen:** `/alertas`.

**Voz:** "El centro de alertas muestra las zonas en Alto. El operador puede
asignar un responsable, cambiar el estado a **nueva**, **en revisión** o
**cerrada**, y dejar comentarios. Cada cambio queda en el historial de la
alerta."

**Acción:** abrir una alerta, mostrar estados y el botón de evento.

**Imagen:** `/notificaciones`.

**Voz:** "En **Avisos** aparecen los cambios de nivel, por ejemplo de Bajo a
Alto o de Alto a Bajo. Se pueden filtrar los no leídos y abrir la zona
directamente."

## 2:50–3:40 · Prioridad, acciones y reportes

**Imagen:** `/prioridad`.

**Voz:** "**Prioridad** ordena las zonas combinando P(Alto), vegetación,
incendios históricos, pendiente y densidad de población. Solo 51 de 563 zonas
tienen población municipal; las demás muestran 'sin dato'."

**Imagen:** `/acciones`.

**Voz:** "En **Acciones** se registran medidas preventivas con responsable,
prioridad, vencimiento y estado. Se pueden iniciar, completar o cancelar."

**Imagen:** panel de zona → descargar PDF/CSV.

**Voz:** "Cada zona permite descargar un **PDF** con nivel, factores, escenario y
recomendaciones, o un **CSV** para Excel. También existe un consolidado de
zonas para el equipo."

## 3:40–4:20 · Errores frecuentes

**Imagen:** pantalla de error o mapa.

**Voz:** "Si aparece **401**, la sesión expiró o el token no corresponde al user
pool: vuelve a iniciar sesión. Si aparece **403**, tu usuario no está en el grupo
**operadores**; pide acceso o usa la vista pública."

"Si aparece **503** al evaluar, el servicio de IA no está disponible. La API
reintenta y abre un circuit breaker; espera unos segundos y vuelve a intentar.
No se inventa una predicción."

"Si el OCR devuelve **503**, Bedrock no está habilitado o el modelo no está
disponible; puedes escribir el texto de la ficha manualmente."

"Si los datos están viejos, revisa la frescura en **Operaciones**. La ingesta
corre cada 15 minutos con DMC y Open-Meteo de respaldo."

## 4:20–4:40 · Cierre

**Imagen:** mapa general.

**Voz:** "Eso es SIGRIF: mapa, evaluación explicable, alertas y reportes en un
solo flujo. Recuerda que es un prototipo académico y que las decisiones
oficiales siguen siendo de CONAF y SENAPRED. Gracias."

---

## Lista de tomas mínimas

- [ ] Landing y botón Ingresar.
- [ ] Pantalla de Cognito (sin contraseña visible).
- [ ] Mapa con capa Riesgo.
- [ ] Capa Combustible y malla H3.
- [ ] Búsqueda de zona y panel de detalle.
- [ ] Simulador con preset Alto y resultado.
- [ ] Centro de alertas con una alerta.
- [ ] Notificaciones con cambio de nivel.
- [ ] Prioridad y acciones.
- [ ] Descarga de PDF/CSV.
- [ ] Mensaje de error 401/403 o 503 (puede ser captura).

## Errores que no se deben cometer en el video

- Mostrar la contraseña o el archivo `ACCESOS_SISTEMA.txt`.
- Decir que el mapa es "en tiempo real" sin aclarar que la ingesta es cada 15
  minutos.
- Presentar la capa de probabilidad histórica como riesgo operativo.
- Decir que la población está completa.
- Mostrar un 503 y afirmar que "el sistema siempre responde".
