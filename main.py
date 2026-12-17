
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker

# Create FastAPI application
app = FastAPI(
    title="Student Management API",
    description="A REST API to manage student records",
    version="1.0.0"
)

# Database connection
DATABASE_URL = "sqlite:///./students.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


# Student database table
class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
    course = Column(String, nullable=False)


# Create database table
Base.metadata.create_all(bind=engine)


# Student input format
class StudentCreate(BaseModel):
    name: str
    age: int
    course: str


# Home page
@app.get("/")
def home():
    return {"message": "Welcome to Student Management API"}


# Add a student
@app.post("/students/")
def add_student(student: StudentCreate):
    db = SessionLocal()

    new_student = Student(
        name=student.name,
        age=student.age,
        course=student.course
    )

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    result = {
        "message": "Student added successfully",
        "id": new_student.id,
        "name": new_student.name,
        "age": new_student.age,
        "course": new_student.course
    }

    db.close()
    return result


# View all students
@app.get("/students/")
def get_students():
    db = SessionLocal()
    students = db.query(Student).all()

    result = [
        {
            "id": s.id,
            "name": s.name,
            "age": s.age,
            "course": s.course
        }
        for s in students
    ]

    db.close()
    return result


# View one student
@app.get("/students/{student_id}")
def get_student(student_id: int):
    db = SessionLocal()
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    db.close()

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    return {
        "id": student.id,
        "name": student.name,
        "age": student.age,
        "course": student.course
    }


# Update student details
@app.put("/students/{student_id}")
def update_student(student_id: int, updated_student: StudentCreate):
    db = SessionLocal()
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if student is None:
        db.close()
        raise HTTPException(status_code=404, detail="Student not found")

    student.name = updated_student.name
    student.age = updated_student.age
    student.course = updated_student.course

    db.commit()

    result = {"message": "Student updated successfully"}

    db.close()
    return result


# Delete a student
@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    db = SessionLocal()
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if student is None:
        db.close()
        raise HTTPException(status_code=404, detail="Student not found")

    db.delete(student)
    db.commit()
    db.close()

    return {"message": "Student deleted successfully"}
