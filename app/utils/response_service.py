from typing import Any, Optional, Union
from enum import Enum


class StatusCode:
    """HTTP Status Codes"""
    OK = 200
    CREATED = 201
    BAD_REQUEST = 400
    UNAUTHORIZED = 401
    FORBIDDEN = 403
    NOT_FOUND = 404
    INTERNAL_SERVER_ERROR = 500


class StatusType(str, Enum):
    """Response status types (legacy enum, use STATUS constants from constants.py)"""
    SUCCESS = "SUCCESS"
    ERROR = "ERROR"
    EXCEPTION = "EXCEPTION"
    FAILURE = "FAILURE"


class ResponseService:
    """Service for formatting API responses"""
    
    status: int = StatusCode.OK
    
    @staticmethod
    def response_service(
        state: Union[str, StatusType],
        response_data: Any,
        message: str
    ) -> dict:
        """
        Format response in standard structure
        
        Args:
            state: Status type (SUCCESS, ERROR, EXCEPTION, etc.)
            response_data: The data to be returned
            message: Response message
            
        Returns:
            Formatted response dictionary
        """
        state_value = state.value if isinstance(state, StatusType) else state
        if state_value != StatusType.SUCCESS.value:
            response_data = None

        response_obj = {
            "metadata": {
                "status": state_value,
                "message": message,
                "responseCode": ResponseService.status,
            },
            "payload": {
                "data": response_data,
            },
        }
        return response_obj
    
    

