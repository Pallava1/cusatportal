from sqlalchemy import Column, Integer, String, Float, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String)
    role = Column(String, default="student")
    branch = Column(String, nullable=True)
    semester = Column(Integer, nullable=True)
    subject = Column(String, nullable=True)  # Subject assigned to teacher

class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"))
    subject = Column(String)
    total_classes = Column(Integer, default=0)
    attended_classes = Column(Integer, default=0)

class Mark(Base):
    __tablename__ = "marks"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"))
    subject = Column(String)
    internal = Column(Float, default=0)
    sessional = Column(Float, default=0)

class Fee(Base):
    __tablename__ = "fees"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"))
    semester = Column(Integer)
    total_amount = Column(Float)
    paid_amount = Column(Float, default=0)
    due_date = Column(String)
    is_paid = Column(Boolean, default=False)
