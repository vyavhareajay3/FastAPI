from fastapi import FastAPI
from pymongo import MongoClient
from pydantic import BaseModel
from  bson import ObjectId
from fastapi import HTTPException



app = FastAPI()
client=MongoClient("mongodb://localhost:27017/")

db = client["student_db"]
students_collection=db["students"]

@app.get("/")
def home():
    return{
        "message":"Welcome to fastapi"

    }

@app.get("/health")
def health_check():
    try:
        client.admin.command("ping")
        return{
            "status":"Healthy",
            "message": "server connected successfully"
        }
    except Exception as e:
        return{
          "message": "server connection failed",
          "Error":str(e)
        }
class Student(BaseModel):
    name:str
    email:str
    course:str
class StudentUpdate(BaseModel):
    name:str |None=None
    email:str |None=None
    course:str|None=None
def format_students(student):
    return {
        "id":str(student["_id"]),
        "name":student["name"],
        "email":student["email"],
        "course":student["course"]
    }
@app.post("/students")
def create_student(student:Student):
    student_data=student.model_dump()
    result=students_collection.insert_one(student_data)
    return{
        "message":"Student created successfully",
        "student_id":str(result.inserted_id)
    }

@app.get("/students/{student_id}")
def get_students(student_id: str):
    students = students_collection.find_one({
        "_id": ObjectId(student_id)
    })

    if students is None:
             raise HTTPException(status_code=404, detail="Student not found")
     

    return format_students(students)