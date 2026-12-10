from fastapi import FastAPI
from routers import planes, socios

app = FastAPI(
    title="API Gimnasio",
    description="API REST para administrar planes y socios",
    version="1.0.0"
)

app.include_router(planes.router)
app.include_router(socios.router)
