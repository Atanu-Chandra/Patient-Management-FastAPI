from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator, model_validator, computed_field, EmailStr
import json
from typing import List, Optional, Annotated, Literal, Dict
app = FastAPI()


class Address(BaseModel):
    street: str
    city: str
    state: str
    zip_code: str

class Patient(BaseModel):
    id: Annotated[str, Field(..., description="The unique identifier for the patient", example ='P001')]
    name: Annotated[str, Field(..., min_length=1, max_length=100, description="Name of the patient", example ='AMIT KUMAR')]
    address: Address
    age: Annotated[int, Field(..., gt=0, lt=130, description="Age must be greater than zero")]
    gender: Annotated[Literal['male', 'female', 'others'], Field(..., description="Gender of the patient")]
    height: Annotated[float, Field(..., gt=0, description="Height of the patient in meters")]
    weight: Annotated[float, Field(..., gt=0, description="Weight of the patient in kilograms")]
    email: EmailStr
    married: bool = False
    allergies: Annotated[Optional[list[str]], Field(default= None)]
    contact_details:Dict[str, str]

    @computed_field
    @property
    def bmi(self) -> float:
        bmi = round(self.weight/(self.height ** 2),2)
        return bmi

    @computed_field
    @property
    def verdict(self) -> str:

        if self.bmi < 18.5:
            return 'Underweight'
        elif self.bmi < 25:
            return 'Normal'
        elif self.bmi < 30:
            return 'Overweight'
        else:
            return 'Obese'

    @field_validator('email')
    @classmethod
    def email_validator(cls, value):

        valid_domains = ['gmail.com', 'yahoo.com', 'outlook.com']
        domain_name = value.split('@')[-1]
        if domain_name not in valid_domains:
            raise ValueError("Invalid email domain")
        return value

    @field_validator('name')
    @classmethod
    def name_validator(cls, value):
        if not all(char.isalpha() or char.isspace() for char in value):
            raise ValueError("Name must contain only alphabetic characters")
        return value.upper()

    @model_validator(mode='after')
    def validate_emergency_contact(self):
        if self.age > 60 and 'emergency_contact' not in self.contact_details:
            raise ValueError("Emergency contact is required for patients over 60 years old")
        return self

class AddressUpdate(BaseModel):
    street: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None

class PatientUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[AddressUpdate] = None
    age: Annotated[Optional[int], Field(default=None, gt=0, lt=130)]
    gender: Optional[Literal['male', 'female', 'others']] = None
    height: Annotated[Optional[float], Field(default=None, gt=0)]
    weight: Annotated[Optional[float], Field(default=None, gt=0)]
    email: Optional[EmailStr] = None
    married: Optional[bool] = None
    allergies: Optional[List[str]] = None
    contact_details: Optional[Dict[str, str]] = None


def load_data():
    with open('patients.json', 'r') as f:
        data = json.load(f)
    return data

def save_data(data):
    with open('patients.json', 'w') as f:
        json.dump(data, f, indent = 4)

@app.get("/")
def hello():
    return {'message': 'Patient Management System API'}

@app.get('/about')
def about():
    return {'message': 'A fully functional API to manage patient records'}

@app.get('/view')
def view():
    data = load_data()
    return data

@app.get('/patient/{patient_id}')
def view_patient(patient_id: str = Path(...,description="The ID of the patient to retrieve", example="P001")):
    data = load_data()

    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail=f"Patient with ID {patient_id} not found")

@app.get('/sort')
def sort_patients(
    sort_by: str = Query(..., description="Field to sort by: name, city, age, gender, height, weight, bmi, verdict"),
    order: Literal["asc", "desc"] = Query("asc")
):
    data = load_data()
    valid_sort_fields = ['name', 'city', 'age', 'gender', 'height', 'weight', 'bmi', 'verdict']
    if sort_by not in valid_sort_fields:
        raise HTTPException(status_code=400, detail=f"Invalid sort field, select from: {valid_sort_fields}")

    def get_sort_val(item):
        if sort_by == 'city':
            return item.get('address', {}).get('city', '')
        return item.get(sort_by, 0)

    reverse = (order == "desc")
    sorted_data = sorted(data.values(), key=get_sort_val, reverse=reverse)
    return sorted_data

@app.post('/create')
def create_patient(patient: Patient):
    # load existing data
    data = load_data()

    # check if the patient id already exists
    if patient.id in data:
        raise HTTPException(status_code=400, detail=f"Patient with ID {patient.id} already exists")

    # new patient add to the database
    data[patient.id] = patient.model_dump(exclude={"id"})

    save_data(data)
    return JSONResponse(status_code=201, content={"message": f"Patient with ID {patient.id} created successfully"})

@app.put('/edit/{patient_id}')
def update_patient(patient_id: str, patient_update: PatientUpdate):
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail=f"Patient with ID {patient_id} not found")

    existing_patient_info = data[patient_id]
    update_data = patient_update.model_dump(exclude_unset=True)

    # Handle nested address updates properly
    if "address" in update_data and "address" in existing_patient_info:
        existing_patient_info["address"].update(update_data.pop("address"))

    # Update top-level fields
    existing_patient_info.update(update_data)

    # Remove computed fields before recreating the Pydantic model
    existing_patient_info.pop('bmi', None)
    existing_patient_info.pop('verdict', None)

    try:
        # Re-validate and recalculate computed properties
        patient_pydantic_obj = Patient(id=patient_id, **existing_patient_info)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))

    data[patient_id] = patient_pydantic_obj.model_dump(exclude={"id"})
    save_data(data)
    return JSONResponse(status_code=200, content={"message": f"Patient with ID {patient_id} updated successfully"})

@app.delete('/delete/{patient_id}')
def delete_patient(patient_id: str):
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail=f"Patient with ID {patient_id} not found")

    del data[patient_id]
    save_data(data)
    return JSONResponse(status_code=200, content={"message": f"Patient with ID {patient_id} deleted successfully"})