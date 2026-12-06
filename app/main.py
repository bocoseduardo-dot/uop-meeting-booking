from fastapi import FastAPI
from fastapi.responses import FileResponse

from app.identity.models import Professor, Student  # noqa: F401
from app.identity.router import router as auth_router
from app.meetings.models import Meeting  # noqa: F401
from app.meetings.router import router as meetings_router
from app.shared.database import Base, engine
from app.slots.models import Slot  # noqa: F401
from app.slots.router import router as slots_router

Base.metadata.create_all(bind=engine)
app = FastAPI(title="uop-meeting-booking", version="0.1.0")
app.include_router(slots_router)
app.include_router(auth_router)
app.include_router(meetings_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
def index():
    return FileResponse("static/index.html")
