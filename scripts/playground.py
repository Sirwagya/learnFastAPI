from app.schemas.student import student as StudentSchema
from app.db.session import SessionLocal
from app.models.student import StudentTable

db = SessionLocal()




#s = StudentSchema(id=3, name="Adi", age=21, marks=95, email="tira@mail.com")

# db.add(StudentTable(**s.model_dump(exclude={"grade"})))
# db.commit()
# db.refresh
# row = db.get_one(StudentTable, "1")
# data = db.query(StudentTable).all()
# x = {}
# for row in data:
    
# x[row.id] = s.model_dump(exclude={"grade"})

# print (x)


# row = db.execute(
#     select(StudentTable.__table__)
#     .where(
#         StudentTable.name == "Prachi"
#     )
# ).mappings().one()
# s = StudentSchema(id = row.id, name = row.name, marks= row.marks, course= row.course, age= row.age)
# print(s)
# print(row)

# with open("new.json", "w") as file:
#     json.dump(s.model_dump(exclude={"grade"}),file,indent=4)

prachi = db.get(StudentTable, "2")
if prachi is None:
    raise ValueError("Student not found")
prachi.course = "Java"
db.commit()