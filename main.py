from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import List
import os

import models, schemas, auth
from database import engine, get_db
from fastapi.staticfiles import StaticFiles
from jose import JWTError, jwt

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="CUSAT Student Portal API")

# Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# --- Auth Helpers ---
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, auth.SECRET_KEY, algorithms=[auth.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = db.query(models.User).filter(models.User.username == username).first()
    if user is None:
        raise credentials_exception
    return user

def require_role(role: str):
    def role_checker(current_user: models.User = Depends(get_current_user)):
        if current_user.role != role:
            raise HTTPException(status_code=403, detail="Not enough permissions")
        return current_user
    return role_checker

# --- Seed default admin and teacher ---
@app.on_event("startup")
def seed_defaults():
    db = next(get_db())
    # Seed admin
    if not db.query(models.User).filter(models.User.username == "admin").first():
        admin = models.User(
            username="admin",
            hashed_password=auth.get_password_hash("admin"),
            full_name="Administrator",
            role="admin"
        )
        db.add(admin)
        db.commit()
    # Seed teacher
    if not db.query(models.User).filter(models.User.username == "teacher").first():
        teacher = models.User(
            username="teacher",
            hashed_password=auth.get_password_hash("teacher"),
            full_name="Default Teacher",
            role="teacher",
            subject="Data Structures"
        )
        db.add(teacher)
        db.commit()
    db.close()

# --- Register ---
@app.post("/register", response_model=schemas.UserOut)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    hashed_password = auth.get_password_hash(user.password)
    new_user = models.User(
        username=user.username,
        hashed_password=hashed_password,
        full_name=user.full_name,
        branch=user.branch,
        semester=user.semester,
        role=user.role,
        subject=user.subject
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Auto-seed data for students
    if new_user.role == "student":
        subjects = ["Data Structures", "Algorithms", "Database Systems", "Operating Systems",
                     "Computer Networks", "Software Engineering", "Web Development", "Machine Learning"]
        for subj in subjects:
            db.add(models.Attendance(student_id=new_user.id, subject=subj, total_classes=40, attended_classes=32))
            db.add(models.Mark(student_id=new_user.id, subject=subj, internal=0, sessional=0))
        db.add(
            models.Fee(student_id=new_user.id, semester=new_user.semester or 1, total_amount=25000, paid_amount=0, due_date="2026-06-30", is_paid=False)
        )
        db.commit()
    return new_user

# --- Login ---
@app.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    access_token = auth.create_access_token(
        data={"sub": user.username}, expires_delta=timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    return {"access_token": access_token, "token_type": "bearer", "role": user.role}

# --- Student Endpoints ---
@app.get("/me", response_model=schemas.UserOut)
def get_me(current_user: models.User = Depends(get_current_user)):
    return current_user

@app.get("/student/dashboard", response_model=schemas.StudentOut)
def student_dashboard(current_user: models.User = Depends(require_role("student")), db: Session = Depends(get_db)):
    marks = db.query(models.Mark).filter(models.Mark.student_id == current_user.id).all()
    attendance = db.query(models.Attendance).filter(models.Attendance.student_id == current_user.id).all()
    fees = db.query(models.Fee).filter(models.Fee.student_id == current_user.id).all()
    return schemas.StudentOut(
        id=current_user.id,
        username=current_user.username,
        full_name=current_user.full_name,
        branch=current_user.branch,
        semester=current_user.semester,
        marks=marks,
        attendance=attendance,
        fees=fees
    )

# --- Admin Endpoints ---
@app.get("/admin/students", response_model=List[schemas.StudentOut])
def admin_get_students(db: Session = Depends(get_db), current_user: models.User = Depends(require_role("admin"))):
    students = db.query(models.User).filter(models.User.role == "student").all()
    result = []
    for s in students:
        marks = db.query(models.Mark).filter(models.Mark.student_id == s.id).all()
        attendance = db.query(models.Attendance).filter(models.Attendance.student_id == s.id).all()
        fees = db.query(models.Fee).filter(models.Fee.student_id == s.id).all()
        result.append(schemas.StudentOut(
            id=s.id, username=s.username, full_name=s.full_name,
            branch=s.branch, semester=s.semester,
            marks=marks, attendance=attendance, fees=fees
        ))
    return result

@app.post("/admin/student", response_model=schemas.UserOut)
def admin_add_student(user: schemas.UserCreate, db: Session = Depends(get_db), current_user: models.User = Depends(require_role("admin"))):
    user.role = "student"
    return register(user, db)

@app.put("/admin/student/{student_id}/fee/{fee_id}")
def admin_update_fee(student_id: int, fee_id: int, fee_update: schemas.FeeUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(require_role("admin"))):
    fee = db.query(models.Fee).filter(models.Fee.id == fee_id, models.Fee.student_id == student_id).first()
    if not fee:
        raise HTTPException(status_code=404, detail="Fee not found")
    if fee_update.paid_amount is not None:
        fee.paid_amount = fee_update.paid_amount
        fee.is_paid = fee.paid_amount >= fee.total_amount
    db.commit()
    return {"message": "Fee updated"}

@app.put("/admin/student/{student_id}/semester")
def admin_update_semester(student_id: int, sem_update: schemas.SemesterUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(require_role("admin"))):
    student = db.query(models.User).filter(models.User.id == student_id, models.User.role == "student").first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    student.semester = sem_update.semester
    # Add new fee record for the new semester
    existing_fee = db.query(models.Fee).filter(models.Fee.student_id == student_id, models.Fee.semester == sem_update.semester).first()
    if not existing_fee:
        db.add(models.Fee(student_id=student_id, semester=sem_update.semester, total_amount=25000, paid_amount=0, due_date="2026-06-30", is_paid=False))
    db.commit()
    return {"message": "Semester updated"}

# --- Admin Teacher Management ---
@app.get("/admin/teachers", response_model=List[schemas.UserOut])
def admin_get_teachers(db: Session = Depends(get_db), current_user: models.User = Depends(require_role("admin"))):
    return db.query(models.User).filter(models.User.role == "teacher").all()

@app.post("/admin/teacher", response_model=schemas.UserOut)
def admin_add_teacher(user: schemas.UserCreate, db: Session = Depends(get_db), current_user: models.User = Depends(require_role("admin"))):
    user.role = "teacher"
    return register(user, db)

# --- Admin Admin Management ---
@app.get("/admin/admins", response_model=List[schemas.UserOut])
def admin_get_admins(db: Session = Depends(get_db), current_user: models.User = Depends(require_role("admin"))):
    return db.query(models.User).filter(models.User.role == "admin").all()

@app.post("/admin/admin", response_model=schemas.UserOut)
def admin_add_admin(user: schemas.UserCreate, db: Session = Depends(get_db), current_user: models.User = Depends(require_role("admin"))):
    user.role = "admin"
    return register(user, db)

# --- Teacher Endpoints ---
@app.get("/teacher/students", response_model=List[schemas.StudentOut])
def teacher_get_students(db: Session = Depends(get_db), current_user: models.User = Depends(require_role("teacher"))):
    students = db.query(models.User).filter(models.User.role == "student").all()
    result = []
    for s in students:
        marks = db.query(models.Mark).filter(models.Mark.student_id == s.id).all()
        attendance = db.query(models.Attendance).filter(models.Attendance.student_id == s.id).all()
        fees = db.query(models.Fee).filter(models.Fee.student_id == s.id).all()
        result.append(schemas.StudentOut(
            id=s.id, username=s.username, full_name=s.full_name,
            branch=s.branch, semester=s.semester,
            marks=marks, attendance=attendance, fees=fees
        ))
    return result

@app.get("/teacher/my-subject")
def teacher_get_subject(current_user: models.User = Depends(require_role("teacher"))):
    return {"subject": current_user.subject}

@app.put("/teacher/student/{student_id}/marks/{mark_id}")
def teacher_update_marks(student_id: int, mark_id: int, mark_update: schemas.MarkUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(require_role("teacher"))):
    mark = db.query(models.Mark).filter(models.Mark.id == mark_id, models.Mark.student_id == student_id).first()
    if not mark:
        raise HTTPException(status_code=404, detail="Mark not found")
    # Enforce subject restriction
    if current_user.subject and mark.subject != current_user.subject:
        raise HTTPException(status_code=403, detail="You can only update marks for your assigned subject")
    if mark_update.internal is not None:
        mark.internal = mark_update.internal
    if mark_update.sessional is not None:
        mark.sessional = mark_update.sessional
    db.commit()
    return {"message": "Marks updated"}

@app.put("/teacher/student/{student_id}/attendance/{attendance_id}")
def teacher_update_attendance(student_id: int, attendance_id: int, att_update: schemas.AttendanceUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(require_role("teacher"))):
    att = db.query(models.Attendance).filter(models.Attendance.id == attendance_id, models.Attendance.student_id == student_id).first()
    if not att:
        raise HTTPException(status_code=404, detail="Attendance not found")
    # Enforce subject restriction
    if current_user.subject and att.subject != current_user.subject:
        raise HTTPException(status_code=403, detail="You can only update attendance for your assigned subject")
    if att_update.total_classes is not None:
        att.total_classes = att_update.total_classes
    if att_update.attended_classes is not None:
        att.attended_classes = att_update.attended_classes
    db.commit()
    return {"message": "Attendance updated"}

# --- Root redirect ---
from fastapi.responses import FileResponse

@app.get("/")
def read_root():
    return FileResponse("static/index.html")
