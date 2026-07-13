from pydantic import BaseModel


class ErrorResponse(BaseModel):
    result: bool
    error_type: str
    error_message: str
