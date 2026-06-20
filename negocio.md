# Agente conversacional de WhatsApp — Reformas Integrales

## Qué hace este MVP

Un asistente virtual que atiende a los clientes que escriben por WhatsApp **las 24 horas**, sin intervención humana, y hace tres cosas:

1. **Califica el lead** — recoge progresivamente el tipo de reforma, la zona, el presupuesto y la urgencia. Si el cliente responde varios datos en un solo mensaje, los captura todos a la vez.
2. **Responde dudas frecuentes** — precios, garantías, zonas de cobertura, formas de pago, licencias — sin cortar el hilo de la conversación.
3. **Agenda una visita** — si el lead es caliente, ofrece slots disponibles y confirma la cita. El asesor recibe la ficha del cliente lista para trabajar.

---

## Por qué importa

| Situación actual | Con el agente |
|---|---|
| El cliente escribe fuera de horario y no recibe respuesta | Atendido al instante, a cualquier hora |
| El comercial pierde tiempo con leads sin presupuesto | Solo llegan leads pre-calificados |
| La agenda se gestiona por WhatsApp manualmente | Las citas se confirman solas |
| No hay registro de qué preguntó cada cliente | Cada conversación queda registrada con todos los datos |

---

## Cómo funciona por dentro

El agente sigue un flujo definido por código — no improvisa. El modelo de lenguaje (IA) solo interviene en dos momentos: para entender qué dice el cliente y para extraer los datos. Todo lo demás — qué preguntar, cuándo ofrecer la cita, cómo puntuar el lead — son reglas explícitas que el negocio puede ajustar.

**Scoring del lead (configurable):**

| Criterio | Puntos |
|---|---|
| Presupuesto entre 5.000 € y 15.000 € | +3 |
| Presupuesto mayor de 15.000 € | +4 |
| Urgencia menor de 1 mes | +2 |
| Tipo de reforma definido | +1 |
| Zona con cobertura | +1 |

- **≥ 5 puntos → lead caliente** — se ofrece cita inmediatamente
- **3-4 puntos → lead tibio** — un asesor hace seguimiento en 48 h
- **< 3 puntos → lead frío** — se registra para retomar más adelante

---

## Ejemplos de conversación

### Ejemplo 1 — Lead caliente, cierra con cita

> **Cliente:** Hola, quiero reformar el baño completo en Madrid, tengo unos 8.000 € de presupuesto
>
> **Bot:** Para orientarnos, ¿cuándo necesitarías empezar los trabajos?
> • Urgente (menos de 1 mes) · Medio plazo (1-3 meses) · Flexible
>
> **Cliente:** Lo necesito urgente, antes de un mes
>
> **Bot:** ¡Genial! Tu consulta encaja perfectamente con nuestros servicios 🌟
> Slots disponibles esta semana:
> 1. Lunes 23 de junio, 10:00 h
> 2. Lunes 23 de junio, 17:00 h
> 3. Martes 24 de junio, 11:00 h
> ¿Cuál te viene mejor?
>
> **Cliente:** El 1
>
> **Bot:** ✅ Cita confirmada: Lunes 23 de junio, 10:00 h — Asesor: Carlos Martínez.
> Te enviaremos un recordatorio el día anterior.

---

### Ejemplo 2 — Pregunta frecuente a mitad de la conversación

> **Cliente:** Quiero pintar el piso entero en Barcelona
>
> **Bot:** Para orientarnos, ¿cuál es tu rango de presupuesto aproximado?
>
> **Cliente:** ¿Hacéis presupuesto gratis?
>
> **Bot:** Sí, el presupuesto es completamente gratuito y sin compromiso. Un técnico visitará el inmueble y te preparará un presupuesto detallado en 24-48 horas.
>
> Volviendo a tu consulta 😊 ¿cuál es tu rango de presupuesto aproximado?
>
> **Cliente:** Unos 2.000 €
>
> **Bot:** ¿Cuándo necesitarías empezar los trabajos? ...

*El bot responde la duda y retoma exactamente donde estaba, sin perder el hilo.*

---

### Ejemplo 3 — Consulta fuera de alcance

> **Cliente:** ¿Me podéis recomendar un buen restaurante en Madrid?
>
> **Bot:** Entiendo tu mensaje, pero nuestro asistente está especializado en reformas del hogar. Si tienes alguna consulta sobre albañilería, pintura o fontanería, estaré encantado de ayudarte 😊

---

## Qué se puede personalizar sin tocar código

| Qué | Dónde |
|---|---|
| Nombre de la empresa | `config/settings.py` |
| Zonas de cobertura | `config/settings.py` |
| Umbrales de scoring | `config/settings.py` |
| Preguntas frecuentes y respuestas | `config/faqs.json` |
| Fechas y asesores disponibles | `config/calendar_slots.json` |

---

## Lo que viene en la versión de producción

- Conexión real con WhatsApp Business API
- Integración con Google Calendar (creación automática del evento)
- Base de datos de leads (CRM o Google Sheets)
- Panel de administración para ver todos los leads en tiempo real
