from fastapi import FastAPI
from app.api.routes import health, review, webhook

app = FastAPI(
    title="Autonomous PR Reviewer",
    version="0.3.0",
    description="Production-grade AI Pull Request Reviewer & Security Auditor",
)

app.include_router(health.router)
app.include_router(review.router)
app.include_router(webhook.router)