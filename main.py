from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import os
import csv
from typing import Optional
from pydantic import BaseModel
import uvicorn

app = FastAPI()

# Add CORS middleware for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

CSV_FILE = "contacts.csv"
HEADERS = ["id", "name", "email", "phone", "company"]

# Pydantic models
class Contact(BaseModel):
    name: str
    email: str
    phone: str
    company: str

class ContactUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None

# CSV Helper Functions
def ensure_csv_exists():
    """Create CSV file with headers if it doesn't exist"""
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(HEADERS)

def read_csv_contacts() -> list:
    """Read all contacts from CSV"""
    ensure_csv_exists()
    contacts = []
    try:
        with open(CSV_FILE, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            contacts = [
                {
                    "id": int(row["id"]),
                    "name": row["name"],
                    "email": row["email"],
                    "phone": row["phone"],
                    "company": row["company"]
                }
                for row in reader if row.get("id")
            ]
    except Exception as e:
        print(f"Error reading CSV: {e}")
    return contacts

def write_csv_contacts(contacts: list):
    """Write contacts to CSV"""
    try:
        with open(CSV_FILE, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=HEADERS)
            writer.writeheader()
            for contact in contacts:
                writer.writerow({
                    "id": contact["id"],
                    "name": contact["name"],
                    "email": contact["email"],
                    "phone": contact["phone"],
                    "company": contact["company"]
                })
    except Exception as e:
        print(f"Error writing CSV: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to write CSV: {str(e)}")

def get_next_id() -> int:
    """Get the next available ID"""
    contacts = read_csv_contacts()
    if not contacts:
        return 1
    return max(c["id"] for c in contacts) + 1

def find_contact_by_id(contact_id: int):
    """Find a contact by ID"""
    contacts = read_csv_contacts()
    for contact in contacts:
        if contact["id"] == contact_id:
            return contact
    return None

# API Endpoints
@app.get("/")
def root():
    """Serve the main HTML file"""
    return FileResponse("index.html")

@app.get("/styles.css")
def serve_css():
    """Serve CSS file"""
    return FileResponse("styles.css", media_type="text/css")

@app.get("/script.js")
def serve_js():
    """Serve JavaScript file"""
    return FileResponse("script.js", media_type="application/javascript")

@app.get("/api/contacts")
def get_all_contacts():
    """Get all contacts from CSV"""
    try:
        contacts = read_csv_contacts()
        return contacts
    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve contacts")

@app.post("/api/contacts")
def create_contact(contact: Contact):
    """Create a new contact in CSV"""
    try:
        contacts = read_csv_contacts()
        new_id = get_next_id()
        
        new_contact = {
            "id": new_id,
            "name": contact.name,
            "email": contact.email,
            "phone": contact.phone,
            "company": contact.company
        }
        
        contacts.append(new_contact)
        write_csv_contacts(contacts)
        
        return new_contact
    except Exception as e:
        print(f"Error creating contact: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create contact: {str(e)}")

@app.get("/api/contacts/{contact_id}")
def get_contact(contact_id: int):
    """Get a specific contact"""
    contact = find_contact_by_id(contact_id)
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    
    return contact

@app.put("/api/contacts/{contact_id}")
def update_contact(contact_id: int, contact_update: ContactUpdate):
    """Update a contact"""
    try:
        contacts = read_csv_contacts()
        contact = find_contact_by_id(contact_id)
        
        if not contact:
            raise HTTPException(status_code=404, detail="Contact not found")
        
        # Update fields if provided
        if contact_update.name:
            contact["name"] = contact_update.name
        if contact_update.email:
            contact["email"] = contact_update.email
        if contact_update.phone:
            contact["phone"] = contact_update.phone
        if contact_update.company:
            contact["company"] = contact_update.company
        
        # Find and update in the list
        for i, c in enumerate(contacts):
            if c["id"] == contact_id:
                contacts[i] = contact
                break
        
        write_csv_contacts(contacts)
        
        return contact
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error updating contact: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to update contact: {str(e)}")

@app.delete("/api/contacts/{contact_id}")
def delete_contact(contact_id: int):
    """Delete a contact"""
    try:
        contacts = read_csv_contacts()
        contact = find_contact_by_id(contact_id)
        
        if not contact:
            raise HTTPException(status_code=404, detail="Contact not found")
        
        # Remove contact from list
        contacts = [c for c in contacts if c["id"] != contact_id]
        write_csv_contacts(contacts)
        
        return {"message": "Contact deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error deleting contact: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to delete contact: {str(e)}")

if __name__ == "__main__":
    ensure_csv_exists()
    print("📇 Contact Manager API")
    print(f"✓ CSV Storage: {CSV_FILE}")
    print(f"✓ Loaded {len(read_csv_contacts())} contacts from CSV")
    print("\n🚀 Starting server at http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
