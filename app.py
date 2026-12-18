import os

from fastapi import FastAPI

from fastapi.middleware.cors import CORSMiddleware

from backend.runtime_api import router as runtime_router
from backend.agent_api import router as agent_router
from backend.memory_api import router as memory_router
from backend.model_api import router as model_router
from backend.project_api import router as project_router
from backend.file_api import router as file_router
from backend.media_api import router as media_router
from backend.search_api import router as search_router


app = FastAPI()


# Only the local dev frontends may call this API. Set
# PEACOCK_ALLOWED_ORIGINS="https://a.example,https://b.example" to widen it.
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get(
        "PEACOCK_ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,"
        "http://localhost:3000,http://127.0.0.1:3000",
    ).split(",")
    if origin.strip()
]

app.add_middleware(

    CORSMiddleware,

    allow_origins=ALLOWED_ORIGINS,

    allow_credentials=True,

    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],

    allow_headers=["Content-Type", "Authorization"],
)


app.include_router(runtime_router)
app.include_router(agent_router)
app.include_router(memory_router)
app.include_router(model_router)
app.include_router(project_router)
app.include_router(file_router)
app.include_router(media_router)
app.include_router(search_router)


@app.get("/")
def home():

    return {

        "message":

        "🔥 PeacockAI Runtime Active"
    }
