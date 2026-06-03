from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from .database import engine, Base, SessionLocal
from .routers import papers, stats, knowledge, personal, auth, graph
from .services.ws_manager import manager
from .services.paper_generator import generate_and_broadcast

scheduler = AsyncIOScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    scheduler.add_job(
        lambda: generate_and_broadcast(SessionLocal()),
        'interval', seconds=30, id='paper_generator'
    )
    scheduler.start()
    yield
    scheduler.shutdown()


app = FastAPI(title='Knowledge Star Map API', lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

app.include_router(papers.router)
app.include_router(stats.router)
app.include_router(knowledge.router)
app.include_router(personal.router)
app.include_router(auth.router)
app.include_router(graph.router)


@app.websocket('/ws')
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
