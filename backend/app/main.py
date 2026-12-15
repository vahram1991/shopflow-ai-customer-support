from fastapi import FastAPI

from app.core.config import settings
from app.api.orders import router as orders_router
from app.api.auth import router as auth_router
from app.api.refunds import router as refunds_router
from app.api.knowledge import router as knowledge_router
from app.api.agent import router as agent_router
from fastapi.middleware.cors import CORSMiddleware
from app.api.support import router as support_router


app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    description="AI-powered Customer Support Agent",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router)
app.include_router(orders_router)
app.include_router(refunds_router)
app.include_router(knowledge_router)
app.include_router(agent_router)
app.include_router(support_router)


@app.get("/")
def root():
    return {
        "application": "ShopFlow",
        "status": "running",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
    }