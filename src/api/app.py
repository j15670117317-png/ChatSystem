from contextlib import  asynccontextmanager

from fastapi import FastAPI

from api.router import router
from utils.database import init_sqlalchemy_engine, close_db_engine
from utils.httpx_client import create_http_client, close_http_client


@asynccontextmanager
async def life_span(app:FastAPI):
    init_sqlalchemy_engine()
    create_http_client()
    yield
    await close_db_engine()
    await close_http_client()
app = FastAPI(lifespan=life_span)

app.include_router(router)

