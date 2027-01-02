from typing import Dict
from app.services.topstock.movers import MoverType
from fastapi import HTTPException

class MockMoversService:
    _sampleData: Dict[str, object]
    _error: bool
    
    def __init__(self, data: Dict[str, object], error: bool):
        self._sampleData = data
        self._error = error
        
    async def movers(self, mover_type: MoverType):
        if self._error:
            raise HTTPException(status_code=404, detail="expected_error")
        
        return self._sampleData