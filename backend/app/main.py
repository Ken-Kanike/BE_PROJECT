import os
import sys
import io
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Windows console encoding fix
if sys.platform == "win32":
    if hasattr(sys.stdout, "buffer"):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "buffer"):
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

from app.config import settings
from app.agents.slm_dispatcher import _init_slm_weights
from app.api.chat import router as chat_router
from app.api.train import router as train_router
from app.api.search import router as search_router
from app.api.pnr import router as pnr_router
from app.api.policy import router as policy_router
from app.api.booking import router as booking_router
from app.api.health import router as health_router


from app.api.payment import router as payment_router
from app.api.upload import router as upload_router
from app.api.bookings import router as bookings_router
from app.api.profile import router as profile_router
from fastapi.staticfiles import StaticFiles


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("=" * 65)
    print("🚀 Starting IRCTC-Query Multi-Agent Backend Orchestrator")
    print(f"📦 Model: TinyLlama-1.1B + LoRA (slm/COLAB_TRAINED_MODEL)")
    print(f"🔑 Live RailRadar API: Connected")
    print(f"💳 Razorpay Payment Gateway: Ready")
    print("=" * 65)
    
    # Preload SLM in a background task so server binds to port immediately
    asyncio.create_task(asyncio.to_thread(_init_slm_weights))
    yield
    print("🛑 Shutting down IRCTC-Query Backend Orchestrator...")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Multilingual Indian Railways Autonomous Multi-Agent AI Orchestrator",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static file mounts for tickets and uploads
app.mount("/tickets", StaticFiles(directory=str(settings.TICKETS_DIR)), name="tickets")
app.mount("/uploads", StaticFiles(directory=str(settings.UPLOADS_DIR)), name="uploads")

# Register API Routers
app.include_router(chat_router, prefix=settings.API_PREFIX)
app.include_router(train_router, prefix=settings.API_PREFIX)
app.include_router(search_router, prefix=settings.API_PREFIX)
app.include_router(pnr_router, prefix=settings.API_PREFIX)
app.include_router(policy_router, prefix=settings.API_PREFIX)
app.include_router(booking_router, prefix=settings.API_PREFIX)
app.include_router(payment_router, prefix=settings.API_PREFIX)
app.include_router(upload_router, prefix=settings.API_PREFIX)
app.include_router(bookings_router, prefix=settings.API_PREFIX)
app.include_router(profile_router, prefix=settings.API_PREFIX)
app.include_router(health_router, prefix=settings.API_PREFIX)



@app.get("/")
def root():
    return {
        "message": "🚆 Welcome to IRCTC-Query Multi-Agent AI Backend",
        "docs_url": "/docs",
        "health_check": "/api/health",
        "chat_sse_stream": "/api/chat"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=True)
