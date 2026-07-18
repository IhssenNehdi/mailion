from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from db.init_db import init_db
from routers import poll, auto_poll, get_info, agent_chat


app = FastAPI(title="Mailo API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()

app.include_router(poll.router, prefix="/api/poll", tags=["poll"])

app.include_router(auto_poll.router, prefix="/api/auto_poll", tags=["auto_poll"])

app.include_router(get_info.router,prefix="/api/data",tags=["data"])

app.include_router(agent_chat.router, prefix="/api/agent", tags=["agent"])

@app.get("/")
def root():
    return {"message": "Mailo API is running"}
