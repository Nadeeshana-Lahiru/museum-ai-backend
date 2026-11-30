from fastapi import FastAPI
from app.api.chat import router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Museum AI Backend")
app.include_router(router)

@app.get("/api/health")
def health():
    return {"status": "ok"}

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins during testing; tighten later for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)