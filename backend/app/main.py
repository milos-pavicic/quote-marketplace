from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.routers import auth
from app.services.errors import BusinessRuleError

app = FastAPI(title="SolarMatch")
app.include_router(auth.router)


@app.exception_handler(BusinessRuleError)
def business_rule_error(request: Request, error: BusinessRuleError) -> JSONResponse:
    return JSONResponse({"detail": str(error)}, status_code=409)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
