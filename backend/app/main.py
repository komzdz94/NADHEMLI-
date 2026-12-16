from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import auth, companies, activities, tax_regimes

app = FastAPI(title="NADHEMLI API", version="0.1.0")

# CORS: wide open here for local development only. Before any real deployment,
# replace allow_origins with the exact published frontend origin(s).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(companies.router)
app.include_router(activities.router)
app.include_router(tax_regimes.router)


@app.get("/health")
def health():
    return {"status": "ok"}
