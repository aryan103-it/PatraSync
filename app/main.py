import logging
from fastapi import FastAPI
from .routers import admin, auth, email
from fastapi.middleware.cors import CORSMiddleware

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)

app = FastAPI(title="Patrasync(EmailSending)-API")
origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(admin.router)
app.include_router(auth.router)
app.include_router(email.router)


@app.get("/")
def root():
    return {"message": "Welcome To Patrasync(EmailSending)-API"}
