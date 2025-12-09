# **Propuesta Arquitectónica - Sistema de Gestión de Tickets**

**Proyecto:** Ticketero Digital con Notificaciones en Tiempo Real  
**Tecnologías:** Java 21 + Spring Boot 3.2 + PostgreSQL  
**Enfoque:** Arquitectura Pragmática y Mantenible  
**Fecha:** Diciembre 2025

---

## **1. Módulos y Componentes Principales**

### **Core Business Modules:**
- **Ticket Management**: Creación, estado, asignación y finalización de tickets
- **Queue Management**: Gestión de colas por tipo de servicio con cálculos de tiempo real
- **Executive Management**: Control de disponibilidad y asignación automática de ejecutivos
- **Notification Service**: Integración con Telegram para notificaciones automáticas
- **Monitoring Dashboard**: Panel de supervisión en tiempo real

### **Supporting Modules:**
- **Audit Service**: Trazabilidad completa de eventos del sistema
- **Configuration Service**: Gestión de parámetros operacionales (tiempos promedio, prioridades)

**Justificación:** Cada módulo tiene una responsabilidad específica y bien definida, facilitando el mantenimiento y permitiendo evolución independiente.

---

## **2. Arquitectura Recomendada: Monolito Modular**

### **Decisión: Monolito Modular con Spring Boot 3.2**

**Justificación:**
- **Simplicidad operacional**: Un solo artefacto para desplegar y monitorear
- **Transacciones ACID**: Las operaciones críticas (asignación de tickets) requieren consistencia fuerte
- **Latencia mínima**: Comunicación interna sin overhead de red
- **Equipo pequeño**: Más fácil de desarrollar y mantener inicialmente
- **Escalabilidad suficiente**: 25,000 tickets/día es perfectamente manejable en un monolito bien diseñado

**Evolución futura:** La arquitectura modular permite extraer servicios específicos si el crecimiento lo justifica.

---

## **3. Estructura del Proyecto Spring Boot 3.2**

```
src/main/java/com/bank/ticketing/
├── TicketingApplication.java
├── config/
│   ├── DatabaseConfig.java
│   ├── TelegramConfig.java
│   └── WebSocketConfig.java
├── domain/
│   ├── ticket/
│   │   ├── Ticket.java
│   │   ├── TicketService.java
│   │   └── TicketRepository.java
│   ├── queue/
│   │   ├── QueueManager.java
│   │   └── QueueType.java
│   ├── executive/
│   │   ├── Executive.java
│   │   └── ExecutiveService.java
│   └── notification/
│       ├── NotificationService.java
│       └── TelegramClient.java
├── infrastructure/
│   ├── web/
│   │   ├── TicketController.java
│   │   ├── DashboardController.java
│   │   └── WebSocketController.java
│   ├── persistence/
│   │   └── JpaRepositories...
│   └── external/
│       └── TelegramApiClient.java
└── application/
    ├── TicketApplicationService.java
    ├── QueueApplicationService.java
    └── dto/
```

---

## **4. Diseño del Dominio**

### **Agregados Principales:**

#### **Ticket (Agregado Raíz)**
```java
@Entity
public class Ticket {
    private TicketId id;
    private CustomerId customerId;
    private QueueType queueType;
    private TicketStatus status;
    private LocalDateTime createdAt;
    private ExecutiveId assignedExecutive;
    private Integer estimatedWaitTime;
    // Métodos de negocio
}
```

#### **Queue (Agregado)**
```java
public class Queue {
    private QueueType type;
    private List<TicketId> waitingTickets;
    private QueueConfiguration config;
    // Lógica de cálculo de posición y tiempo
}
```

#### **Executive (Agregado)**
```java
@Entity
public class Executive {
    private ExecutiveId id;
    private String name;
    private ExecutiveStatus status;
    private Set<QueueType> supportedQueues;
    // Lógica de disponibilidad
}
```

### **DTOs Específicos:**
- `CreateTicketRequest/Response`
- `TicketStatusDto`
- `DashboardMetricsDto`

**Justificación:** Mantiene la lógica de negocio encapsulada en los agregados, evita anemia del modelo y facilita testing.

---

## **5. Estrategia de Persistencia con PostgreSQL**

### **Esquema de Base de Datos:**
```sql
-- Tablas principales
tickets (id, customer_id, queue_type, status, created_at, assigned_executive_id, estimated_wait_time)
executives (id, name, status, supported_queues)
queue_configurations (queue_type, avg_service_time, priority_level)
audit_events (id, event_type, entity_id, timestamp, details)

-- Índices críticos
CREATE INDEX idx_tickets_status_queue ON tickets(status, queue_type);
CREATE INDEX idx_tickets_created_at ON tickets(created_at);
```

### **Migraciones: Flyway**
- **¿Por qué Flyway?** Más simple que Liquibase, perfecto para este proyecto
- Versionado secuencial: `V1__Initial_schema.sql`, `V2__Add_audit_table.sql`
- Scripts idempotentes para rollbacks seguros

### **Estrategia de Datos:**
- **Connection Pooling**: HikariCP (incluido en Spring Boot)
- **Transacciones**: `@Transactional` en servicios de aplicación
- **Optimistic Locking**: Para prevenir condiciones de carrera en asignaciones

---

## **6. Integraciones Externas**

### **Telegram Bot API:**
```java
@Component
public class TelegramNotificationService {
    private final TelegramBotApi telegramApi;
    
    @Async
    public CompletableFuture<Void> sendNotification(NotificationRequest request) {
        // Implementación con retry automático
    }
}
```

### **Consideraciones:**
- **Circuit Breaker**: Resilience4j para manejar fallos de Telegram
- **Retry Policy**: 3 intentos con backoff exponencial
- **Fallback**: Log de mensajes no enviados para reintento manual

---

## **7. Buenas Prácticas Java 21 + Spring Boot 3.2**

### **Java 21 Features:**
- **Virtual Threads**: Para operaciones I/O intensivas (notificaciones)
- **Pattern Matching**: En switch expressions para estados de tickets
- **Records**: Para DTOs inmutables

### **Spring Boot 3.2:**
- **Native Compilation**: Para startup más rápido en producción
- **Observability**: Micrometer + Prometheus para métricas
- **WebSocket**: Para actualizaciones en tiempo real del dashboard

### **Configuración de Performance:**
```yaml
spring:
  datasource:
    hikari:
      maximum-pool-size: 20
  task:
    execution:
      pool:
        core-size: 10
        max-size: 50
```

---

## **8. Estrategia de Deployment**

### **Containerización:**
```dockerfile
FROM eclipse-temurin:21-jre-alpine
COPY target/ticketing-system.jar app.jar
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "/app.jar"]
```

### **Orquestación Recomendada:**
- **Docker Compose** para desarrollo y testing
- **Kubernetes** solo si hay múltiples sucursales con requisitos de alta disponibilidad
- **Cloud Native**: AWS ECS/Fargate o Azure Container Instances

### **IaC Sugerido:**
- **Terraform** para infraestructura cloud (RDS, Load Balancer, etc.)
- **Helm Charts** si se usa Kubernetes

---

## **9. Monitoreo y Observabilidad**

### **Stack Recomendado:**
- **Métricas**: Micrometer + Prometheus
- **Logs**: Logback con structured logging (JSON)
- **Tracing**: Spring Boot Actuator + Zipkin (si es necesario)
- **Health Checks**: Actuator endpoints para readiness/liveness

### **Métricas Clave:**
- Tickets creados por minuto
- Tiempo promedio de procesamiento
- Tasa de éxito de notificaciones Telegram
- Utilización de ejecutivos

---

## **10. Consideraciones de Seguridad**

### **Implementación:**
- **Encriptación**: JPA AttributeConverter para datos sensibles
- **Autenticación**: Spring Security con JWT para panel administrativo
- **Rate Limiting**: Bucket4j para prevenir abuso de APIs
- **Audit Trail**: Interceptores para logging automático

---

## **Conclusión**

Esta arquitectura prioriza la simplicidad operacional mientras mantiene la flexibilidad para crecer. El enfoque monolítico modular permite un desarrollo ágil inicial con la posibilidad de evolucionar hacia microservicios si el negocio lo justifica.

**Principios aplicados:**
✔️ Simplicidad sobre complejidad innecesaria  
✔️ Mantenibilidad y legibilidad del código  
✔️ Escalabilidad pragmática  
✔️ Deployment eficiente  
✔️ Observabilidad desde el inicio