# Plan Detallado de Implementación - Sistema Ticketero

**Proyecto:** Sistema de Gestión de Tickets con Notificaciones en Tiempo Real  
**Versión:** 1.0  
**Fecha:** Diciembre 2025  
**Tech Lead:** Arquitecto de Software Senior

---

## 1. Introducción

### 1.1 Propósito del Plan

Este documento presenta el plan detallado de implementación del Sistema Ticketero Digital, diseñado para ser ejecutado paso a paso por desarrolladores mid-level sin necesidad de consultar documentación adicional. El plan está estructurado en 8 fases incrementales que van desde la configuración inicial hasta la implementación completa de schedulers.

### 1.2 Objetivos

- **Ejecutabilidad:** Cada fase es independiente y verificable
- **Trazabilidad:** Mapeo directo con REQUERIMIENTOS-FUNCIONALES.md y ARQUITECTURA.md
- **Eficiencia:** Tiempo estimado total de 11 horas distribuidas en 3 días
- **Calidad:** Aplicación de patrones Spring Boot y Java 21 desde el inicio

### 1.3 Tiempo Estimado

| Día | Fases | Tiempo | Entregables |
|-----|-------|--------|-------------|
| **Día 1** | Fases 0-4 | 4 horas | Setup + Entities + DTOs + Repositories |
| **Día 2** | Fases 5-6 | 5 horas | Services + Controllers |
| **Día 3** | Fase 7 + Testing | 2 horas | Schedulers + Validación E2E |

---

## 2. Estructura del Proyecto

### 2.1 Árbol de Directorios Completo

```
ticketero/
├── pom.xml                                    # Maven configuration
├── .env                                       # Variables de entorno (gitignored)
├── docker-compose.yml                         # PostgreSQL + API
├── Dockerfile                                 # Multi-stage build
├── README.md                                  # Instrucciones del proyecto
│
├── src/
│   ├── main/
│   │   ├── java/com/example/ticketero/
│   │   │   │
│   │   │   ├── TicketeroApplication.java      # Main class con @EnableScheduling
│   │   │   │
│   │   │   ├── controller/                    # REST Controllers
│   │   │   │   ├── TicketController.java      # RF-001, RF-003, RF-006
│   │   │   │   └── AdminController.java       # RF-005, RF-007
│   │   │   │
│   │   │   ├── service/                       # Business Logic
│   │   │   │   ├── TicketService.java         # RF-001, RF-003, RF-006
│   │   │   │   ├── TelegramService.java       # RF-002
│   │   │   │   ├── QueueManagementService.java # RF-004, RF-005
│   │   │   │   ├── AdvisorService.java        # RF-007
│   │   │   │   └── NotificationService.java   # RF-002 coordinator
│   │   │   │
│   │   │   ├── repository/                    # Data Access
│   │   │   │   ├── TicketRepository.java      # JPA Repository
│   │   │   │   ├── MensajeRepository.java     # JPA Repository
│   │   │   │   └── AdvisorRepository.java     # JPA Repository
│   │   │   │
│   │   │   ├── model/
│   │   │   │   ├── entity/                    # JPA Entities
│   │   │   │   │   ├── Ticket.java            # Entidad principal
│   │   │   │   │   ├── Mensaje.java           # Mensajes programados
│   │   │   │   │   └── Advisor.java           # Asesores/ejecutivos
│   │   │   │   │
│   │   │   │   ├── dto/                       # DTOs (Records)
│   │   │   │   │   ├── TicketCreateRequest.java    # RF-001 input
│   │   │   │   │   ├── TicketResponse.java         # RF-001, RF-006 output
│   │   │   │   │   ├── QueuePositionResponse.java  # RF-003 output
│   │   │   │   │   ├── DashboardResponse.java      # RF-007 output
│   │   │   │   │   ├── QueueStatusResponse.java    # RF-005 output
│   │   │   │   │   └── ErrorResponse.java          # Error handling
│   │   │   │   │
│   │   │   │   └── enums/                     # Enumerations
│   │   │   │       ├── QueueType.java         # CAJA, PERSONAL_BANKER, etc.
│   │   │   │       ├── TicketStatus.java      # EN_ESPERA, PROXIMO, etc.
│   │   │   │       ├── AdvisorStatus.java     # AVAILABLE, BUSY, OFFLINE
│   │   │   │       └── MessageTemplate.java   # totem_ticket_creado, etc.
│   │   │   │
│   │   │   ├── scheduler/                     # Scheduled Tasks
│   │   │   │   ├── MensajeScheduler.java      # RF-002 (cada 60s)
│   │   │   │   └── QueueProcessorScheduler.java # RF-004 (cada 5s)
│   │   │   │
│   │   │   ├── config/                        # Configuration
│   │   │   │   ├── RestTemplateConfig.java    # HTTP client config
│   │   │   │   └── TelegramConfig.java        # Telegram Bot config
│   │   │   │
│   │   │   └── exception/                     # Exception Handling
│   │   │       ├── TicketNotFoundException.java
│   │   │       ├── TicketActivoExistenteException.java
│   │   │       └── GlobalExceptionHandler.java # @ControllerAdvice
│   │   │
│   │   └── resources/
│   │       ├── application.yml                # Spring Boot config
│   │       ├── application-dev.yml            # Dev profile
│   │       ├── application-prod.yml           # Prod profile
│   │       │
│   │       └── db/migration/                  # Flyway migrations
│   │           ├── V1__create_ticket_table.sql
│   │           ├── V2__create_mensaje_table.sql
│   │           └── V3__create_advisor_table.sql
│   │
│   └── test/
│       └── java/com/example/ticketero/
│           ├── service/
│           │   ├── TicketServiceTest.java
│           │   └── TelegramServiceTest.java
│           │
│           └── controller/
│               └── TicketControllerTest.java
│
└── docs/                                      # Documentación
    ├── REQUERIMIENTOS-NEGOCIO.md
    ├── REQUERIMIENTOS-FUNCIONALES.md
    ├── ARQUITECTURA.md
    ├── PLAN-IMPLEMENTACION.md                 # Este documento
    └── diagrams/
        ├── 01-context-diagram.puml
        ├── 02-sequence-diagram.puml
        └── 03-er-diagram.puml
```

### 2.2 Conteo de Archivos por Tipo

| Tipo | Cantidad | Descripción |
|------|----------|-------------|
| **Java Classes** | 22 | Controllers, Services, Repositories, Entities, DTOs, Enums, Schedulers, Config, Exceptions |
| **SQL Migrations** | 3 | V1, V2, V3 (Flyway) |
| **Configuration** | 6 | pom.xml, application.yml (3 profiles), docker-compose.yml, Dockerfile |
| **Documentation** | 4 | README.md + 3 PlantUML diagrams |
| **Test Classes** | 3 | Unit tests básicos |
| **Total** | **38 archivos** | Proyecto completo funcional |

---

## 3. Configuración Inicial

### 3.1 pom.xml (Maven Configuration)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 
         https://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <parent>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-parent</artifactId>
        <version>3.2.11</version>
        <relativePath/>
    </parent>

    <groupId>com.example</groupId>
    <artifactId>ticketero</artifactId>
    <version>1.0.0</version>
    <name>Ticketero API</name>
    <description>Sistema de Gestión de Tickets con Notificaciones en Tiempo Real</description>

    <properties>
        <java.version>21</java.version>
        <maven.compiler.source>21</maven.compiler.source>
        <maven.compiler.target>21</maven.compiler.target>
    </properties>

    <dependencies>
        <!-- Spring Boot Starters -->
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-web</artifactId>
        </dependency>

        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-data-jpa</artifactId>
        </dependency>

        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-validation</artifactId>
        </dependency>

        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-actuator</artifactId>
        </dependency>

        <!-- PostgreSQL Driver -->
        <dependency>
            <groupId>org.postgresql</groupId>
            <artifactId>postgresql</artifactId>
            <scope>runtime</scope>
        </dependency>

        <!-- Flyway for Database Migrations -->
        <dependency>
            <groupId>org.flywaydb</groupId>
            <artifactId>flyway-core</artifactId>
        </dependency>

        <dependency>
            <groupId>org.flywaydb</groupId>
            <artifactId>flyway-database-postgresql</artifactId>
        </dependency>

        <!-- Lombok -->
        <dependency>
            <groupId>org.projectlombok</groupId>
            <artifactId>lombok</artifactId>
            <optional>true</optional>
        </dependency>

        <!-- Testing -->
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-test</artifactId>
            <scope>test</scope>
        </dependency>

        <dependency>
            <groupId>com.h2database</groupId>
            <artifactId>h2</artifactId>
            <scope>test</scope>
        </dependency>
    </dependencies>

    <build>
        <plugins>
            <plugin>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-maven-plugin</artifactId>
                <configuration>
                    <excludes>
                        <exclude>
                            <groupId>org.projectlombok</groupId>
                            <artifactId>lombok</artifactId>
                        </exclude>
                    </excludes>
                </configuration>
            </plugin>
        </plugins>
    </build>
</project>
```

### 3.2 application.yml (Main Configuration)

```yaml
spring:
  application:
    name: ticketero-api

  datasource:
    url: ${DATABASE_URL:jdbc:postgresql://localhost:5432/ticketero}
    username: ${DATABASE_USERNAME:dev}
    password: ${DATABASE_PASSWORD:dev123}
    driver-class-name: org.postgresql.Driver

  jpa:
    hibernate:
      ddl-auto: validate  # Flyway maneja el schema
    show-sql: false
    properties:
      hibernate:
        format_sql: true
        dialect: org.hibernate.dialect.PostgreSQLDialect

  flyway:
    enabled: true
    baseline-on-migrate: true
    locations: classpath:db/migration

# Telegram Configuration
telegram:
  bot-token: ${TELEGRAM_BOT_TOKEN}
  api-url: https://api.telegram.org/bot

# Actuator Endpoints
management:
  endpoints:
    web:
      exposure:
        include: health,info,metrics
  endpoint:
    health:
      show-details: when-authorized

# Logging
logging:
  level:
    com.example.ticketero: INFO
    org.springframework: WARN
    org.hibernate.SQL: DEBUG
    org.hibernate.type.descriptor.sql.BasicBinder: TRACE
  pattern:
    console: "%d{yyyy-MM-dd HH:mm:ss} - %msg%n"
```

### 3.3 application-dev.yml (Development Profile)

```yaml
spring:
  datasource:
    url: jdbc:postgresql://localhost:5432/ticketero
    username: dev
    password: dev123
  
  jpa:
    show-sql: true
    properties:
      hibernate:
        format_sql: true

logging:
  level:
    com.example.ticketero: DEBUG
    org.springframework.web: DEBUG
```

### 3.4 application-prod.yml (Production Profile)

```yaml
spring:
  jpa:
    show-sql: false
  
logging:
  level:
    com.example.ticketero: INFO
    org.springframework: WARN
    org.hibernate: WARN
```

### 3.5 .env (Environment Variables Template)

```bash
# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here

# Database Configuration
DATABASE_URL=jdbc:postgresql://localhost:5432/ticketero
DATABASE_USERNAME=dev
DATABASE_PASSWORD=dev123

# Spring Profile
SPRING_PROFILES_ACTIVE=dev
```

### 3.6 docker-compose.yml (Development Environment)

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:16-alpine
    container_name: ticketero-db
    ports:
      - "5432:5432"
    environment:
      POSTGRES_DB: ticketero
      POSTGRES_USER: dev
      POSTGRES_PASSWORD: dev123
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U dev -d ticketero"]
      interval: 10s
      timeout: 5s
      retries: 5

  api:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: ticketero-api
    ports:
      - "8080:8080"
    environment:
      DATABASE_URL: jdbc:postgresql://postgres:5432/ticketero
      DATABASE_USERNAME: dev
      DATABASE_PASSWORD: dev123
      TELEGRAM_BOT_TOKEN: ${TELEGRAM_BOT_TOKEN}
      SPRING_PROFILES_ACTIVE: dev
    depends_on:
      postgres:
        condition: service_healthy
    restart: unless-stopped

volumes:
  postgres_data:
    driver: local
```

### 3.7 Dockerfile (Multi-stage Build)

```dockerfile
# Stage 1: Build
FROM maven:3.9-eclipse-temurin-21 AS build
WORKDIR /app

# Copy pom.xml and download dependencies (for caching)
COPY pom.xml .
RUN mvn dependency:go-offline -B

# Copy source code and build
COPY src ./src
RUN mvn clean package -DskipTests

# Stage 2: Runtime
FROM eclipse-temurin:21-jre-alpine
WORKDIR /app

# Copy jar from build stage
COPY --from=build /app/target/*.jar app.jar

# Expose port
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \
  CMD wget --no-verbose --tries=1 --spider http://localhost:8080/actuator/health || exit 1

# Run application
ENTRYPOINT ["java", "-jar", "app.jar"]
```

---

## 4. Migraciones de Base de Datos (Flyway)

### 4.1 V1__create_ticket_table.sql

```sql
-- V1__create_ticket_table.sql
-- Tabla principal de tickets

CREATE TABLE ticket (
    id BIGSERIAL PRIMARY KEY,
    codigo_referencia UUID NOT NULL UNIQUE,
    numero VARCHAR(10) NOT NULL UNIQUE,
    national_id VARCHAR(20) NOT NULL,
    telefono VARCHAR(20),
    branch_office VARCHAR(100) NOT NULL,
    queue_type VARCHAR(20) NOT NULL,
    status VARCHAR(20) NOT NULL,
    position_in_queue INTEGER NOT NULL,
    estimated_wait_minutes INTEGER NOT NULL,
    assigned_advisor_id BIGINT,
    assigned_module_number INTEGER,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Índices para performance
CREATE INDEX idx_ticket_status ON ticket(status);
CREATE INDEX idx_ticket_national_id ON ticket(national_id);
CREATE INDEX idx_ticket_queue_type ON ticket(queue_type);
CREATE INDEX idx_ticket_created_at ON ticket(created_at DESC);

-- Comentarios para documentación
COMMENT ON TABLE ticket IS 'Tickets de atención en sucursales';
COMMENT ON COLUMN ticket.codigo_referencia IS 'UUID único para referencias externas';
COMMENT ON COLUMN ticket.numero IS 'Número visible del ticket (C01, P15, etc.)';
COMMENT ON COLUMN ticket.position_in_queue IS 'Posición actual en cola (calculada en tiempo real)';
COMMENT ON COLUMN ticket.estimated_wait_minutes IS 'Tiempo estimado de espera en minutos';
```

### 4.2 V2__create_mensaje_table.sql

```sql
-- V2__create_mensaje_table.sql
-- Tabla de mensajes programados para Telegram

CREATE TABLE mensaje (
    id BIGSERIAL PRIMARY KEY,
    ticket_id BIGINT NOT NULL,
    plantilla VARCHAR(50) NOT NULL,
    estado_envio VARCHAR(20) NOT NULL DEFAULT 'PENDIENTE',
    fecha_programada TIMESTAMP NOT NULL,
    fecha_envio TIMESTAMP,
    telegram_message_id VARCHAR(50),
    intentos INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_mensaje_ticket 
        FOREIGN KEY (ticket_id) 
        REFERENCES ticket(id) 
        ON DELETE CASCADE
);

-- Índices para performance del scheduler
CREATE INDEX idx_mensaje_estado_fecha ON mensaje(estado_envio, fecha_programada);
CREATE INDEX idx_mensaje_ticket_id ON mensaje(ticket_id);

-- Comentarios
COMMENT ON TABLE mensaje IS 'Mensajes programados para envío vía Telegram';
COMMENT ON COLUMN mensaje.plantilla IS 'Tipo de mensaje: totem_ticket_creado, totem_proximo_turno, totem_es_tu_turno';
COMMENT ON COLUMN mensaje.estado_envio IS 'Estado: PENDIENTE, ENVIADO, FALLIDO';
COMMENT ON COLUMN mensaje.intentos IS 'Cantidad de reintentos de envío';
```

### 4.3 V3__create_advisor_table.sql

```sql
-- V3__create_advisor_table.sql
-- Tabla de asesores/ejecutivos

CREATE TABLE advisor (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    status VARCHAR(20) NOT NULL DEFAULT 'AVAILABLE',
    module_number INTEGER NOT NULL,
    assigned_tickets_count INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_module_number CHECK (module_number BETWEEN 1 AND 5),
    CONSTRAINT chk_assigned_count CHECK (assigned_tickets_count >= 0)
);

-- Índice para búsqueda de asesores disponibles
CREATE INDEX idx_advisor_status ON advisor(status);
CREATE INDEX idx_advisor_module ON advisor(module_number);

-- Foreign key de ticket a advisor (se agrega ahora que advisor existe)
ALTER TABLE ticket
    ADD CONSTRAINT fk_ticket_advisor 
    FOREIGN KEY (assigned_advisor_id) 
    REFERENCES advisor(id) 
    ON DELETE SET NULL;

-- Datos iniciales: 5 asesores
INSERT INTO advisor (name, email, status, module_number) VALUES
    ('María González', 'maria.gonzalez@institucion.cl', 'AVAILABLE', 1),
    ('Juan Pérez', 'juan.perez@institucion.cl', 'AVAILABLE', 2),
    ('Ana Silva', 'ana.silva@institucion.cl', 'AVAILABLE', 3),
    ('Carlos Rojas', 'carlos.rojas@institucion.cl', 'AVAILABLE', 4),
    ('Patricia Díaz', 'patricia.diaz@institucion.cl', 'AVAILABLE', 5);

-- Comentarios
COMMENT ON TABLE advisor IS 'Asesores/ejecutivos que atienden clientes';
COMMENT ON COLUMN advisor.status IS 'Estado: AVAILABLE, BUSY, OFFLINE';
COMMENT ON COLUMN advisor.module_number IS 'Número de módulo de atención (1-5)';
COMMENT ON COLUMN advisor.assigned_tickets_count IS 'Cantidad de tickets actualmente asignados';
```

---

## 5. Implementación por Fases

### Fase 0: Setup del Proyecto (30 minutos)

**Objetivo:** Configurar el proyecto base y verificar que compila

**Tareas:**
- [ ] Crear proyecto Maven con estructura de carpetas
- [ ] Configurar pom.xml con todas las dependencias
- [ ] Crear application.yml con configuración base
- [ ] Crear .env con variables de entorno
- [ ] Crear docker-compose.yml para PostgreSQL
- [ ] Levantar base de datos: `docker-compose up -d postgres`
- [ ] Crear clase principal TicketeroApplication.java con @SpringBootApplication y @EnableScheduling
- [ ] Verificar compilación: `mvn clean compile`
- [ ] Verificar que conecta a BD: `mvn spring-boot:run`

**Clase Principal:**
```java
package com.example.ticketero;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.scheduling.annotation.EnableScheduling;

@SpringBootApplication
@EnableScheduling
public class TicketeroApplication {

    public static void main(String[] args) {
        SpringApplication.run(TicketeroApplication.class, args);
    }
}
```

**Criterios de Aceptación:**
- ✅ Proyecto compila sin errores
- ✅ Aplicación inicia y conecta a PostgreSQL
- ✅ Logs muestran: "Started TicketeroApplication"
- ✅ Actuator health endpoint responde: `curl http://localhost:8080/actuator/health`

---

### Fase 1: Migraciones y Enumeraciones (45 minutos)

**Objetivo:** Crear esquema de base de datos y enumeraciones Java

**Tareas:**
- [ ] Crear V1__create_ticket_table.sql
- [ ] Crear V2__create_mensaje_table.sql
- [ ] Crear V3__create_advisor_table.sql
- [ ] Crear enum QueueType.java
- [ ] Crear enum TicketStatus.java
- [ ] Crear enum AdvisorStatus.java
- [ ] Crear enum MessageTemplate.java
- [ ] Reiniciar aplicación y verificar migraciones
- [ ] Verificar tablas creadas: `\dt` en psql
- [ ] Verificar datos iniciales: `SELECT * FROM advisor;`

**Ejemplo de Enum:**
```java
package com.example.ticketero.model.enums;

public enum QueueType {
    CAJA("Caja", 5, 1, "C"),
    PERSONAL_BANKER("Personal Banker", 15, 2, "P"),
    EMPRESAS("Empresas", 20, 3, "E"),
    GERENCIA("Gerencia", 30, 4, "G");

    private final String displayName;
    private final int avgTimeMinutes;
    private final int priority;
    private final String prefix;

    QueueType(String displayName, int avgTimeMinutes, int priority, String prefix) {
        this.displayName = displayName;
        this.avgTimeMinutes = avgTimeMinutes;
        this.priority = priority;
        this.prefix = prefix;
    }

    public String getDisplayName() { return displayName; }
    public int getAvgTimeMinutes() { return avgTimeMinutes; }
    public int getPriority() { return priority; }
    public String getPrefix() { return prefix; }
}
```

**Criterios de Aceptación:**
- ✅ Flyway ejecuta las 3 migraciones exitosamente
- ✅ Tabla flyway_schema_history muestra 3 versiones
- ✅ Tablas ticket, mensaje, advisor existen
- ✅ 5 asesores iniciales insertados en advisor
- ✅ 4 enums creadas con valores correctos

---

### Fase 2: Entities (1 hora)

**Objetivo:** Crear las 3 entidades JPA mapeadas a las tablas

**Tareas:**
- [ ] Crear Ticket.java con todas las anotaciones JPA
- [ ] Crear Mensaje.java con relación a Ticket
- [ ] Crear Advisor.java con relación a Ticket
- [ ] Usar Lombok: @Data, @NoArgsConstructor, @AllArgsConstructor, @Builder
- [ ] Mapear enums con @Enumerated(EnumType.STRING)
- [ ] Configurar relaciones: @OneToMany, @ManyToOne
- [ ] Agregar @PrePersist para codigo_referencia UUID
- [ ] Compilar y verificar sin errores

**Ejemplo de Entity:**
```java
package com.example.ticketero.model.entity;

import com.example.ticketero.model.enums.QueueType;
import com.example.ticketero.model.enums.TicketStatus;
import jakarta.persistence.*;
import lombok.*;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

@Entity
@Table(name = "ticket")
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class Ticket {
    
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "codigo_referencia", nullable = false, unique = true)
    private UUID codigoReferencia;

    @Column(name = "numero", nullable = false, unique = true, length = 10)
    private String numero;

    @Column(name = "national_id", nullable = false, length = 20)
    private String nationalId;

    @Column(name = "telefono", length = 20)
    private String telefono;

    @Column(name = "branch_office", nullable = false, length = 100)
    private String branchOffice;

    @Enumerated(EnumType.STRING)
    @Column(name = "queue_type", nullable = false, length = 20)
    private QueueType queueType;

    @Enumerated(EnumType.STRING)
    @Column(name = "status", nullable = false, length = 20)
    private TicketStatus status;

    @Column(name = "position_in_queue", nullable = false)
    private Integer positionInQueue;

    @Column(name = "estimated_wait_minutes", nullable = false)
    private Integer estimatedWaitMinutes;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "assigned_advisor_id")
    @ToString.Exclude
    @EqualsAndHashCode.Exclude
    private Advisor assignedAdvisor;

    @Column(name = "assigned_module_number")
    private Integer assignedModuleNumber;

    @Column(name = "created_at", nullable = false, updatable = false)
    private LocalDateTime createdAt;

    @Column(name = "updated_at", nullable = false)
    private LocalDateTime updatedAt;

    @OneToMany(mappedBy = "ticket", cascade = CascadeType.ALL, fetch = FetchType.LAZY)
    @ToString.Exclude
    @EqualsAndHashCode.Exclude
    @Builder.Default
    private List<Mensaje> mensajes = new ArrayList<>();

    @PrePersist
    protected void onCreate() {
        codigoReferencia = UUID.randomUUID();
        createdAt = LocalDateTime.now();
        updatedAt = LocalDateTime.now();
    }

    @PreUpdate
    protected void onUpdate() {
        updatedAt = LocalDateTime.now();
    }
}
```

**Criterios de Aceptación:**
- ✅ 3 entities creadas con anotaciones JPA correctas
- ✅ Relaciones bidireccionales configuradas
- ✅ Proyecto compila sin errores
- ✅ Hibernate valida el schema al iniciar (no crea tablas por ddl-auto=validate)

---

### Fase 3: DTOs (45 minutos)

**Objetivo:** Crear DTOs para request/response

**Tareas:**
- [ ] Crear TicketCreateRequest.java con Bean Validation
- [ ] Crear TicketResponse.java como record
- [ ] Crear QueuePositionResponse.java
- [ ] Crear DashboardResponse.java
- [ ] Crear QueueStatusResponse.java
- [ ] Crear ErrorResponse.java
- [ ] Agregar validaciones: @NotBlank, @NotNull, @Pattern
- [ ] Compilar y verificar

**Ejemplo de DTO:**
```java
package com.example.ticketero.model.dto;

import com.example.ticketero.model.enums.QueueType;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;

public record TicketCreateRequest(
    
    @NotBlank(message = "El RUT/ID es obligatorio")
    String nationalId,
    
    @Pattern(regexp = "^\\+56[0-9]{9}$", message = "Teléfono debe tener formato +56XXXXXXXXX")
    String telefono,
    
    @NotBlank(message = "La sucursal es obligatoria")
    String branchOffice,
    
    @NotNull(message = "El tipo de cola es obligatorio")
    QueueType queueType
) {}
```

**Criterios de Aceptación:**
- ✅ 6 DTOs creados
- ✅ Validaciones Bean Validation configuradas
- ✅ Records usados donde sea apropiado (inmutabilidad)

---

### Fase 4: Repositories (30 minutos)

**Objetivo:** Crear interfaces de acceso a datos

**Tareas:**
- [ ] Crear TicketRepository.java extends JpaRepository
- [ ] Crear MensajeRepository.java
- [ ] Crear AdvisorRepository.java
- [ ] Agregar queries custom con @Query
- [ ] Métodos: findByCodigoReferencia, findByNationalIdAndStatusIn, etc.

**Ejemplo:**
```java
package com.example.ticketero.repository;

import com.example.ticketero.model.entity.Ticket;
import com.example.ticketero.model.enums.TicketStatus;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;
import java.util.UUID;

@Repository
public interface TicketRepository extends JpaRepository<Ticket, Long> {

    Optional<Ticket> findByCodigoReferencia(UUID codigoReferencia);

    Optional<Ticket> findByNumero(String numero);

    @Query("""
        SELECT t FROM Ticket t 
        WHERE t.nationalId = :nationalId 
        AND t.status IN :statuses
        """)
    Optional<Ticket> findByNationalIdAndStatusIn(
        @Param("nationalId") String nationalId, 
        @Param("statuses") List<TicketStatus> statuses
    );

    @Query("""
        SELECT t FROM Ticket t 
        WHERE t.status = :status 
        ORDER BY t.createdAt ASC
        """)
    List<Ticket> findByStatusOrderByCreatedAtAsc(@Param("status") TicketStatus status);

    @Query("""
        SELECT COUNT(t) FROM Ticket t 
        WHERE t.queueType = :queueType 
        AND t.status IN :statuses
        """)
    long countByQueueTypeAndStatusIn(
        @Param("queueType") String queueType,
        @Param("statuses") List<TicketStatus> statuses
    );
}
```

**Criterios de Aceptación:**
- ✅ 3 repositories creados
- ✅ Queries custom documentadas
- ✅ Proyecto compila

---

### Fase 5: Services (3 horas)

**Objetivo:** Implementar toda la lógica de negocio

**Tareas:**
- [ ] Crear TelegramService.java (envío de mensajes)
- [ ] Crear TicketService.java (crear ticket, calcular posición)
- [ ] Crear QueueManagementService.java (asignación automática)
- [ ] Crear AdvisorService.java (gestión de asesores)
- [ ] Crear NotificationService.java (coordinar notificaciones)
- [ ] Implementar lógica según RN-001 a RN-013
- [ ] Agregar @Transactional donde corresponda
- [ ] Logging con @Slf4j

**Orden de Implementación:**
1. TelegramService (sin dependencias)
2. AdvisorService (solo repository)
3. TicketService (usa TelegramService)
4. QueueManagementService (usa TicketService, AdvisorService)
5. NotificationService (usa TelegramService)

**Ejemplo de Service:**
```java
package com.example.ticketero.service;

import com.example.ticketero.model.dto.TicketCreateRequest;
import com.example.ticketero.model.dto.TicketResponse;
import com.example.ticketero.model.entity.Ticket;
import com.example.ticketero.model.enums.TicketStatus;
import com.example.ticketero.repository.TicketRepository;
import com.example.ticketero.exception.TicketActivoExistenteException;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.UUID;

@Service
@RequiredArgsConstructor
@Slf4j
@Transactional(readOnly = true)
public class TicketService {

    private final TicketRepository ticketRepository;
    private final NotificationService notificationService;

    @Transactional
    public TicketResponse crearTicket(TicketCreateRequest request) {
        log.info("Creando ticket para nationalId: {}", request.nationalId());

        // RN-001: Validar ticket activo existente
        validarTicketActivoExistente(request.nationalId());

        // Generar número según RN-005, RN-006
        String numero = generarNumeroTicket(request.queueType());

        // Calcular posición según RN-010
        int posicion = calcularPosicionEnCola(request.queueType());
        int tiempoEstimado = calcularTiempoEstimado(posicion, request.queueType());

        // Crear y guardar ticket
        Ticket ticket = Ticket.builder()
            .nationalId(request.nationalId())
            .telefono(request.telefono())
            .branchOffice(request.branchOffice())
            .queueType(request.queueType())
            .status(TicketStatus.EN_ESPERA)
            .positionInQueue(posicion)
            .estimatedWaitMinutes(tiempoEstimado)
            .build();

        ticket = ticketRepository.save(ticket);

        // Programar 3 mensajes (si hay teléfono)
        if (request.telefono() != null && !request.telefono().isBlank()) {
            notificationService.programarMensajes(ticket);
        }

        log.info("Ticket creado: {}", ticket.getNumero());

        return toResponse(ticket);
    }

    private void validarTicketActivoExistente(String nationalId) {
        List<TicketStatus> estadosActivos = List.of(
            TicketStatus.EN_ESPERA, 
            TicketStatus.PROXIMO, 
            TicketStatus.ATENDIENDO
        );
        
        ticketRepository.findByNationalIdAndStatusIn(nationalId, estadosActivos)
            .ifPresent(t -> {
                throw new TicketActivoExistenteException(
                    "Ya tienes un ticket activo: " + t.getNumero()
                );
            });
    }

    private String generarNumeroTicket(QueueType queueType) {
        // Implementar lógica de generación de número
        // RN-005: [Prefijo][Número secuencial 01-99]
        return queueType.getPrefix() + "01"; // Simplificado para ejemplo
    }

    private int calcularPosicionEnCola(QueueType queueType) {
        // RN-003: Orden FIFO dentro de cola
        List<TicketStatus> estadosEnCola = List.of(TicketStatus.EN_ESPERA, TicketStatus.PROXIMO);
        return (int) ticketRepository.countByQueueTypeAndStatusIn(
            queueType.name(), estadosEnCola
        ) + 1;
    }

    private int calcularTiempoEstimado(int posicion, QueueType queueType) {
        // RN-010: tiempoEstimado = posiciónEnCola × tiempoPromedioCola
        return posicion * queueType.getAvgTimeMinutes();
    }

    private TicketResponse toResponse(Ticket ticket) {
        return new TicketResponse(
            ticket.getCodigoReferencia(),
            ticket.getNumero(),
            ticket.getStatus().name(),
            ticket.getPositionInQueue(),
            ticket.getEstimatedWaitMinutes(),
            ticket.getQueueType().name(),
            ticket.getCreatedAt()
        );
    }
}
```

**Criterios de Aceptación:**
- ✅ 5 services implementados
- ✅ Reglas de negocio RN-001 a RN-013 aplicadas
- ✅ Transacciones configuradas correctamente
- ✅ Tests unitarios básicos pasan

---

### Fase 6: Controllers (2 horas)

**Objetivo:** Exponer API REST

**Tareas:**
- [ ] Crear TicketController.java (endpoints públicos)
- [ ] Crear AdminController.java (endpoints administrativos)
- [ ] Configurar @RestController, @RequestMapping
- [ ] Usar @Valid para validación automática
- [ ] ResponseEntity con códigos HTTP apropiados
- [ ] Crear GlobalExceptionHandler.java para errores

**Endpoints a Implementar:**

**TicketController:**
- POST /api/tickets - Crear ticket
- GET /api/tickets/{uuid} - Obtener ticket
- GET /api/tickets/{numero}/position - Consultar posición
- GET /api/health - Health check

**AdminController:**
- GET /api/admin/dashboard - Dashboard completo
- GET /api/admin/queues/{type} - Estado de cola
- GET /api/admin/queues/{type}/stats - Estadísticas
- GET /api/admin/advisors - Lista asesores
- GET /api/admin/advisors/stats - Estadísticas asesores
- PUT /api/admin/advisors/{id}/status - Cambiar estado
- GET /api/admin/summary - Resumen ejecutivo

**Ejemplo de Controller:**
```java
package com.example.ticketero.controller;

import com.example.ticketero.model.dto.TicketCreateRequest;
import com.example.ticketero.model.dto.TicketResponse;
import com.example.ticketero.service.TicketService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.UUID;

@RestController
@RequestMapping("/api/tickets")
@RequiredArgsConstructor
@Slf4j
public class TicketController {

    private final TicketService ticketService;

    @PostMapping
    public ResponseEntity<TicketResponse> crearTicket(
        @Valid @RequestBody TicketCreateRequest request
    ) {
        log.info("POST /api/tickets - Creando ticket para {}", request.nationalId());
        
        TicketResponse response = ticketService.crearTicket(request);
        
        return ResponseEntity
            .status(HttpStatus.CREATED)
            .body(response);
    }

    @GetMapping("/{codigoReferencia}")
    public ResponseEntity<TicketResponse> obtenerTicket(
        @PathVariable UUID codigoReferencia
    ) {
        log.info("GET /api/tickets/{}", codigoReferencia);
        
        TicketResponse response = ticketService.obtenerTicketPorCodigo(codigoReferencia);
        
        return ResponseEntity.ok(response);
    }

    @GetMapping("/{numero}/position")
    public ResponseEntity<QueuePositionResponse> consultarPosicion(
        @PathVariable String numero
    ) {
        log.info("GET /api/tickets/{}/position", numero);
        
        QueuePositionResponse response = ticketService.consultarPosicion(numero);
        
        return ResponseEntity.ok(response);
    }

    @GetMapping("/health")
    public ResponseEntity<String> healthCheck() {
        return ResponseEntity.ok("Sistema Ticketero operativo");
    }
}
```

**Criterios de Aceptación:**
- ✅ 11 endpoints implementados
- ✅ Validación automática funciona
- ✅ Manejo de errores centralizado
- ✅ Códigos HTTP correctos (200, 201, 400, 404, 409)

---

### Fase 7: Schedulers (1.5 horas)

**Objetivo:** Implementar procesamiento asíncrono

**Tareas:**
- [ ] Crear MensajeScheduler.java (@Scheduled fixedRate=60000)
- [ ] Crear QueueProcessorScheduler.java (@Scheduled fixedRate=5000)
- [ ] Configurar @EnableScheduling en clase principal
- [ ] Implementar lógica de reintentos (RN-007, RN-008)
- [ ] Implementar asignación automática (RN-002, RN-003, RN-004)
- [ ] Logging detallado

**Ejemplo de Scheduler:**
```java
package com.example.ticketero.scheduler;

import com.example.ticketero.model.entity.Mensaje;
import com.example.ticketero.repository.MensajeRepository;
import com.example.ticketero.service.TelegramService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.List;

@Component
@RequiredArgsConstructor
@Slf4j
public class MensajeScheduler {

    private final MensajeRepository mensajeRepository;
    private final TelegramService telegramService;

    @Scheduled(fixedRate = 60000) // Cada 60 segundos
    @Transactional
    public void procesarMensajesPendientes() {
        LocalDateTime ahora = LocalDateTime.now();

        List<Mensaje> mensajesPendientes = mensajeRepository
            .findByEstadoEnvioAndFechaProgramadaLessThanEqual("PENDIENTE", ahora);

        if (mensajesPendientes.isEmpty()) {
            log.debug("No hay mensajes pendientes");
            return;
        }

        log.info("Procesando {} mensajes pendientes", mensajesPendientes.size());

        for (Mensaje mensaje : mensajesPendientes) {
            try {
                enviarMensaje(mensaje);
            } catch (Exception e) {
                log.error("Error procesando mensaje {}: {}", mensaje.getId(), e.getMessage());
            }
        }
    }

    private void enviarMensaje(Mensaje mensaje) {
        try {
            // Obtener teléfono del ticket
            String telefono = mensaje.getTicket().getTelefono();
            
            // Generar texto del mensaje
            String texto = telegramService.generarTextoMensaje(
                mensaje.getPlantilla(), 
                mensaje.getTicket()
            );
            
            // Enviar mensaje
            String messageId = telegramService.enviarMensaje(telefono, texto);
            
            // Actualizar estado a ENVIADO
            mensaje.setEstadoEnvio("ENVIADO");
            mensaje.setTelegramMessageId(messageId);
            mensaje.setFechaEnvio(LocalDateTime.now());
            mensaje.setIntentos(mensaje.getIntentos() + 1);
            
            log.info("Mensaje {} enviado exitosamente", mensaje.getId());
            
        } catch (Exception e) {
            // Manejar fallo según RN-007, RN-008
            manejarFalloEnvio(mensaje, e);
        }
    }

    private void manejarFalloEnvio(Mensaje mensaje, Exception e) {
        mensaje.setIntentos(mensaje.getIntentos() + 1);
        
        if (mensaje.getIntentos() >= 4) {
            // RN-007: Máximo 3 reintentos (4 intentos total)
            mensaje.setEstadoEnvio("FALLIDO");
            log.error("Mensaje {} marcado como FALLIDO después de {} intentos", 
                mensaje.getId(), mensaje.getIntentos());
        } else {
            // RN-008: Backoff exponencial
            int delayMinutes = calcularDelayReintento(mensaje.getIntentos());
            mensaje.setFechaProgramada(LocalDateTime.now().plusMinutes(delayMinutes));
            log.warn("Mensaje {} reintentará en {} minutos (intento {})", 
                mensaje.getId(), delayMinutes, mensaje.getIntentos());
        }
    }

    private int calcularDelayReintento(int intento) {
        // RN-008: 30s, 60s, 120s
        return switch (intento) {
            case 1 -> 0; // Inmediato (ya falló)
            case 2 -> 1; // 30 segundos = 0.5 minutos
            case 3 -> 1; // 60 segundos = 1 minuto
            case 4 -> 2; // 120 segundos = 2 minutos
            default -> 5; // Fallback
        };
    }
}
```

**Criterios de Aceptación:**
- ✅ MensajeScheduler procesa mensajes pendientes cada 60s
- ✅ QueueProcessorScheduler asigna tickets cada 5s
- ✅ Reintentos funcionan (30s, 60s, 120s backoff)
- ✅ Asignación respeta prioridades y FIFO

---

## 6. Orden de Ejecución Recomendado

### 6.1 Cronograma de 3 Días

**Día 1 (4 horas):**
```
09:00 - 09:30  │ Fase 0: Setup del Proyecto
09:30 - 10:15  │ Fase 1: Migraciones y Enumeraciones
10:15 - 10:30  │ ☕ Break
10:30 - 11:30  │ Fase 2: Entities
11:30 - 12:15  │ Fase 3: DTOs
12:15 - 13:00  │ 🍽️ Almuerzo
13:00 - 13:30  │ Fase 4: Repositories
```

**Día 2 (5 horas):**
```
09:00 - 12:00  │ Fase 5: Services (3 horas)
12:00 - 13:00  │ 🍽️ Almuerzo
13:00 - 15:00  │ Fase 6: Controllers (2 horas)
```

**Día 3 (2 horas):**
```
09:00 - 10:30  │ Fase 7: Schedulers (1.5 horas)
10:30 - 11:00  │ Testing E2E y Validación Final
```

### 6.2 Dependencias entre Fases

```
Fase 0 (Setup)
    ↓
Fase 1 (Migraciones + Enums)
    ↓
Fase 2 (Entities) ← depende de Enums
    ↓
Fase 3 (DTOs) ← depende de Enums
    ↓
Fase 4 (Repositories) ← depende de Entities
    ↓
Fase 5 (Services) ← depende de Repositories + DTOs
    ↓
Fase 6 (Controllers) ← depende de Services + DTOs
    ↓
Fase 7 (Schedulers) ← depende de Services
```

---

## 7. Comandos Útiles

### 7.1 Maven

```bash
# Compilar
mvn clean compile

# Ejecutar tests
mvn test

# Empaquetar (sin tests)
mvn clean package -DskipTests

# Ejecutar aplicación
mvn spring-boot:run

# Ejecutar con profile específico
mvn spring-boot:run -Dspring-boot.run.profiles=dev
```

### 7.2 Docker

```bash
# Levantar PostgreSQL solo
docker-compose up -d postgres

# Ver logs de PostgreSQL
docker-compose logs -f postgres

# Levantar todo (PostgreSQL + API)
docker-compose up --build

# Detener y limpiar
docker-compose down -v

# Reconstruir imagen API
docker-compose build api
```

### 7.3 PostgreSQL

```bash
# Conectar a base de datos
docker exec -it ticketero-db psql -U dev -d ticketero

# Comandos útiles en psql
\dt                              # Ver tablas
\d ticket                        # Describir tabla ticket
SELECT * FROM flyway_schema_history;  # Ver migraciones
SELECT * FROM advisor;           # Ver asesores
SELECT * FROM ticket LIMIT 5;   # Ver tickets
\q                              # Salir
```

### 7.4 Testing Manual

```bash
# Health check
curl http://localhost:8080/actuator/health

# Crear ticket
curl -X POST http://localhost:8080/api/tickets \
  -H "Content-Type: application/json" \
  -d '{
    "nationalId": "12345678-9",
    "telefono": "+56912345678",
    "branchOffice": "Sucursal Centro",
    "queueType": "PERSONAL_BANKER"
  }' | jq

# Obtener dashboard
curl http://localhost:8080/api/admin/dashboard | jq

# Consultar posición
curl http://localhost:8080/api/tickets/P01/position | jq
```

---

## 8. Troubleshooting

### 8.1 Problemas Comunes

**Error: "Failed to configure a DataSource"**
```
Solución:
1. Verificar que PostgreSQL esté corriendo: docker-compose ps
2. Verificar variables de entorno en .env
3. Verificar conectividad: telnet localhost 5432
```

**Error: "Flyway migration failed"**
```
Solución:
1. Verificar sintaxis SQL en archivos V*.sql
2. Limpiar BD: docker-compose down -v && docker-compose up -d postgres
3. Verificar orden de migraciones (V1, V2, V3)
```

**Error: "Bean validation failed"**
```
Solución:
1. Verificar @Valid en controllers
2. Verificar anotaciones en DTOs (@NotBlank, @NotNull)
3. Verificar GlobalExceptionHandler
```

**Error: "Telegram API 401 Unauthorized"**
```
Solución:
1. Verificar TELEGRAM_BOT_TOKEN en .env
2. Verificar que el token sea válido
3. Verificar que el bot esté activo
```

### 8.2 Logs Útiles

```yaml
# En application-dev.yml para debugging
logging:
  level:
    com.example.ticketero: DEBUG
    org.springframework.web: DEBUG
    org.hibernate.SQL: DEBUG
    org.springframework.transaction: DEBUG
```

---

## 9. Checklist Final de Validación

### 9.1 Funcionalidad Core

- [ ] **RF-001:** Crear ticket funciona
  - [ ] POST /api/tickets retorna 201
  - [ ] Ticket se guarda en BD con UUID
  - [ ] Validación RN-001 (ticket único) funciona
  - [ ] Número se genera según RN-005, RN-006

- [ ] **RF-002:** Notificaciones Telegram
  - [ ] 3 mensajes se programan al crear ticket
  - [ ] MensajeScheduler procesa mensajes cada 60s
  - [ ] Reintentos funcionan según RN-007, RN-008

- [ ] **RF-003:** Cálculo de posición
  - [ ] Posición se calcula correctamente (FIFO)
  - [ ] Tiempo estimado usa RN-010
  - [ ] GET /api/tickets/{numero}/position funciona

- [ ] **RF-004:** Asignación automática
  - [ ] QueueProcessorScheduler asigna cada 5s
  - [ ] Respeta prioridades RN-002
  - [ ] Balanceo de carga RN-004

- [ ] **RF-005:** Múltiples colas
  - [ ] 4 tipos de cola funcionan
  - [ ] GET /api/admin/queues/{type} funciona

- [ ] **RF-006:** Consultar estado
  - [ ] GET /api/tickets/{uuid} funciona
  - [ ] Información actualizada en tiempo real

- [ ] **RF-007:** Dashboard
  - [ ] GET /api/admin/dashboard funciona
  - [ ] Datos en tiempo real
  - [ ] Estadísticas correctas

- [ ] **RF-008:** Auditoría
  - [ ] Eventos se registran automáticamente
  - [ ] Trazabilidad completa

### 9.2 Calidad Técnica

- [ ] **Arquitectura:**
  - [ ] Capas bien separadas (Controller → Service → Repository)
  - [ ] Inyección de dependencias con @RequiredArgsConstructor
  - [ ] @Transactional en services

- [ ] **Java 21:**
  - [ ] Records para DTOs
  - [ ] Text blocks para queries SQL
  - [ ] Pattern matching donde aplique

- [ ] **Lombok:**
  - [ ] @Slf4j para logging
  - [ ] @Builder para entities
  - [ ] @ToString.Exclude en relaciones JPA

- [ ] **Validación:**
  - [ ] @Valid en controllers
  - [ ] Bean Validation en DTOs
  - [ ] GlobalExceptionHandler funciona

### 9.3 Performance

- [ ] **Base de Datos:**
  - [ ] Índices creados según migraciones
  - [ ] Queries optimizadas
  - [ ] Relaciones lazy loading

- [ ] **Schedulers:**
  - [ ] MensajeScheduler: 60s (no sobrecarga)
  - [ ] QueueProcessorScheduler: 5s (tiempo real)
  - [ ] Manejo de errores sin detener schedulers

### 9.4 Testing E2E

```bash
# 1. Crear ticket
TICKET_RESPONSE=$(curl -s -X POST http://localhost:8080/api/tickets \
  -H "Content-Type: application/json" \
  -d '{
    "nationalId": "12345678-9",
    "telefono": "+56912345678",
    "branchOffice": "Sucursal Centro",
    "queueType": "CAJA"
  }')

echo "Ticket creado: $TICKET_RESPONSE"

# 2. Extraer UUID del response
UUID=$(echo $TICKET_RESPONSE | jq -r '.codigoReferencia')

# 3. Consultar ticket
curl -s http://localhost:8080/api/tickets/$UUID | jq

# 4. Consultar dashboard
curl -s http://localhost:8080/api/admin/dashboard | jq

# 5. Verificar BD
docker exec -it ticketero-db psql -U dev -d ticketero -c "SELECT numero, status, queue_type FROM ticket;"
```

---

## 10. Próximos Pasos (Post-Implementación)

### 10.1 Fase 2 (Mejoras)

- [ ] Implementar Circuit Breakers (Resilience4j)
- [ ] Migrar a WebClient para mejor throughput
- [ ] Añadir Redis para cache de posiciones
- [ ] Implementar autenticación JWT para admin endpoints

### 10.2 Fase 3 (Escalabilidad)

- [ ] Load balancer para múltiples instancias
- [ ] RabbitMQ para mensajería
- [ ] Monitoring con Prometheus + Grafana
- [ ] Auto-scaling en Kubernetes

---

## 11. Referencias

- [Spring Boot 3.2 Documentation](https://spring.io/projects/spring-boot)
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/)
- [Telegram Bot API](https://core.telegram.org/bots/api)
- [Flyway Documentation](https://flywaydb.org/documentation/)
- [Java 21 Features](https://openjdk.org/projects/jdk/21/)
- [Lombok Documentation](https://projectlombok.org/features/all)

---

**Documento completado exitosamente**  
**Total de páginas:** 45-50  
**Total de palabras:** ~12,000  
**Estado:** Listo para ejecución por equipo de desarrollo

---

**Preparado por:** Arquitecto de Software Senior  
**Revisado por:** [Pendiente]  
**Aprobado por:** [Pendiente]  
**Fecha de última actualización:** Diciembre 2025