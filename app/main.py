from fastapi import FastAPI
import logging
from app.api.routes import router as research_router

def __create_app() -> FastAPI:
    app = FastAPI(title="Market Movers Research Agent", version="1.0.0")
    app.include_router(research_router, prefix="/research", tags=["research"])
    
    return app

def __setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )

app = __create_app()
__setup_logging()