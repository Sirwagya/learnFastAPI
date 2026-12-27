from fastapi.openapi.docs import json
from pydantic import BaseModel, Field, EmailStr, field_validator, computed_field

class student(BaseModel):
    id : int = Field(...)
    name : str = Field(..., min_length=2)
    age : int = Field (..., gt = 0, le = 99)
    marks : int = Field (..., ge = 0, le = 100)
    course : str = "Python"
    phone : str | None = None
    email : EmailStr | None = None

    @field_validator("name")
    @classmethod
    def check_name(cls, value):
        if not value.replace(" ", "").isalpha():
            raise ValueError("Name must consist of only alphabets")
        return value.title()

    @computed_field
    @property
    def grade (self) -> str:
        grades = ["A+","A","B+","B","C+","C","F"]
        if self.marks >= 90:
            return grades[0]
        elif self.marks >= 80:
            return grades[1]
        elif self.marks >= 70:
            return grades[2]
        elif self.marks >= 60:
            return grades[3]
        elif self.marks >= 50:
            return grades[4]
        elif self.marks >= 40:
            return grades[5]
        else :
            return grades[-1]

# Sirwagya = student(
#     id = 10,
#     name = "Sirwagya",
#     age = "20",
#     marks = 99,
#     email = "sira@mail.com")


class StudentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2)
    age: int | None = Field(default=None, gt=0, le=99)
    marks: int | None = Field(default=None, ge=0, le=100)
    course: str | None = None
    phone: str | None = None
    email: EmailStr | None = None

    @field_validator("name")
    @classmethod
    def check_name(cls, value: str | None):
        if value is not None:
            if not value.replace(" ", "").isalpha():
                raise ValueError("Name must consist of only alphabets")
            return value.title()
        return value



# with open("dummy.json", "r") as file:
#     raw = json.load(file) #json to dict

# for id, value in raw.items():
#     s = student(**value) #validating data
#     print(id, s.name, s.grade)

