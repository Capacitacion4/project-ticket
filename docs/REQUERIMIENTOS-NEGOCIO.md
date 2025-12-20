# Reglas de Negocio - Sistema Ticketero Digital

**Proyecto:** Sistema de Gestión de Tickets con Notificaciones en Tiempo Real  
**Cliente:** Institución Financiera  
**Versión:** 1.0  
**Fecha:** Diciembre 2025

---

## Reglas de Negocio del Sistema

### RN-001: Unicidad de Ticket Activo
**Descripción:** Un cliente solo puede tener 1 ticket activo a la vez  
**Estados Activos:** EN_ESPERA, PROXIMO, ATENDIENDO  
**Acción:** Si intenta crear nuevo ticket con uno activo → HTTP 409 Conflict  
**Aplicable en:** RF-001 (Crear Ticket)

### RN-002: Prioridad de Colas
**Descripción:** Jerarquía de prioridades para asignación automática  
**Prioridades:**
- GERENCIA: 4 (máxima)
- EMPRESAS: 3  
- PERSONAL_BANKER: 2
- CAJA: 1 (mínima)
**Aplicable en:** RF-004 (Asignación Automática)

### RN-003: Orden FIFO Dentro de Cola
**Descripción:** First In, First Out por cola  
**Criterio:** Ticket más antiguo (createdAt menor) se asigna primero  
**Aplicable en:** RF-003, RF-004

### RN-004: Balanceo de Carga Entre Asesores
**Descripción:** Distribución equitativa de trabajo  
**Algoritmo:** Seleccionar asesor AVAILABLE con menor assignedTicketsCount  
**Aplicable en:** RF-004 (Asignación Automática)

### RN-005: Formato de Número de Ticket
**Descripción:** [Prefijo][Número secuencial 01-99]  
**Ejemplos:** C01, P15, E03, G02  
**Reset:** Diario (cada día vuelve a 01)  
**Aplicable en:** RF-001 (Crear Ticket)

### RN-006: Prefijos por Tipo de Cola
**Mapeo:**
- CAJA → C
- PERSONAL_BANKER → P  
- EMPRESAS → E
- GERENCIA → G
**Aplicable en:** RF-001, RF-005

### RN-007: Reintentos Automáticos de Mensajes
**Descripción:** 3 reintentos antes de marcar FALLIDO  
**Secuencia:** Intento inicial + 3 reintentos = 4 intentos máximo  
**Aplicable en:** RF-002 (Notificaciones Telegram)

### RN-008: Backoff Exponencial en Reintentos
**Tiempos de espera:**
- Intento 1: inmediato
- Intento 2: 30 segundos  
- Intento 3: 60 segundos
- Intento 4: 120 segundos
**Aplicable en:** RF-002 (Notificaciones Telegram)

### RN-009: Estados de Ticket
**Estados Válidos:**
- EN_ESPERA: esperando asignación
- PROXIMO: próximo a ser atendido (posición ≤ 3)
- ATENDIENDO: siendo atendido por asesor
- COMPLETADO: atención finalizada exitosamente  
- CANCELADO: cancelado por cliente o sistema
- NO_ATENDIDO: cliente no se presentó
**Aplicable en:** Todos los RF

### RN-010: Cálculo de Tiempo Estimado
**Fórmula:** tiempoEstimado = posiciónEnCola × tiempoPromedioCola  
**Tiempos Promedio:**
- CAJA: 5 minutos
- PERSONAL_BANKER: 15 minutos  
- EMPRESAS: 20 minutos
- GERENCIA: 30 minutos
**Aplicable en:** RF-001, RF-003

### RN-011: Auditoría Obligatoria
**Descripción:** Registro obligatorio de eventos críticos  
**Campos:** timestamp, tipoEvento, actor, entityId, cambiosEstado  
**Aplicable en:** RF-008 (Auditoría), todos los RF

### RN-012: Umbral de Pre-aviso
**Descripción:** Mensaje 2 cuando posición ≤ 3  
**Acción:** Cambio automático a estado PROXIMO + envío mensaje  
**Aplicable en:** RF-002, RF-003

### RN-013: Estados de Asesor
**Estados Válidos:**
- AVAILABLE: disponible para asignaciones
- BUSY: atendiendo cliente (no recibe nuevas asignaciones)  
- OFFLINE: no disponible (almuerzo, capacitación, etc.)
**Aplicable en:** RF-004, RF-007

---

## Matriz de Aplicabilidad

| Regla | RF-001 | RF-002 | RF-003 | RF-004 | RF-005 | RF-006 | RF-007 | RF-008 |
|-------|--------|--------|--------|--------|--------|--------|--------|--------|
| RN-001 | ✅ | | | | | ✅ | | |
| RN-002 | | | | ✅ | ✅ | | | |
| RN-003 | | | ✅ | ✅ | | | | |
| RN-004 | | | | ✅ | | | | |
| RN-005 | ✅ | | | | ✅ | | | |
| RN-006 | ✅ | | | | ✅ | | | |
| RN-007 | | ✅ | | | | | | |
| RN-008 | | ✅ | | | | | | |
| RN-009 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| RN-010 | ✅ | | ✅ | | | ✅ | | |
| RN-011 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| RN-012 | | ✅ | ✅ | | | | | |
| RN-013 | | | | ✅ | | | ✅ | |

---

**Preparado por:** Área de Análisis de Negocio  
**Revisado por:** Arquitecto de Software Senior