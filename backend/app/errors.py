from __future__ import annotations

class AppError(Exception):
    status_code: int=500
    code: str="internal_error"
    def __init__(self, message: str)->None:
        super().__init__(message) # Passes message to the built in Exception class
        self.message=message # For global FastAPI exception handler to access exc.message, exc.status_code and exc.code when building a JSON error message



# Notes:
# Here, status_code and code can be changed when building a class on top of this base class