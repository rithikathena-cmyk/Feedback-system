from pydantic import BaseModel


class StudentCreate(BaseModel):
    register_no: str
    name: str
    department: str
    year: int
    section: str


class StudentLogin(BaseModel):
    register_no: str
    
class StudentResponse(BaseModel):
    id: int
    register_no: str
    name: str
    department: str
    year: int
    section: str

    class Config:
        from_attributes = True