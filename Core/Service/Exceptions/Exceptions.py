class AppException(Exception):
    """Base class for all exceptions in the application."""
    def __init__(self, message: str, code: int = 500):
        super().__init__(message)
        self.message = message
        self.code = code
        
        
class ValueMissingException(AppException):
    """Exception raised when a required value is missing."""
    def __init__(self, message: str = "Required value is missing", code: int = 400):
        super().__init__(message, code)
    
class UnqiueValueException(AppException):
    """Exception raised when a unique value constraint is violated."""
    def __init__(self, message: str = "Unique value constraint violated", code: int = 409):
        super().__init__(message, code)
        
class ValueNotFoundException(AppException):
    """Exception raised when a value is not found."""
    def __init__(self, message: str = "Value not found", code: int = 404):
        super().__init__(message, code)