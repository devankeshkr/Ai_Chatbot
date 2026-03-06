from pydantic import BaseModel

class WageInput(BaseModel):
    basic: float
    da: float
    hra: float
    gross: float
    pf: float
    esi: float
    gratuity: float
    billing_rate: float

class WageComparison(BaseModel):
    service_name: str
    old: WageInput
    new: WageInput

class QuestionRequest(BaseModel):
    question: str
