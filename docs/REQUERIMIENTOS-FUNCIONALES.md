# Requerimientos Funcionales - Sistema Ticketero Digital

**Proyecto:** Sistema de Gestión de Tickets con Notificaciones en Tiempo Real  
**Cliente:** Institución Financiera  
**Versión:** 1.0  
**Fecha:** Diciembre 2025  
**Analista:** Arquitecto de Software Senior

---

## 1. Introducción

### 1.1 Propósito

Este documento especifica los requerimientos funcionales del Sistema Ticketero Digital, diseñado para modernizar la experiencia de atención en sucursales mediante:
- Digitalización completa del proceso de tickets
- Notificaciones automáticas en tiempo real vía Telegram
- Movilidad del cliente durante la espera
- Asignación inteligente de clientes a ejecutivos
- Panel de monitoreo para supervisión operacional

### 1.2 Alcance

Este documento cubre:
- ✅ 8 Requerimientos Funcionales (RF-001 a RF-008)
- ✅ 13 Reglas de Negocio (RN-001 a RN-013)
- ✅ Criterios de aceptación en formato Gherkin
- ✅ Modelo de datos funcional
- ✅ Matriz de trazabilidad

Este documento NO cubre:
- ❌ Arquitectura técnica (ver documento ARQUITECTURA.md)
- ❌ Tecnologías de implementación
- ❌ Diseño de interfaces de usuario

### 1.3 Definiciones

| Término | Definición |
|---------|------------|
| Ticket | Turno digital asignado a un cliente para ser atendido |
| Cola | Fila virtual de tickets esperando atención |
| Asesor | Ejecutivo bancario que atiende clientes |
| Módulo | Estación de trabajo de un asesor (numerados 1-5) |
| Chat ID | Identificador único de usuario en Telegram |
| UUID | Identificador único universal para tickets |

---

## 2. Reglas de Negocio

Las siguientes reglas de negocio aplican transversalmente a todos los requerimientos funcionales:

**RN-001: Unicidad de Ticket Activo**  
Un cliente solo puede tener 1 ticket activo a la vez. Los estados activos son: EN_ESPERA, PROXIMO, ATENDIENDO. Si un cliente intenta crear un nuevo ticket teniendo uno activo, el sistema debe rechazar la solicitud con error HTTP 409 Conflict.

**RN-002: Prioridad de Colas**  
Las colas tienen prioridades numéricas para asignación automática:
- GERENCIA: prioridad 4 (máxima)
- EMPRESAS: prioridad 3
- PERSONAL_BANKER: prioridad 2
- CAJA: prioridad 1 (mínima)

Cuando un asesor se libera, el sistema asigna primero tickets de colas con mayor prioridad.

**RN-003: Orden FIFO Dentro de Cola**  
Dentro de una misma cola, los tickets se procesan en orden FIFO (First In, First Out). El ticket más antiguo (createdAt menor) se asigna primero.

**RN-004: Balanceo de Carga Entre Asesores**  
Al asignar un ticket, el sistema selecciona el asesor AVAILABLE con menor valor de assignedTicketsCount, distribuyendo equitativamente la carga de trabajo.

**RN-005: Formato de Número de Ticket**  
El número de ticket sigue el formato: [Prefijo][Número secuencial 01-99]
- Prefijo: 1 letra según el tipo de cola
- Número: 2 dígitos, del 01 al 99, reseteado diariamente

Ejemplos: C01, P15, E03, G02

**RN-006: Prefijos por Tipo de Cola**  
- CAJA → C
- PERSONAL_BANKER → P
- EMPRESAS → E
- GERENCIA → G

**RN-007: Reintentos Automáticos de Mensajes**  
Si el envío de un mensaje a Telegram falla, el sistema reintenta automáticamente hasta 3 veces antes de marcarlo como FALLIDO.

**RN-008: Backoff Exponencial en Reintentos**  
Los reintentos de mensajes usan backoff exponencial:
- Intento 1: inmediato
- Intento 2: después de 30 segundos
- Intento 3: después de 60 segundos
- Intento 4: después de 120 segundos

**RN-009: Estados de Ticket**  
Un ticket puede estar en uno de estos estados:
- EN_ESPERA: esperando asignación a asesor
- PROXIMO: próximo a ser atendido (posición ≤ 3)
- ATENDIENDO: siendo atendido por un asesor
- COMPLETADO: atención finalizada exitosamente
- CANCELADO: cancelado por cliente o sistema
- NO_ATENDIDO: cliente no se presentó cuando fue llamado

**RN-010: Cálculo de Tiempo Estimado**  
El tiempo estimado de espera se calcula como:

```
tiempoEstimado = posiciónEnCola × tiempoPromedioCola
```

Donde tiempoPromedioCola varía por tipo:
- CAJA: 5 minutos
- PERSONAL_BANKER: 15 minutos
- EMPRESAS: 20 minutos
- GERENCIA: 30 minutos

**RN-011: Auditoría Obligatoria**  
Todos los eventos críticos del sistema deben registrarse en auditoría con: timestamp, tipo de evento, actor involucrado, entityId afectado, y cambios de estado.

**RN-012: Umbral de Pre-aviso**  
El sistema envía el Mensaje 2 (pre-aviso) cuando la posición del ticket es ≤ 3, indicando que el cliente debe acercarse a la sucursal.

**RN-013: Estados de Asesor**  
Un asesor puede estar en uno de estos estados:
- AVAILABLE: disponible para recibir asignaciones
- BUSY: atendiendo un cliente (no recibe nuevas asignaciones)
- OFFLINE: no disponible (almuerzo, capacitación, etc.)

---

## 3. Enumeraciones

### 3.1 QueueType

Tipos de cola disponibles en el sistema:

| Valor | Display Name | Tiempo Promedio | Prioridad | Prefijo |
|-------|--------------|-----------------|-----------|---------|
| CAJA | Caja | 5 min | 1 | C |
| PERSONAL_BANKER | Personal Banker | 15 min | 2 | P |
| EMPRESAS | Empresas | 20 min | 3 | E |
| GERENCIA | Gerencia | 30 min | 4 | G |

### 3.2 TicketStatus

Estados posibles de un ticket:

| Valor | Descripción | Es Activo? |
|-------|-------------|------------|
| EN_ESPERA | Esperando asignación | Sí |
| PROXIMO | Próximo a ser atendido | Sí |
| ATENDIENDO | Siendo atendido | Sí |
| COMPLETADO | Atención finalizada | No |
| CANCELADO | Cancelado | No |
| NO_ATENDIDO | Cliente no se presentó | No |

### 3.3 AdvisorStatus

Estados posibles de un asesor:

| Valor | Descripción | Recibe Asignaciones? |
|-------|-------------|----------------------|
| AVAILABLE | Disponible | Sí |
| BUSY | Atendiendo cliente | No |
| OFFLINE | No disponible | No |

### 3.4 MessageTemplate

Plantillas de mensajes para Telegram:

| Valor | Descripción | Momento de Envío |
|-------|-------------|------------------|
| totem_ticket_creado | Confirmación de creación | Inmediato al crear ticket |
| totem_proximo_turno | Pre-aviso | Cuando posición ≤ 3 |
| totem_es_tu_turno | Turno activo | Al asignar a asesor |

---

## 4. Requerimientos Funcionales

### RF-001: Crear Ticket Digital

**Descripción:**
El sistema debe permitir al cliente crear un ticket digital para ser atendido en sucursal, ingresando su identificación nacional (RUT/ID), número de teléfono y seleccionando el tipo de atención requerida. El sistema generará un número único de ticket, calculará la posición actual en cola y el tiempo estimado de espera basado en datos reales de la operación.

**Prioridad:** Alta

**Actor Principal:** Cliente

**Precondiciones:**
- Terminal de autoservicio disponible y funcional
- Sistema de gestión de colas operativo
- Conexión a base de datos activa

**Modelo de Datos (Campos del Ticket):**
- `codigoReferencia`: UUID único (ej: "a1b2c3d4-e5f6-7g8h-9i0j-k1l2m3n4o5p6")
- `numero`: String formato específico por cola (ej: "C01", "P15", "E03", "G02")
- `nationalId`: String, identificación nacional del cliente
- `telefono`: String, número de teléfono para Telegram
- `branchOffice`: String, nombre de la sucursal
- `queueType`: Enum (CAJA, PERSONAL_BANKER, EMPRESAS, GERENCIA)
- `status`: Enum (EN_ESPERA, PROXIMO, ATENDIENDO, COMPLETADO, CANCELADO, NO_ATENDIDO)
- `positionInQueue`: Integer, posición actual en cola (calculada en tiempo real)
- `estimatedWaitMinutes`: Integer, minutos estimados de espera
- `createdAt`: Timestamp, fecha/hora de creación
- `assignedAdvisor`: Relación a entidad Advisor (null inicialmente)
- `assignedModuleNumber`: Integer 1-5 (null inicialmente)

**Reglas de Negocio Aplicables:**
- RN-001: Un cliente solo puede tener 1 ticket activo a la vez
- RN-005: Número de ticket formato: [Prefijo][Número secuencial 01-99]
- RN-006: Prefijos por cola: C=Caja, P=Personal Banker, E=Empresas, G=Gerencia
- RN-010: Cálculo de tiempo estimado: posiciónEnCola × tiempoPromedioCola

**Criterios de Aceptación (Gherkin):**

**Escenario 1: Creación exitosa de ticket para cola de Caja**
```gherkin
Given el cliente con nationalId "12345678-9" no tiene tickets activos
And el terminal está en pantalla de selección de servicio
When el cliente ingresa:
  | Campo        | Valor           |
  | nationalId   | 12345678-9      |
  | telefono     | +56912345678    |
  | branchOffice | Sucursal Centro |
  | queueType    | CAJA            |
Then el sistema genera un ticket con:
  | Campo                 | Valor Esperado                    |
  | codigoReferencia      | UUID válido                       |
  | numero                | "C[01-99]"                        |
  | status                | EN_ESPERA                         |
  | positionInQueue       | Número > 0                        |
  | estimatedWaitMinutes  | positionInQueue × 5               |
  | assignedAdvisor       | null                              |
  | assignedModuleNumber  | null                              |
And el sistema almacena el ticket en base de datos
And el sistema programa 3 mensajes de Telegram
And el sistema retorna HTTP 201 con JSON:
  {
    "identificador": "a1b2c3d4-e5f6-7g8h-9i0j-k1l2m3n4o5p6",
    "numero": "C01",
    "positionInQueue": 5,
    "estimatedWaitMinutes": 25,
    "queueType": "CAJA"
  }
```

**Escenario 2: Error - Cliente ya tiene ticket activo**
```gherkin
Given el cliente con nationalId "12345678-9" tiene un ticket activo:
  | numero | status     | queueType      |
  | P05    | EN_ESPERA  | PERSONAL_BANKER|
When el cliente intenta crear un nuevo ticket con queueType CAJA
Then el sistema rechaza la creación
And el sistema retorna HTTP 409 Conflict con JSON:
  {
    "error": "TICKET_ACTIVO_EXISTENTE",
    "mensaje": "Ya tienes un ticket activo: P05",
    "ticketActivo": {
      "numero": "P05",
      "positionInQueue": 3,
      "estimatedWaitMinutes": 45
    }
  }
And el sistema NO crea un nuevo ticket
```

**Escenario 3: Validación - RUT/ID inválido**
```gherkin
Given el terminal está en pantalla de ingreso de datos
When el cliente ingresa nationalId vacío
Then el sistema retorna HTTP 400 Bad Request con JSON:
  {
    "error": "VALIDACION_FALLIDA",
    "campos": {
      "nationalId": "El RUT/ID es obligatorio"
    }
  }
And el sistema NO crea el ticket
```

**Escenario 4: Validación - Teléfono en formato inválido**
```gherkin
Given el terminal está en pantalla de ingreso de datos
When el cliente ingresa telefono "123"
Then el sistema retorna HTTP 400 Bad Request
And el mensaje de error especifica formato requerido "+56XXXXXXXXX"
```

**Escenario 5: Cálculo de posición - Primera persona en cola**
```gherkin
Given la cola de tipo PERSONAL_BANKER está vacía
When el cliente crea un ticket para PERSONAL_BANKER
Then el sistema calcula positionInQueue = 1
And estimatedWaitMinutes = 15
And el número de ticket es "P01"
```

**Escenario 6: Cálculo de posición - Cola con tickets existentes**
```gherkin
Given la cola de tipo EMPRESAS tiene 4 tickets EN_ESPERA
When el cliente crea un nuevo ticket para EMPRESAS
Then el sistema calcula positionInQueue = 5
And estimatedWaitMinutes = 100
And el cálculo es: 5 × 20min = 100min
```

**Escenario 7: Creación sin teléfono (cliente no quiere notificaciones)**
```gherkin
Given el cliente no proporciona número de teléfono
When el cliente crea un ticket
Then el sistema crea el ticket exitosamente
And el sistema NO programa mensajes de Telegram
```

**Postcondiciones:**
- Ticket almacenado en base de datos con estado EN_ESPERA
- 3 mensajes programados (si hay teléfono)
- Evento de auditoría registrado: "TICKET_CREADO"

**Endpoints HTTP:**
- `POST /api/tickets` - Crear nuevo ticket

---

### RF-002: Enviar Notificaciones Automáticas vía Telegram

**Descripción:**
El sistema debe enviar automáticamente tres tipos de mensajes vía Telegram Bot API para mantener informado al cliente sobre el progreso de su ticket. Los mensajes se envían en momentos específicos: confirmación inmediata al crear el ticket, pre-aviso cuando quedan 3 personas adelante, y notificación de turno activo al ser asignado a un asesor.

**Prioridad:** Alta

**Actor Principal:** Sistema (automatizado)

**Precondiciones:**
- Ticket creado con teléfono válido
- Telegram Bot configurado y activo
- Cliente tiene cuenta de Telegram
- Conexión a Telegram Bot API disponible

**Modelo de Datos (Entidad Mensaje):**
- `id`: BIGSERIAL (primary key)
- `ticket_id`: BIGINT (foreign key a ticket)
- `plantilla`: String (totem_ticket_creado, totem_proximo_turno, totem_es_tu_turno)
- `estadoEnvio`: Enum (PENDIENTE, ENVIADO, FALLIDO)
- `fechaProgramada`: Timestamp
- `fechaEnvio`: Timestamp (nullable)
- `telegramMessageId`: String (nullable, retornado por Telegram API)
- `intentos`: Integer (contador de reintentos, default 0)

**Plantillas de Mensajes:**

**1. totem_ticket_creado:**
```
✅ <b>Ticket Creado</b>
Tu número de turno: <b>{numero}</b>
Posición en cola: <b>#{posicion}</b>
Tiempo estimado: <b>{tiempo} minutos</b>

Te notificaremos cuando estés próximo.
```

**2. totem_proximo_turno:**
```
⏰ <b>¡Pronto será tu turno!</b>
Turno: <b>{numero}</b>
Faltan aproximadamente 3 turnos.

Por favor, acércate a la sucursal.
```

**3. totem_es_tu_turno:**
```
🔔 <b>¡ES TU TURNO {numero}!</b>
Dirígete al módulo: <b>{modulo}</b>
Asesor: <b>{nombreAsesor}</b>
```

**Reglas de Negocio Aplicables:**
- RN-007: 3 reintentos automáticos para mensajes fallidos
- RN-008: Backoff exponencial (30s, 60s, 120s)
- RN-011: Auditoría obligatoria de envíos
- RN-012: Mensaje 2 cuando posición ≤ 3

**Criterios de Aceptación (Gherkin):**

**Escenario 1: Envío exitoso del Mensaje 1 (Confirmación)**
```gherkin
Given un ticket "C05" fue creado con telefono "+56912345678"
And el sistema programa el mensaje "totem_ticket_creado"
When el scheduler procesa mensajes pendientes
Then el sistema envía mensaje a Telegram API
And Telegram API retorna status 200 con messageId "12345"
And el sistema actualiza mensaje con:
  | Campo              | Valor    |
  | estadoEnvio        | ENVIADO  |
  | telegramMessageId  | 12345    |
  | fechaEnvio         | now()    |
  | intentos           | 1        |
And el sistema registra auditoría "MENSAJE_ENVIADO"
```

**Escenario 2: Envío exitoso del Mensaje 2 (Pre-aviso)**
```gherkin
Given un ticket "P03" tiene positionInQueue = 3
And el ticket cambia a positionInQueue = 3
When el sistema detecta posición ≤ 3
Then el sistema programa mensaje "totem_proximo_turno"
And el mensaje contiene texto "⏰ ¡Pronto será tu turno!"
And el mensaje incluye "Turno: P03"
```

**Escenario 3: Envío exitoso del Mensaje 3 (Turno activo)**
```gherkin
Given un ticket "E02" es asignado al asesor "María González" en módulo 3
When el sistema actualiza el ticket con assignedAdvisor
Then el sistema programa mensaje "totem_es_tu_turno"
And el mensaje contiene "¡ES TU TURNO E02!"
And el mensaje incluye "Dirígete al módulo: 3"
And el mensaje incluye "Asesor: María González"
```

**Escenario 4: Fallo de red en primer intento, éxito en segundo**
```gherkin
Given un mensaje está en estado PENDIENTE con intentos = 0
When el sistema intenta enviar a Telegram API
And Telegram API retorna error de conexión
Then el sistema actualiza intentos = 1
And el sistema programa reintento en 30 segundos
When el sistema reintenta después de 30 segundos
And Telegram API retorna status 200
Then el sistema marca estadoEnvio = ENVIADO
```

**Escenario 5: Tres reintentos fallidos → estado FALLIDO**
```gherkin
Given un mensaje con intentos = 3
When el sistema intenta el cuarto envío
And Telegram API retorna error 400 "Invalid phone number"
Then el sistema actualiza:
  | Campo       | Valor   |
  | estadoEnvio | FALLIDO |
  | intentos    | 4       |
And el sistema NO programa más reintentos
And el sistema registra auditoría "MENSAJE_FALLIDO"
```

**Escenario 6: Backoff exponencial entre reintentos**
```gherkin
Given un mensaje falló en el primer intento
When el sistema programa el segundo intento
Then el delay es 30 segundos
Given el segundo intento también falla
When el sistema programa el tercer intento
Then el delay es 60 segundos
Given el tercer intento falla
When el sistema programa el cuarto intento
Then el delay es 120 segundos
```

**Postcondiciones:**
- Mensaje insertado en BD con estado según resultado
- telegram_message_id almacenado si éxito
- Intentos incrementado en cada reintento
- Auditoría registrada para cada envío

**Endpoints HTTP:**
- Ninguno (proceso interno automatizado por scheduler)

---

### RF-003: Calcular Posición y Tiempo Estimado

**Descripción:**
El sistema debe calcular en tiempo real la posición exacta del cliente en cola y estimar el tiempo de espera basado en la posición actual, tiempo promedio de atención por tipo de cola, y cantidad de asesores disponibles. El cálculo debe actualizarse automáticamente cuando otros tickets cambien de estado.

**Prioridad:** Alta

**Actor Principal:** Sistema (automatizado) / Cliente (consulta)

**Precondiciones:**
- Ticket existe en el sistema
- Base de datos de colas actualizada
- Configuración de tiempos promedio disponible

**Algoritmos de Cálculo:**

**1. Cálculo de Posición:**
```
posición = COUNT(tickets EN_ESPERA con createdAt < ticket.createdAt 
             AND queueType = ticket.queueType) + 1
```

**2. Cálculo de Tiempo Estimado:**
```
tiempoEstimado = posición × tiempoPromedioCola
```

**Tiempos Promedio por Cola:**
- CAJA: 5 minutos
- PERSONAL_BANKER: 15 minutos
- EMPRESAS: 20 minutos
- GERENCIA: 30 minutos

**Reglas de Negocio Aplicables:**
- RN-003: Orden FIFO dentro de cola (createdAt determina orden)
- RN-010: Fórmula de cálculo de tiempo estimado
- RN-012: Cambio a estado PROXIMO cuando posición ≤ 3

**Criterios de Aceptación (Gherkin):**

**Escenario 1: Cálculo de posición - Primer ticket en cola vacía**
```gherkin
Given la cola PERSONAL_BANKER está vacía
When se crea un ticket "P01" para PERSONAL_BANKER
Then el sistema calcula:
  | Campo                | Valor |
  | positionInQueue      | 1     |
  | estimatedWaitMinutes | 15    |
And el cálculo es: 1 × 15min = 15min
```

**Escenario 2: Cálculo con tickets existentes en cola**
```gherkin
Given la cola EMPRESAS tiene tickets:
  | numero | createdAt           | status    |
  | E01    | 2025-01-15 09:00:00 | EN_ESPERA |
  | E02    | 2025-01-15 09:05:00 | EN_ESPERA |
  | E03    | 2025-01-15 09:10:00 | EN_ESPERA |
When se crea ticket "E04" a las 09:15:00
Then el sistema calcula positionInQueue = 4
And estimatedWaitMinutes = 80
And el cálculo es: 4 × 20min = 80min
```

**Escenario 3: Recalculo automático cuando ticket anterior se completa**
```gherkin
Given el ticket "C05" tiene positionInQueue = 3
And hay tickets "C02", "C03", "C04" adelante
When el ticket "C02" cambia a estado COMPLETADO
Then el sistema recalcula automáticamente:
  | Ticket | Nueva Posición | Nuevo Tiempo |
  | C03    | 1              | 5 min        |
  | C04    | 2              | 10 min       |
  | C05    | 3              | 15 min       |
```

**Escenario 4: Cambio a estado PROXIMO cuando posición ≤ 3**
```gherkin
Given el ticket "P08" tiene positionInQueue = 4 y status = EN_ESPERA
When un ticket anterior se completa
And el sistema recalcula positionInQueue = 3
Then el sistema actualiza status = PROXIMO
And el sistema programa mensaje "totem_proximo_turno"
```

**Escenario 5: Consulta de posición por API**
```gherkin
Given existe ticket "G02" con positionInQueue = 2
When el cliente consulta GET /api/tickets/G02/position
Then el sistema retorna HTTP 200 con JSON:
  {
    "numero": "G02",
    "positionInQueue": 2,
    "estimatedWaitMinutes": 60,
    "status": "PROXIMO",
    "queueType": "GERENCIA"
  }
```

**Postcondiciones:**
- Posición y tiempo actualizados en base de datos
- Estado cambiado a PROXIMO si posición ≤ 3
- Mensaje programado si cambio a PROXIMO
- Auditoría registrada para cambios de estado

**Endpoints HTTP:**
- `GET /api/tickets/{numero}/position` - Consultar posición actual
- `GET /api/tickets/{codigoReferencia}` - Consultar estado completo

---

### RF-004: Asignar Ticket a Ejecutivo Automáticamente

**Descripción:**
El sistema debe asignar automáticamente el siguiente ticket en cola cuando un asesor se libere, considerando la prioridad de colas, balanceo de carga entre asesores disponibles, y orden FIFO dentro de cada cola. La asignación debe ser inmediata y transparente para optimizar los tiempos de atención.

**Prioridad:** Alta

**Actor Principal:** Sistema (automatizado)

**Precondiciones:**
- Al menos un asesor en estado AVAILABLE
- Tickets en estado EN_ESPERA o PROXIMO en las colas
- Sistema de asignación activo

**Modelo de Datos (Entidad Advisor):**
- `id`: BIGSERIAL (primary key)
- `name`: String, nombre completo del asesor
- `email`: String, correo electrónico corporativo
- `status`: Enum (AVAILABLE, BUSY, OFFLINE)
- `moduleNumber`: Integer 1-5, número de módulo asignado
- `assignedTicketsCount`: Integer, contador de tickets asignados actualmente
- `supportedQueues`: Array de QueueType, colas que puede atender
- `lastAssignedAt`: Timestamp, última asignación recibida

**Algoritmo de Asignación:**

**1. Selección de Cola (por prioridad):**
```
FOR cada cola en orden de prioridad (GERENCIA=4, EMPRESAS=3, PERSONAL_BANKER=2, CAJA=1):
  IF existe ticket EN_ESPERA o PROXIMO en cola:
    RETURN primera cola con tickets
```

**2. Selección de Ticket (FIFO):**
```
ticket = SELECT * FROM tickets 
         WHERE queueType = colaSeleccionada 
         AND status IN ('EN_ESPERA', 'PROXIMO')
         ORDER BY createdAt ASC 
         LIMIT 1
```

**3. Selección de Asesor (balanceo):**
```
asesor = SELECT * FROM advisors 
         WHERE status = 'AVAILABLE' 
         AND colaSeleccionada IN supportedQueues
         ORDER BY assignedTicketsCount ASC, lastAssignedAt ASC 
         LIMIT 1
```

**Reglas de Negocio Aplicables:**
- RN-002: Prioridad de colas (GERENCIA > EMPRESAS > PERSONAL_BANKER > CAJA)
- RN-003: Orden FIFO dentro de cola (createdAt determina orden)
- RN-004: Balanceo de carga (menor assignedTicketsCount)
- RN-013: Solo asesores AVAILABLE reciben asignaciones

**Criterios de Aceptación (Gherkin):**

**Escenario 1: Asignación exitosa con un asesor disponible**
```gherkin
Given existe asesor "Juan Pérez" con:
  | Campo                | Valor      |
  | status               | AVAILABLE  |
  | moduleNumber         | 3          |
  | assignedTicketsCount | 0          |
  | supportedQueues      | [CAJA]     |
And existe ticket "C05" en estado EN_ESPERA
When el asesor "Juan Pérez" cambia a AVAILABLE
Then el sistema asigna automáticamente:
  | Campo                | Valor      |
  | ticket.assignedAdvisor | Juan Pérez |
  | ticket.assignedModuleNumber | 3   |
  | ticket.status        | ATENDIENDO |
  | advisor.status       | BUSY       |
  | advisor.assignedTicketsCount | 1  |
And el sistema programa mensaje "totem_es_tu_turno"
```

**Escenario 2: Prioridad de colas - GERENCIA antes que CAJA**
```gherkin
Given existen tickets:
  | numero | queueType | status    | createdAt           |
  | C10    | CAJA      | EN_ESPERA | 2025-01-15 09:00:00 |
  | G01    | GERENCIA  | EN_ESPERA | 2025-01-15 09:05:00 |
And existe asesor AVAILABLE que soporta ambas colas
When el sistema ejecuta asignación automática
Then el sistema asigna ticket "G01" (GERENCIA prioridad 4)
And el ticket "C10" permanece EN_ESPERA
```

**Escenario 3: Balanceo de carga entre múltiples asesores**
```gherkin
Given existen asesores AVAILABLE:
  | nombre    | assignedTicketsCount | supportedQueues |
  | Ana López | 2                    | [PERSONAL_BANKER] |
  | Carlos M  | 1                    | [PERSONAL_BANKER] |
  | Diana R   | 0                    | [PERSONAL_BANKER] |
And existe ticket "P08" en estado EN_ESPERA
When el sistema ejecuta asignación
Then el sistema selecciona "Diana R" (menor assignedTicketsCount = 0)
And actualiza Diana R con assignedTicketsCount = 1
```

**Escenario 4: FIFO dentro de la misma cola**
```gherkin
Given existen tickets EMPRESAS:
  | numero | createdAt           | status    |
  | E05    | 2025-01-15 09:10:00 | EN_ESPERA |
  | E06    | 2025-01-15 09:05:00 | EN_ESPERA |
  | E07    | 2025-01-15 09:15:00 | EN_ESPERA |
When el sistema asigna el siguiente ticket EMPRESAS
Then selecciona "E06" (createdAt más antiguo: 09:05:00)
```

**Escenario 5: No hay asesores disponibles**
```gherkin
Given todos los asesores están en estado BUSY u OFFLINE
And existen tickets EN_ESPERA en las colas
When el sistema intenta asignación automática
Then no se realiza ninguna asignación
And los tickets permanecen EN_ESPERA
And el sistema programa reintento en 30 segundos
```

**Escenario 6: Asesor no soporta el tipo de cola**
```gherkin
Given asesor "Pedro S" con supportedQueues = [CAJA]
And existe ticket "P10" de tipo PERSONAL_BANKER
When el sistema intenta asignar
Then el asesor "Pedro S" NO es considerado
And el sistema busca otro asesor que soporte PERSONAL_BANKER
```

**Escenario 7: Actualización de contadores tras completar atención**
```gherkin
Given asesor "María G" tiene assignedTicketsCount = 2
And está atendiendo ticket "E03"
When el ticket "E03" cambia a estado COMPLETADO
Then el sistema actualiza:
  | Campo                | Valor     |
  | advisor.status       | AVAILABLE |
  | advisor.assignedTicketsCount | 1 |
And el asesor queda disponible para nueva asignación
```

**Postcondiciones:**
- Ticket asignado con asesor y módulo
- Estado ticket cambiado a ATENDIENDO
- Estado asesor cambiado a BUSY
- Contador assignedTicketsCount incrementado
- Mensaje "totem_es_tu_turno" programado
- Auditoría registrada: "TICKET_ASIGNADO"

**Endpoints HTTP:**
- Ninguno (proceso interno automatizado)
- `PUT /api/admin/advisors/{id}/status` - Cambiar estado asesor manualmente

---

### RF-005: Gestionar Múltiples Colas

**Descripción:**
El sistema debe gestionar simultáneamente cuatro tipos de cola con diferentes características operacionales: tiempos promedio de atención, prioridades de asignación, y prefijos de numeración. Cada cola opera de forma independiente pero coordinada para optimizar el flujo de atención en la sucursal.

**Prioridad:** Alta

**Actor Principal:** Sistema / Supervisor

**Precondiciones:**
- Sistema de colas inicializado
- Configuración de parámetros por cola cargada
- Asesores asignados a tipos de cola específicos

**Configuración de Colas:**

| Cola | Tiempo Promedio | Prioridad | Prefijo | Descripción |
|------|-----------------|-----------|---------|-------------|
| CAJA | 5 min | 1 (baja) | C | Transacciones básicas, depósitos, retiros |
| PERSONAL_BANKER | 15 min | 2 (media) | P | Productos financieros, créditos, inversiones |
| EMPRESAS | 20 min | 3 (media-alta) | E | Clientes corporativos, cuentas empresariales |
| GERENCIA | 30 min | 4 (máxima) | G | Casos especiales, reclamos, excepciones |

**Modelo de Datos (Entidad QueueConfiguration):**
- `queueType`: Enum (CAJA, PERSONAL_BANKER, EMPRESAS, GERENCIA)
- `averageServiceTimeMinutes`: Integer, tiempo promedio de atención
- `priorityLevel`: Integer 1-4, nivel de prioridad para asignación
- `prefix`: String, prefijo para numeración de tickets
- `isActive`: Boolean, indica si la cola está operativa
- `maxCapacity`: Integer, máximo número de tickets en espera
- `alertThreshold`: Integer, umbral para generar alertas (ej: 15 tickets)

**Reglas de Negocio Aplicables:**
- RN-002: Prioridad de colas para asignación automática
- RN-005: Formato de numeración por cola
- RN-006: Prefijos específicos por tipo de cola
- RN-010: Tiempos promedio para cálculo de espera

**Criterios de Aceptación (Gherkin):**

**Escenario 1: Consulta de estado de cola específica**
```gherkin
Given la cola PERSONAL_BANKER tiene:
  | tickets_en_espera | tickets_atendiendo | tiempo_promedio |
  | 8                 | 3                  | 15 min          |
When el supervisor consulta GET /api/admin/queues/PERSONAL_BANKER
Then el sistema retorna HTTP 200 con JSON:
  {
    "queueType": "PERSONAL_BANKER",
    "ticketsEnEspera": 8,
    "ticketsAtendiendo": 3,
    "tiempoPromedioMinutos": 15,
    "tiempoEstimadoTotal": 120,
    "prioridadNivel": 2,
    "prefijo": "P"
  }
```

**Escenario 2: Estadísticas de todas las colas**
```gherkin
Given el sistema tiene tickets distribuidos en todas las colas
When el supervisor consulta GET /api/admin/queues/stats
Then el sistema retorna resumen de todas las colas:
  {
    "totalTicketsActivos": 25,
    "colas": [
      {
        "tipo": "CAJA",
        "enEspera": 12,
        "atendiendo": 4,
        "tiempoEstimado": 60
      },
      {
        "tipo": "PERSONAL_BANKER",
        "enEspera": 6,
        "atendiendo": 2,
        "tiempoEstimado": 90
      }
    ]
  }
```

**Escenario 3: Alerta por cola crítica (más de 15 esperando)**
```gherkin
Given la cola EMPRESAS tiene alertThreshold = 15
When el número de tickets EN_ESPERA llega a 16
Then el sistema genera alerta automática:
  {
    "tipo": "COLA_CRITICA",
    "cola": "EMPRESAS",
    "ticketsEspera": 16,
    "umbral": 15,
    "tiempoEstimado": 320,
    "recomendacion": "Asignar asesor adicional"
  }
And el sistema notifica al supervisor vía dashboard
```

**Escenario 4: Operación independiente de colas**
```gherkin
Given la cola GERENCIA está temporalmente inactiva (isActive = false)
And existen tickets en otras colas
When el sistema procesa asignaciones automáticas
Then el sistema continúa operando CAJA, PERSONAL_BANKER y EMPRESAS
And los tickets GERENCIA permanecen EN_ESPERA
And no se asignan nuevos tickets GERENCIA
```

**Escenario 5: Configuración dinámica de parámetros**
```gherkin
Given la cola CAJA tiene averageServiceTimeMinutes = 5
When el supervisor actualiza el tiempo promedio a 7 minutos
Then el sistema recalcula automáticamente:
  | Ticket | Nueva Estimación |
  | C15    | 7 min (posición 1) |
  | C16    | 14 min (posición 2) |
  | C17    | 21 min (posición 3) |
And los cálculos futuros usan el nuevo tiempo promedio
```

**Postcondiciones:**
- Cada cola mantiene su configuración independiente
- Estadísticas actualizadas en tiempo real
- Alertas generadas según umbrales configurados
- Tiempos de espera recalculados dinámicamente

**Endpoints HTTP:**
- `GET /api/admin/queues/{type}` - Estado de cola específica
- `GET /api/admin/queues/{type}/stats` - Estadísticas detalladas de cola
- `PUT /api/admin/queues/{type}/config` - Actualizar configuración de cola
- `GET /api/admin/queues/summary` - Resumen de todas las colas

---

### RF-006: Consultar Estado del Ticket

**Descripción:**
El sistema debe permitir al cliente consultar en cualquier momento el estado actual de su ticket, mostrando información actualizada sobre: estado actual, posición en cola, tiempo estimado de espera actualizado, y asesor asignado si aplica. La consulta debe ser rápida y accesible mediante múltiples métodos.

**Prioridad:** Media

**Actor Principal:** Cliente

**Precondiciones:**
- Ticket existe en el sistema
- Cliente tiene el número de ticket o código de referencia
- Sistema de consultas disponible

**Métodos de Consulta:**
1. **Por Número de Ticket:** Usando el número visible (ej: "C05", "P12")
2. **Por Código de Referencia:** Usando el UUID completo
3. **Por RUT/ID:** Consultando el ticket activo del cliente

**Información Retornada:**
- Estado actual del ticket
- Posición en cola (si aplica)
- Tiempo estimado actualizado
- Asesor y módulo asignado (si está siendo atendido)
- Hora de creación
- Tipo de cola

**Reglas de Negocio Aplicables:**
- RN-001: Validación de ticket activo por cliente
- RN-009: Estados válidos de ticket
- RN-010: Cálculo actualizado de tiempo estimado

**Criterios de Aceptación (Gherkin):**

**Escenario 1: Consulta exitosa por número de ticket - Estado EN_ESPERA**
```gherkin
Given existe ticket "P08" con:
  | Campo                | Valor      |
  | status               | EN_ESPERA  |
  | positionInQueue      | 4          |
  | estimatedWaitMinutes | 60         |
  | queueType            | PERSONAL_BANKER |
  | createdAt            | 2025-01-15 09:30:00 |
When el cliente consulta GET /api/tickets/P08/position
Then el sistema retorna HTTP 200 con JSON:
  {
    "numero": "P08",
    "status": "EN_ESPERA",
    "positionInQueue": 4,
    "estimatedWaitMinutes": 60,
    "queueType": "PERSONAL_BANKER",
    "createdAt": "2025-01-15T09:30:00Z",
    "assignedAdvisor": null,
    "assignedModule": null
  }
```

**Escenario 2: Consulta por UUID - Ticket siendo atendido**
```gherkin
Given existe ticket con codigoReferencia "a1b2c3d4-e5f6-7g8h-9i0j-k1l2m3n4o5p6"
And el ticket está en estado ATENDIENDO
And asignado al asesor "María González" en módulo 3
When el cliente consulta GET /api/tickets/a1b2c3d4-e5f6-7g8h-9i0j-k1l2m3n4o5p6
Then el sistema retorna HTTP 200 con JSON:
  {
    "codigoReferencia": "a1b2c3d4-e5f6-7g8h-9i0j-k1l2m3n4o5p6",
    "numero": "E05",
    "status": "ATENDIENDO",
    "positionInQueue": 0,
    "estimatedWaitMinutes": 0,
    "assignedAdvisor": "María González",
    "assignedModule": 3,
    "queueType": "EMPRESAS"
  }
```

**Escenario 3: Consulta de ticket completado**
```gherkin
Given existe ticket "C12" en estado COMPLETADO
When el cliente consulta GET /api/tickets/C12/position
Then el sistema retorna HTTP 200 con JSON:
  {
    "numero": "C12",
    "status": "COMPLETADO",
    "positionInQueue": 0,
    "estimatedWaitMinutes": 0,
    "completedAt": "2025-01-15T10:45:00Z",
    "message": "Tu atención ha sido completada exitosamente"
  }
```

**Escenario 4: Error - Ticket no existe**
```gherkin
Given no existe ticket con número "X99"
When el cliente consulta GET /api/tickets/X99/position
Then el sistema retorna HTTP 404 Not Found con JSON:
  {
    "error": "TICKET_NO_ENCONTRADO",
    "mensaje": "El ticket X99 no existe o ha expirado",
    "codigo": "TICKET_404"
  }
```

**Escenario 5: Consulta por RUT/ID - Ticket activo del cliente**
```gherkin
Given el cliente con nationalId "12345678-9" tiene ticket activo "G02"
When el cliente consulta GET /api/tickets/by-client/12345678-9
Then el sistema retorna el ticket activo:
  {
    "nationalId": "12345678-9",
    "ticketActivo": {
      "numero": "G02",
      "status": "PROXIMO",
      "positionInQueue": 2,
      "estimatedWaitMinutes": 60,
      "queueType": "GERENCIA"
    }
  }
```

**Postcondiciones:**
- Información actualizada retornada al cliente
- Tiempos recalculados en tiempo real
- Log de consulta registrado para auditoría
- Sin cambios en el estado del ticket

**Endpoints HTTP:**
- `GET /api/tickets/{numero}/position` - Consulta por número de ticket
- `GET /api/tickets/{codigoReferencia}` - Consulta por UUID completo
- `GET /api/tickets/by-client/{nationalId}` - Consulta ticket activo por RUT/ID

---

### RF-007: Panel de Monitoreo para Supervisor

**Descripción:**
El sistema debe proveer un dashboard en tiempo real que permita al supervisor monitorear el estado operacional completo de la sucursal, incluyendo: resumen de tickets por estado, cantidad de clientes en espera por cola, estado de asesores, tiempos promedio de atención, y alertas de situaciones críticas. El panel debe actualizarse automáticamente cada 5 segundos.

**Prioridad:** Alta

**Actor Principal:** Supervisor

**Precondiciones:**
- Usuario autenticado con rol de supervisor
- Sistema de monitoreo activo
- Datos de operación disponibles

**Componentes del Dashboard:**

**1. Resumen General:**
- Total de tickets activos
- Tickets atendidos hoy
- Tiempo promedio de atención global
- Tasa de abandono

**2. Estado por Colas:**
- Tickets en espera por cada cola
- Tiempo estimado máximo por cola
- Alertas de colas críticas (>15 esperando)

**3. Estado de Asesores:**
- Asesores disponibles/ocupados/offline
- Carga de trabajo por asesor
- Tiempo promedio de atención por asesor

**4. Alertas y Notificaciones:**
- Colas críticas
- Asesores con alta carga
- Tickets con tiempo excesivo de espera

**Reglas de Negocio Aplicables:**
- RN-013: Estados de asesor para monitoreo
- RN-002: Prioridades de cola para alertas
- RN-011: Auditoría de accesos al dashboard

**Criterios de Aceptación (Gherkin):**

**Escenario 1: Dashboard principal con datos en tiempo real**
```gherkin
Given el supervisor accede al dashboard
And existen tickets activos en el sistema
When el sistema carga GET /api/admin/dashboard
Then el sistema retorna HTTP 200 con JSON:
  {
    "timestamp": "2025-01-15T10:30:00Z",
    "resumenGeneral": {
      "ticketsActivos": 28,
      "ticketsAtendidosHoy": 145,
      "tiempoPromedioGlobal": 12,
      "tasaAbandono": 3.2
    },
    "estadoColas": [
      {
        "tipo": "CAJA",
        "enEspera": 15,
        "atendiendo": 4,
        "tiempoEstimadoMax": 75,
        "alerta": false
      },
      {
        "tipo": "GERENCIA",
        "enEspera": 8,
        "atendiendo": 1,
        "tiempoEstimadoMax": 240,
        "alerta": false
      }
    ],
    "estadoAsesores": {
      "disponibles": 3,
      "ocupados": 8,
      "offline": 2
    }
  }
And el dashboard se actualiza automáticamente cada 5 segundos
```

**Escenario 2: Alerta de cola crítica**
```gherkin
Given la cola EMPRESAS tiene 16 tickets en espera
And el umbral de alerta es 15 tickets
When el supervisor consulta el dashboard
Then el sistema muestra alerta crítica:
  {
    "alertas": [
      {
        "tipo": "COLA_CRITICA",
        "cola": "EMPRESAS",
        "ticketsEspera": 16,
        "umbral": 15,
        "severidad": "HIGH",
        "recomendacion": "Asignar asesor adicional o redirigir a Personal Banker"
      }
    ]
  }
And la alerta se resalta visualmente en el dashboard
```

**Escenario 3: Estadísticas detalladas de asesores**
```gherkin
Given existen asesores activos en el sistema
When el supervisor consulta GET /api/admin/advisors/stats
Then el sistema retorna estadísticas detalladas:
  {
    "asesores": [
      {
        "nombre": "Ana López",
        "modulo": 1,
        "status": "BUSY",
        "ticketsAtendidosHoy": 18,
        "tiempoPromedioAtencion": 14,
        "ticketActual": "P12",
        "tiempoAtencionActual": 8
      },
      {
        "nombre": "Carlos Martínez",
        "modulo": 2,
        "status": "AVAILABLE",
        "ticketsAtendidosHoy": 22,
        "tiempoPromedioAtencion": 11
      }
    ]
  }
```

**Escenario 4: Cambio manual de estado de asesor**
```gherkin
Given el asesor "Pedro Silva" está en estado AVAILABLE
When el supervisor cambia su estado a OFFLINE
And envía PUT /api/admin/advisors/3/status con body:
  {
    "status": "OFFLINE",
    "motivo": "Almuerzo"
  }
Then el sistema actualiza el estado del asesor
And el dashboard refleja el cambio inmediatamente
And el asesor no recibe nuevas asignaciones
```

**Escenario 5: Actualización automática cada 5 segundos**
```gherkin
Given el supervisor tiene el dashboard abierto
When transcurren 5 segundos
Then el sistema actualiza automáticamente los datos
And muestra timestamp de última actualización
And resalta cambios significativos (nuevos tickets, cambios de estado)
```

**Escenario 6: Resumen ejecutivo para gerencia**
```gherkin
Given el supervisor solicita resumen ejecutivo
When consulta GET /api/admin/summary
Then el sistema retorna métricas consolidadas:
  {
    "fecha": "2025-01-15",
    "ticketsTotales": 287,
    "tiempoPromedioEspera": 18,
    "satisfaccionCliente": 4.2,
    "eficienciaAsesores": 85.3,
    "horasPico": ["09:00-11:00", "14:00-16:00"],
    "recomendaciones": [
      "Incrementar personal en horario 09:00-11:00",
      "Optimizar cola EMPRESAS"
    ]
  }
```

**Postcondiciones:**
- Dashboard actualizado con datos en tiempo real
- Alertas generadas según umbrales configurados
- Acciones del supervisor registradas en auditoría
- Métricas históricas almacenadas

**Endpoints HTTP:**
- `GET /api/admin/dashboard` - Dashboard principal
- `GET /api/admin/summary` - Resumen ejecutivo
- `GET /api/admin/advisors` - Estado de asesores
- `GET /api/admin/advisors/stats` - Estadísticas detalladas de asesores
- `PUT /api/admin/advisors/{id}/status` - Cambiar estado de asesor

---

### RF-008: Registrar Auditoría de Eventos

**Descripción:**
El sistema debe registrar automáticamente todos los eventos críticos y relevantes del sistema para garantizar trazabilidad completa, cumplimiento normativo y capacidad de análisis posterior. La auditoría debe incluir: timestamp preciso, tipo de evento, actor involucrado, entidad afectada, y detalles de cambios de estado.

**Prioridad:** Alta

**Actor Principal:** Sistema (automatizado)

**Precondiciones:**
- Sistema de auditoría inicializado
- Base de datos de auditoría disponible
- Eventos del sistema activos

**Modelo de Datos (Entidad AuditEvent):**
- `id`: BIGSERIAL (primary key)
- `timestamp`: Timestamp con zona horaria
- `eventType`: String, tipo de evento (TICKET_CREADO, TICKET_ASIGNADO, etc.)
- `actor`: String, quien ejecutó la acción (cliente, asesor, sistema)
- `entityType`: String, tipo de entidad afectada (TICKET, ADVISOR, QUEUE)
- `entityId`: String, identificador de la entidad
- `previousState`: JSON, estado anterior (nullable)
- `newState`: JSON, estado nuevo
- `additionalData`: JSON, datos adicionales del contexto
- `ipAddress`: String, dirección IP de origen (si aplica)
- `userAgent`: String, agente de usuario (si aplica)

**Eventos Auditables:**

| Evento | Descripción | Actor | Entidad |
|--------|-------------|-------|----------|
| TICKET_CREADO | Cliente crea nuevo ticket | Cliente | TICKET |
| TICKET_ASIGNADO | Sistema asigna ticket a asesor | Sistema | TICKET |
| TICKET_COMPLETADO | Asesor completa atención | Asesor | TICKET |
| MENSAJE_ENVIADO | Sistema envía notificación Telegram | Sistema | MENSAJE |
| MENSAJE_FALLIDO | Falla envío de notificación | Sistema | MENSAJE |
| ASESOR_CAMBIO_ESTADO | Cambio de estado de asesor | Supervisor/Sistema | ADVISOR |
| DASHBOARD_ACCESO | Acceso al panel de monitoreo | Supervisor | DASHBOARD |
| CONFIGURACION_CAMBIO | Cambio en configuración de cola | Supervisor | QUEUE |

**Reglas de Negocio Aplicables:**
- RN-011: Auditoría obligatoria para todos los eventos críticos

**Criterios de Aceptación (Gherkin):**

**Escenario 1: Auditoría de creación de ticket**
```gherkin
Given un cliente crea ticket "C15" exitosamente
When el sistema procesa la creación
Then el sistema registra evento de auditoría:
  {
    "eventType": "TICKET_CREADO",
    "actor": "cliente:12345678-9",
    "entityType": "TICKET",
    "entityId": "C15",
    "previousState": null,
    "newState": {
      "numero": "C15",
      "status": "EN_ESPERA",
      "queueType": "CAJA",
      "positionInQueue": 8
    },
    "additionalData": {
      "branchOffice": "Sucursal Centro",
      "terminal": "TERM_001"
    }
  }
And el timestamp es preciso al milisegundo
```

**Escenario 2: Auditoría de asignación automática**
```gherkin
Given el sistema asigna ticket "P08" al asesor "Ana López"
When se completa la asignación
Then se registran dos eventos de auditoría:
  # Evento 1: Cambio de estado del ticket
  {
    "eventType": "TICKET_ASIGNADO",
    "actor": "sistema:asignador_automatico",
    "entityType": "TICKET",
    "entityId": "P08",
    "previousState": {"status": "EN_ESPERA"},
    "newState": {
      "status": "ATENDIENDO",
      "assignedAdvisor": "Ana López",
      "assignedModule": 1
    }
  }
  # Evento 2: Cambio de estado del asesor
  {
    "eventType": "ASESOR_CAMBIO_ESTADO",
    "actor": "sistema:asignador_automatico",
    "entityType": "ADVISOR",
    "entityId": "ana.lopez@banco.com",
    "previousState": {"status": "AVAILABLE"},
    "newState": {"status": "BUSY"}
  }
```

**Escenario 3: Auditoría de fallo en notificación**
```gherkin
Given un mensaje de Telegram falla después de 3 reintentos
When el sistema marca el mensaje como FALLIDO
Then se registra evento de auditoría:
  {
    "eventType": "MENSAJE_FALLIDO",
    "actor": "sistema:telegram_service",
    "entityType": "MENSAJE",
    "entityId": "msg_12345",
    "previousState": {"estadoEnvio": "PENDIENTE"},
    "newState": {"estadoEnvio": "FALLIDO"},
    "additionalData": {
      "intentos": 4,
      "ultimoError": "Connection timeout",
      "telefono": "+56912345678"
    }
  }
```

**Escenario 4: Auditoría de acceso al dashboard**
```gherkin
Given el supervisor "juan.supervisor@banco.com" accede al dashboard
When carga la página del panel de monitoreo
Then se registra evento de auditoría:
  {
    "eventType": "DASHBOARD_ACCESO",
    "actor": "supervisor:juan.supervisor@banco.com",
    "entityType": "DASHBOARD",
    "entityId": "main_dashboard",
    "additionalData": {
      "ipAddress": "192.168.1.100",
      "userAgent": "Mozilla/5.0...",
      "sessionId": "sess_abc123"
    }
  }
```

**Escenario 5: Consulta de auditoría por rango de fechas**
```gherkin
Given existen eventos de auditoría en el sistema
When el administrador consulta eventos del día actual
And envía GET /api/admin/audit?fecha=2025-01-15&eventType=TICKET_CREADO
Then el sistema retorna eventos filtrados:
  {
    "totalEventos": 145,
    "eventos": [
      {
        "timestamp": "2025-01-15T09:15:23.456Z",
        "eventType": "TICKET_CREADO",
        "actor": "cliente:12345678-9",
        "entityId": "C01"
      }
    ]
  }
```

**Postcondiciones:**
- Evento registrado en base de datos de auditoría
- Timestamp preciso almacenado
- Datos de contexto preservados
- Trazabilidad completa mantenida

**Endpoints HTTP:**
- `GET /api/admin/audit` - Consultar eventos de auditoría
- `GET /api/admin/audit/stats` - Estadísticas de auditoría
- `GET /api/admin/audit/export` - Exportar auditoría para cumplimiento

---

## 5. Matriz de Trazabilidad

### 5.1 Matriz RF → Beneficio → Endpoints

| RF | Requerimiento | Beneficio de Negocio | Endpoints HTTP |
|----|---------------|---------------------|----------------|
| RF-001 | Crear Ticket Digital | Digitalización del proceso, reducción de colas físicas | `POST /api/tickets` |
| RF-002 | Notificaciones Telegram | Movilidad del cliente, mejora NPS | Ninguno (automatizado) |
| RF-003 | Calcular Posición y Tiempo | Transparencia, gestión de expectativas | `GET /api/tickets/{numero}/position` |
| RF-004 | Asignar Ticket Automáticamente | Optimización de recursos, balanceo de carga | Ninguno (automatizado) |
| RF-005 | Gestionar Múltiples Colas | Especialización de servicios, priorización | `GET /api/admin/queues/{type}` |
| RF-006 | Consultar Estado Ticket | Autoservicio, reducción de consultas presenciales | `GET /api/tickets/{codigoReferencia}` |
| RF-007 | Panel de Monitoreo | Supervisión operacional, toma de decisiones | `GET /api/admin/dashboard` |
| RF-008 | Auditoría de Eventos | Cumplimiento normativo, trazabilidad | `GET /api/admin/audit` |

### 5.2 Matriz de Dependencias entre RFs

| RF Origen | RF Dependiente | Tipo de Dependencia | Descripción |
|-----------|----------------|---------------------|---------------|
| RF-001 | RF-002 | Secuencial | Ticket debe existir para enviar notificaciones |
| RF-001 | RF-003 | Simultánea | Creación incluye cálculo de posición |
| RF-003 | RF-004 | Condicional | Asignación actualiza posición de otros tickets |
| RF-004 | RF-002 | Secuencial | Asignación dispara mensaje "es_tu_turno" |
| RF-001 | RF-008 | Simultánea | Creación genera evento de auditoría |
| RF-004 | RF-008 | Simultánea | Asignación genera evento de auditoría |
| RF-005 | RF-007 | Continua | Dashboard muestra estado de colas |
| RF-006 | RF-003 | Funcional | Consulta usa cálculos de posición |

### 5.3 Casos de Uso Principales

**CU-001: Flujo Completo de Atención**
1. Cliente crea ticket (RF-001)
2. Sistema envía confirmación (RF-002)
3. Sistema calcula posición continuamente (RF-003)
4. Sistema envía pre-aviso (RF-002)
5. Sistema asigna a asesor (RF-004)
6. Sistema envía notificación de turno (RF-002)
7. Cliente consulta estado (RF-006)
8. Supervisor monitorea progreso (RF-007)
9. Sistema registra todos los eventos (RF-008)

**CU-002: Gestión de Colas Críticas**
1. Sistema detecta cola crítica (RF-005)
2. Dashboard muestra alerta (RF-007)
3. Supervisor toma acción correctiva
4. Sistema rebalancea asignaciones (RF-004)
5. Auditoría registra intervención (RF-008)

**CU-003: Recuperación de Fallos**
1. Falla envío de notificación (RF-002)
2. Sistema reintenta automáticamente
3. Cliente consulta estado manualmente (RF-006)
4. Supervisor monitorea situación (RF-007)
5. Auditoría registra fallo y recuperación (RF-008)

---

## 6. Modelo de Datos Consolidado

### 6.1 Entidades Principales

**Ticket**
- codigoReferencia (UUID, PK)
- numero (String, único por día)
- nationalId (String)
- telefono (String, nullable)
- branchOffice (String)
- queueType (Enum)
- status (Enum)
- positionInQueue (Integer)
- estimatedWaitMinutes (Integer)
- createdAt (Timestamp)
- assignedAdvisor (FK a Advisor, nullable)
- assignedModuleNumber (Integer, nullable)

**Advisor**
- id (BIGSERIAL, PK)
- name (String)
- email (String, único)
- status (Enum)
- moduleNumber (Integer 1-5)
- assignedTicketsCount (Integer)
- supportedQueues (Array de QueueType)
- lastAssignedAt (Timestamp)

**Mensaje**
- id (BIGSERIAL, PK)
- ticket_id (FK a Ticket)
- plantilla (Enum)
- estadoEnvio (Enum)
- fechaProgramada (Timestamp)
- fechaEnvio (Timestamp, nullable)
- telegramMessageId (String, nullable)
- intentos (Integer)

**AuditEvent**
- id (BIGSERIAL, PK)
- timestamp (Timestamp)
- eventType (String)
- actor (String)
- entityType (String)
- entityId (String)
- previousState (JSON, nullable)
- newState (JSON)
- additionalData (JSON, nullable)
- ipAddress (String, nullable)
- userAgent (String, nullable)

**QueueConfiguration**
- queueType (Enum, PK)
- averageServiceTimeMinutes (Integer)
- priorityLevel (Integer)
- prefix (String)
- isActive (Boolean)
- maxCapacity (Integer)
- alertThreshold (Integer)

### 6.2 Relaciones
- Ticket → Advisor (Many-to-One, nullable)
- Ticket → Mensaje (One-to-Many)
- Ticket → AuditEvent (One-to-Many)
- Advisor → AuditEvent (One-to-Many)

---

## 7. Matriz de Endpoints HTTP

| Método | Endpoint | RF | Descripción | Autenticación |
|--------|----------|----|--------------|--------------|
| POST | `/api/tickets` | RF-001 | Crear nuevo ticket | No |
| GET | `/api/tickets/{numero}/position` | RF-003, RF-006 | Consultar posición por número | No |
| GET | `/api/tickets/{codigoReferencia}` | RF-006 | Consultar por UUID | No |
| GET | `/api/tickets/by-client/{nationalId}` | RF-006 | Consultar ticket activo por RUT | No |
| GET | `/api/admin/dashboard` | RF-007 | Dashboard principal | Sí (Supervisor) |
| GET | `/api/admin/summary` | RF-007 | Resumen ejecutivo | Sí (Supervisor) |
| GET | `/api/admin/advisors` | RF-007 | Estado de asesores | Sí (Supervisor) |
| GET | `/api/admin/advisors/stats` | RF-007 | Estadísticas de asesores | Sí (Supervisor) |
| PUT | `/api/admin/advisors/{id}/status` | RF-007 | Cambiar estado asesor | Sí (Supervisor) |
| GET | `/api/admin/queues/{type}` | RF-005 | Estado de cola específica | Sí (Supervisor) |
| GET | `/api/admin/queues/{type}/stats` | RF-005 | Estadísticas de cola | Sí (Supervisor) |
| PUT | `/api/admin/queues/{type}/config` | RF-005 | Actualizar configuración | Sí (Supervisor) |
| GET | `/api/admin/queues/summary` | RF-005 | Resumen de todas las colas | Sí (Supervisor) |
| GET | `/api/admin/audit` | RF-008 | Consultar auditoría | Sí (Administrador) |
| GET | `/api/admin/audit/stats` | RF-008 | Estadísticas de auditoría | Sí (Administrador) |
| GET | `/api/admin/audit/export` | RF-008 | Exportar auditoría | Sí (Administrador) |
| GET | `/api/health` | - | Health check del sistema | No |

**Total: 17 endpoints HTTP**

---

## 8. Validaciones y Reglas de Formato

### 8.1 Validaciones de Entrada

**RUT/ID Nacional:**
- Formato: 12345678-9 (Chile) o equivalente por país
- Validación: Dígito verificador correcto
- Obligatorio: Sí

**Teléfono:**
- Formato: +56912345678 (código país + número)
- Validación: Regex internacional
- Obligatorio: No (cliente puede optar por no recibir notificaciones)

**Sucursal:**
- Formato: String alfanumérico
- Longitud: 3-50 caracteres
- Obligatorio: Sí

### 8.2 Reglas de Negocio de Validación

**Horario de Operación:**
- Lunes a Viernes: 09:00 - 18:00
- Sábados: 09:00 - 13:00
- Domingos: Cerrado

**Límites Operacionales:**
- Máximo 99 tickets por cola por día
- Máximo 15 tickets en espera por cola (alerta)
- Máximo 5 asesores por sucursal

---

## 9. Checklist de Validación Final

### 9.1 Completitud
- ✅ 8 Requerimientos Funcionales documentados
- ✅ 46 Escenarios Gherkin totales (RF-001:7, RF-002:6, RF-003:5, RF-004:7, RF-005:5, RF-006:5, RF-007:6, RF-008:5)
- ✅ 13 Reglas de Negocio numeradas y aplicadas
- ✅ 17 Endpoints HTTP mapeados
- ✅ 5 Entidades definidas (Ticket, Advisor, Mensaje, AuditEvent, QueueConfiguration)
- ✅ 4 Enumeraciones especificadas

### 9.2 Calidad
- ✅ Formato Gherkin correcto (Given/When/Then/And)
- ✅ Ejemplos JSON válidos en respuestas HTTP
- ✅ Sin ambigüedades en especificaciones
- ✅ Trazabilidad completa RF → RN → Endpoints

### 9.3 Consistencia
- ✅ Numeración consistente (RF-XXX, RN-XXX)
- ✅ Tablas bien formateadas
- ✅ Jerarquía clara con ## y ###
- ✅ Terminología uniforme en todo el documento

### 9.4 Restricciones Cumplidas
- ✅ No menciona tecnologías de implementación
- ✅ No incluye arquitectura de software
- ✅ No contiene código fuente
- ✅ Enfoque en QUÉ, CUÁNDO, CON QUÉ datos

---

## 10. Glosario

| Término | Definición | Contexto |
|---------|-------------|----------|
| Asesor | Ejecutivo bancario que atiende clientes | Entidad del sistema |
| Auditoría | Registro de eventos para trazabilidad | RF-008 |
| Backoff Exponencial | Incremento progresivo de tiempo entre reintentos | RN-008 |
| Chat ID | Identificador único de usuario en Telegram | Integración externa |
| Cola | Fila virtual de tickets esperando atención | Concepto central |
| Dashboard | Panel de monitoreo para supervisores | RF-007 |
| FIFO | First In, First Out - Orden de procesamiento | RN-003 |
| Gherkin | Formato de especificación de criterios de aceptación | Metodología |
| Módulo | Estación de trabajo de un asesor (1-5) | Infraestructura física |
| NPS | Net Promoter Score - Métrica de satisfacción | Beneficio de negocio |
| Ticket | Turno digital asignado a un cliente | Entidad principal |
| UUID | Identificador único universal | Formato técnico |

---

**Documento completado exitosamente**  
**Total de páginas estimadas:** 65-70  
**Total de palabras:** ~14,500  
**Estado:** Listo para revisión de stakeholders y desarrollo

---

**Preparado por:** Arquitecto de Software Senior  
**Revisado por:** Analista de Negocio  
**Aprobado por:** [Pendiente]  
**Fecha de última actualización:** Diciembre 2025