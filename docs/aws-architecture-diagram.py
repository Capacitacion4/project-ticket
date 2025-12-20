from diagrams import Diagram, Cluster, Edge
from diagrams.aws.compute import ECS, Fargate
from diagrams.aws.database import RDS, ElasticacheForRedis
from diagrams.aws.network import ELB, CloudFront, APIGateway, VPC
from diagrams.aws.security import IAM, SecretsManager
from diagrams.aws.integration import SQS, SNS
from diagrams.aws.analytics import CloudwatchLogs, Cloudwatch
from diagrams.aws.general import User
from diagrams.aws.storage import S3
from diagrams.onprem.client import Users
from diagrams.saas.chat import Telegram

# Configuración del diagrama
with Diagram("Sistema de Gestión de Tickets - Arquitectura AWS", 
             filename="docs/ticketing-system-architecture", 
             direction="LR",
             show=False):
    
    # Usuario iniciando solicitud
    cliente = User("Cliente en Sucursal")
    supervisor = User("Supervisor")
    
    # Capa de entrega de contenido
    with Cluster("Capa de Presentación"):
        cloudfront = CloudFront("Distribución de Contenido")
        alb = ELB("Application Load Balancer")
    
    # API Gateway para enrutamiento
    api_gateway = APIGateway("Enrutamiento de APIs")
    
    # Capa de aplicación
    with Cluster("Capa de Aplicación"):
        with Cluster("VPC - Zona Privada"):
            # Contenedores de aplicación
            app_cluster = ECS("ECS Cluster")
            fargate_tasks = [
                Fargate("Ticket Service"),
                Fargate("Queue Manager"),
                Fargate("Notification Service")
            ]
    
    # Capa de datos
    with Cluster("Capa de Persistencia"):
        # Base de datos principal
        postgres_rds = RDS("PostgreSQL\n(Datos Principales)")
        
        # Cache para performance
        redis_cache = ElasticacheForRedis("Redis Cache\n(Sesiones & Colas)")
    
    # Servicios de integración
    with Cluster("Servicios de Integración"):
        # Cola de mensajes para notificaciones
        notification_queue = SQS("Cola de Notificaciones")
        
        # SNS para distribución de eventos
        event_sns = SNS("Eventos del Sistema")
    
    # Servicios externos
    telegram_api = Telegram("Telegram Bot API")
    
    # Servicios de seguridad y configuración
    with Cluster("Seguridad y Configuración"):
        secrets = SecretsManager("Credenciales\n(Telegram Token)")
        iam = IAM("Control de Acceso")
    
    # Monitoreo y observabilidad
    with Cluster("Observabilidad"):
        cloudwatch = Cloudwatch("Métricas del Sistema")
        logs = CloudwatchLogs("Logs Centralizados")
        s3_backup = S3("Backup de Auditoría")
    
    # Definir conexiones con flujo de izquierda a derecha
    cliente >> cloudfront >> alb >> api_gateway
    
    # Conexiones a servicios de aplicación
    api_gateway >> app_cluster
    app_cluster >> fargate_tasks
    
    # Conexiones a datos
    fargate_tasks >> postgres_rds
    fargate_tasks >> redis_cache
    
    # Flujo de notificaciones
    fargate_tasks >> notification_queue >> telegram_api
    fargate_tasks >> event_sns
    
    # Supervisor accede al dashboard
    supervisor >> cloudfront
    
    # Conexiones de seguridad
    fargate_tasks >> secrets
    app_cluster >> iam
    
    # Conexiones de monitoreo
    fargate_tasks >> cloudwatch
    fargate_tasks >> logs
    logs >> s3_backup
    
    # Estilos de líneas (ortogonales por defecto en diagrams)
    # Las conexiones se manejan automáticamente con el estilo ortogonal