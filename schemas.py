from pydantic import BaseModel
from typing import List, Optional

class Token(BaseModel):
    access_token: str
    token_type: str
    role: str

class TokenData(BaseModel):
    username: Optional[str] = None

class AttendanceBase(BaseModel):
    subject: str
    total_classes: int
    attended_classes: int

    class Config:
        from_attributes = True

class MarkBase(BaseModel):
    subject: str
    internal: float
    sessional: float

    class Config:
        from_attributes = True

class FeeBase(BaseModel):
    semester: int
    total_amount: float
    paid_amount: float
    due_date: str
    is_paid: bool

    class Config:
        from_attributes = True

class MarkUpdate(BaseModel):
    internal: Optional[float] = None
    sessional: Optional[float] = None

class FeeUpdate(BaseModel):
    paid_amount: Optional[float] = None

class UserBase(BaseModel):
    username: str
    full_name: str
    role: str = "student"
    branch: Optional[str] = None
    semester: Optional[int] = None
    subject: Optional[str] = None

class UserCreate(UserBase):
    password: str

class UserOut(UserBase):
    id: int

    class Config:
        from_attributes = True

class AttendanceUpdate(BaseModel):
    total_classes: Optional[int] = None
    attended_classes: Optional[int] = None

class SemesterUpdate(BaseModel):
    semester: int

class StudentOut(BaseModel):
    id: int
    username: str
    full_name: str
    branch: Optional[str] = None
    semester: Optional[int] = None
    marks: List[MarkBase] = []
    attendance: List[AttendanceBase] = []
    fees: List[FeeBase] = []

    class Config:
        from_attributes = True
