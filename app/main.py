from fastapi import FastAPI
from app.api.routes import health,review

app= FastAPI (

    title= "Autonomus PR Reviewer",
    version="0.2.0",
    description="Production-grade AI Pull Request Reviewer & Security Auditor",
)

app.include_router(health.router)
app.include_router(review.router)
