from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]


class CreateCourses(BaseModel):
    id : int
    code : str = Field(..., min_length=2)
    name : str = Field(..., min_length= 1)
    duration : int = Field(..., gt= 1)
    fee : int = Field(..., ge=0)
    
class UpdateCourses(BaseModel):
    id : int | None = None
    code : str = Field(..., min_length=2)
    name : str = Field(..., min_length= 1)
    duration : int = Field(..., gt= 1)
    fee : int = Field(..., ge=0)

@app.post("/courses")
def add_course(course: CreateCourses):
    for i in courses:
        if i["code"]== course.code:
            raise HTTPException(
                status_code= 409,
                detail="code đã tồn tại"
            )
    courses.append(course.model_dump())
    return {"message": "Thêm khóa học thành công"}

@app.get("/courses")
def get_courses():
    return courses

@app.get("/courses/{course_id}")
def get_courses_id(course_id: int):
    for i in courses:
        if i["id"]== course_id:
            return{
                "message": "Tìm thấy khóa học",
                "data": i
            }
    return {
        "message": "Không tìm thấy khóa học"
    }

@app.put("/courses/{course_id}")
def update_course(course_id : int , new_course : UpdateCourses):
    for i in courses:
        if i["id"] == course_id:
            i.update(new_course.model_dump())
            return {
                "message": "cập nhật khóa học thành công",
                "data": i
            }
    raise HTTPException(
        status_code=404,
        detail="Không tìm thấy id"
    )
@app.delete("/courses/{course_id}")
def delete_course(course_id: int):
    for i in courses:
        if i["id"] == course_id:
            courses.remove(i)
            return  {"message": "Xóa thành công"}
    raise HTTPException(
        status_code=404,
        detail="Không tìm thấy id muốn xóa"
    )

@app.get("/courses")
def fillter_courses(
    keyword : Optional[str] = Query(None, description="tìm theo name hoặc code"),
    min_fee : Optional[int] = Query(None, description="lọc khóa học có học phí từ mức này trở lên."),
    max_fee : Optional[int] = Query(None, description="lọc khóa học có học phí nhỏ hơn hoặc bằng mức này")
):
    lst = courses
    if keyword:
        lst = [
            c for c in lst if keyword.lower() in c["name"].lower() or keyword.lower() in c["code"].lower() 
            ]

    if min_fee is not None:
        lst = [
            c for c in lst if c["fee"] >= min_fee
        ]
    
    if max_fee is not None:
        lst = [
            c for c in lst if c["fee"] <= max_fee
        ]
    return lst

