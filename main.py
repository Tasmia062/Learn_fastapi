from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from motor.motor_asyncio import AsyncIOMotorClient

app = FastAPI()

# MongoDB connection
client = AsyncIOMotorClient("mongodb+srv://itasmia943_db_user:YcPenEg1SSjg4N00@cluster0.mmwfyzd.mongodb.net")
db = client["contact_db"]
collection = db["contacts"]

# Pydantic model
class Contact(BaseModel):
    name: str
    mobile_no: str
    blood_group: str


# ---------------------------
# CREATE (POST)
# ---------------------------
@app.post("/contact")
async def add_contact(contact: Contact):
    await collection.insert_one(contact.dict())
    return {"status": "Contact added!"}


# ---------------------------
# READ ALL (GET)
# ---------------------------
@app.get("/contact")
async def get_contacts():
    contacts = await collection.find({}, {"_id": 0}).to_list(100)
    return contacts


# ---------------------------
# SEARCH BY BLOOD GROUP
# ---------------------------
@app.get("/contact/blood/{group}")
async def search_blood_group(group: str):
    contacts = await collection.find(
        {"blood_group": group.upper()}, {"_id": 0}
    ).to_list(100)

    if not contacts:
        raise HTTPException(status_code=404, detail="No contacts found")

    return contacts


# ---------------------------
# UPDATE (PUT)
# ---------------------------
@app.put("/contact/{mobile_no}")
async def update_contact(mobile_no: str, contact: Contact):
    result = await collection.update_one(
        {"mobile_no": mobile_no},
        {"$set": contact.dict()}
    )

    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Contact not found")

    return {"status": "Contact updated!"}


# ---------------------------
# DELETE (DELETE)
# ---------------------------
@app.delete("/contact/{mobile_no}")
async def delete_contact(mobile_no: str):
    result = await collection.delete_one({"mobile_no": mobile_no})

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Contact not found")

    return {"status": "Contact deleted!"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True) 