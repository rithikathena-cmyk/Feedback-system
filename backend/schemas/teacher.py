from pydantic import BaseModel, ConfigDict


# class TeacherCreate(BaseModel):
#     teacher_id: str
#     name: str
#     department: str


class TeacherLogin(BaseModel):
    teacher_id: str

class TeacherResponse(BaseModel):
    id: int
    teacher_id: str
    name: str
    department: str

    model_config = ConfigDict(
        from_attributes=True
    )


# class TeacherResponse(BaseModel):
#     id: int
#     teacher_id: str
#     name: str
#     department: str

#     model_config = ConfigDict(
#         from_attributes=True
#     )