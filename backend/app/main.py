from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.routers import auth, marketplace, projects, quotes
from app.services.errors import BusinessRuleError, NotFoundError

app = FastAPI(title="SolarMatch")
app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(marketplace.router)
app.include_router(quotes.router)


@app.exception_handler(BusinessRuleError)
def handle_business_rule_error(request: Request, error: BusinessRuleError) -> JSONResponse:
    return JSONResponse({"detail": str(error)}, status_code=409)


@app.exception_handler(NotFoundError)
def handle_not_found_error(request: Request, error: NotFoundError) -> JSONResponse:
    return JSONResponse({"detail": str(error)}, status_code=404)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
