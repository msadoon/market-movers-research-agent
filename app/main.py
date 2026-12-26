from fastapi import FastAPI
from app.api.routes import router as research_router

def create_app() -> FastAPI:
    app = FastAPI(title="Market Movers Research Agent", version="1.0.0")
    app.include_router(research_router, prefix="/research", tags=["research"])
    # Optional event tracking [Later] regiser_events(app)
    return app

app = create_app()