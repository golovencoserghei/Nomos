from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import engine, Base
from app.api.routes import auth, artifacts, projects, search, users
from app.services.vector import ensure_collection


@asynccontextmanager
async def lifespan(app: FastAPI):
    import asyncio
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    for attempt in range(10):
        try:
            await ensure_collection()
            break
        except Exception:
            if attempt == 9:
                raise
            await asyncio.sleep(3)
    yield


app = FastAPI(title="Brizy Memory API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1")
app.include_router(users.router, prefix="/api/v1")
app.include_router(projects.router, prefix="/api/v1")
app.include_router(artifacts.router, prefix="/api/v1")
app.include_router(search.router, prefix="/api/v1")


@app.get("/health")
async def health():
    return {"status": "ok"}
