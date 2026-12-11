from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter(prefix="/health", tags=["health"])


class HealthResponse(BaseModel):
    status: Literal["ok"] = Field(description="Always ok while the API is serving requests.")


@router.get("", summary="Check that the API is running", response_model=HealthResponse)
def read_health() -> HealthResponse:
    return HealthResponse(status="ok")
