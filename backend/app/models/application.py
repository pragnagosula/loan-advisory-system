from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class LoanApplication(BaseModel):
    age: int
    gender: str
    married: str
    dependents: int
    education: str
    employment_type: str
    monthly_income: float
    work_experience_years: float
    credit_score: int
    existing_emi: float
    loan_amount: float
    loan_term: int
    property_area: str

class ApplicationCreate(BaseModel):
    user_id: str
    application_data: LoanApplication
    documents: List[str]  # Document IDs

class ApplicationResponse(BaseModel):
    id: str
    user_id: str
    application_data: dict
    documents: List[str]
    status: str
    created_at: datetime
    updated_at: datetime