from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
import models

from routes.users import router as user_router
from routes.scans import router as scan_router
from routes.saved_foods import router as saved_foods_router
from routes.products import router as products_router
from routes.consumption import router as consumption_router
from routes.feedback import router as feedback_router

# Ensure all database tables exist
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="FoodLens API",
    description="AI-powered food intelligence platform",
    version="1.0.0"
)

# --------------------------------------------------
# CORS
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------------------------------------
# Routes
# --------------------------------------------------

app.include_router(user_router)
app.include_router(scan_router)
app.include_router(saved_foods_router)
app.include_router(products_router)
app.include_router(consumption_router)
app.include_router(feedback_router)


@app.get("/")
def root():
    return {
        "message": "FoodLens API is running",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }