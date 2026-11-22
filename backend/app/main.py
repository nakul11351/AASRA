import logging
import time
from contextlib import asynccontextmanager
from app.routes.logistics import router as logistics_router
from app.routes.health import router as health_router
from app.routes.admin import router as admin_router
from app.routes.logistics import router as logistics_router

from app.routes.delivery import router as delivery_router

from app.routes.tracking import router as tracking_router

from app.routes.notifications import router as notifications_router

from app.routes.workflow import router as workflow_router
from app.routes.delivery import router as delivery_router

from app.routes.tracking import router as tracking_router

from app.routes.notifications import router as notifications_router

from app.routes.workflow import router as workflow_router
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse

from app.database import initialize_database, close_database

# Existing AASRA routers
from app.routes import patients, ambulances, emergencies, auth

# Days 11–15 routers
from app.routes.dispatch import router as dispatch_router

from app.routes.blood_banks import router as blood_banks_router
from app.routes.operations import router as operations_router

# OpenStreetMap routing
from app.routes.maps import router as maps_router

# bed.live API
from app.routes.bed_live import router as bed_live_router

from app.routes.eta import router as eta_router

from app.routes.weather import router as weather_router
# --------------------------------------------------
# LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger("aasra")


# --------------------------------------------------
# DATABASE LIFESPAN
# --------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Starting AASRA backend")

    await initialize_database()

    yield

    await close_database()

    logger.info("AASRA backend stopped")


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="AASRA Emergency Response API",
    description="Smart Emergency Medical Logistics Platform",
    version="2.0.0",
    lifespan=lifespan,
    docs_url=None,
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)


# --------------------------------------------------
# CUSTOM SWAGGER UI
# --------------------------------------------------

@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui():

    response = get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title="AASRA API Documentation",
        swagger_ui_parameters={
            "defaultModelsExpandDepth": -1,
            "displayRequestDuration": True
        }
    )

    html = response.body.decode("utf-8")

    html = html.replace(
        "</head>",
        """
        <style>
            .topbar {
                display: none !important;
            }
        </style>
        </head>
        """
    )

    return HTMLResponse(content=html)


# --------------------------------------------------
# CORS CONFIGURATION
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# --------------------------------------------------
# REQUEST LOGGING MIDDLEWARE
# --------------------------------------------------

@app.middleware("http")
async def request_logging(request: Request, call_next):

    start_time = time.time()

    response = await call_next(request)

    duration = time.time() - start_time

    logger.info(
        "%s %s %s %.4fs",
        request.method,
        request.url.path,
        response.status_code,
        duration
    )

    return response


# --------------------------------------------------
# EXISTING AASRA ROUTERS
# --------------------------------------------------

app.include_router(auth.router)
app.include_router(patients.router)
app.include_router(ambulances.router)
app.include_router(emergencies.router)
app.include_router(eta_router)
app.include_router(weather_router)
app.include_router(health_router)
app.include_router(admin_router)
app.include_router(logistics_router)

app.include_router(delivery_router)

app.include_router(tracking_router)

app.include_router(notifications_router)

app.include_router(workflow_router)
# --------------------------------------------------
# DAYS 11–15 ROUTERS
# --------------------------------------------------

app.include_router(dispatch_router)
app.include_router(blood_banks_router)
app.include_router(operations_router)

app.include_router(logistics_router)

app.include_router(delivery_router)

app.include_router(tracking_router)

app.include_router(notifications_router)

app.include_router(workflow_router)
# --------------------------------------------------
# OPENSTREETMAP ROUTING
# --------------------------------------------------

app.include_router(maps_router)
app.include_router(bed_live_router)


# --------------------------------------------------
# ROOT ENDPOINT
# --------------------------------------------------

@app.get("/")
async def root():

    return {
        "project": "AASRA",
        "version": "2.0.0",
        "message": "Emergency Response System Running",
        "mapping": "OpenStreetMap",
        "routing": "OSRM"
    }


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
async def health():

    return {
        "status": "healthy",
        "service": "AASRA Backend"
    }
