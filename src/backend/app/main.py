
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

from app.api.routes import router
from app.database.db import initialize_database

app = FastAPI(
    title="VoxGuard AI",
    description="AI Voice Agent Safety and Compliance Platform",
    version="1.0.0",
)

# Allow the React frontend to communicate with FastAPI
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

initialize_database()
app.include_router(router)


@app.get("/")
def home():
    return {"project": "VoxGuard AI", "status": "running"}
