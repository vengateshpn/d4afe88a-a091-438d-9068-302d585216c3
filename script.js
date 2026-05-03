let currentEditingId = null;
const API_URL = 'http://localhost:8000/api/contacts';

// Show Toast Notification
function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    document.body.appendChild(toast);

    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// Fetch and Display All Contacts
async function loadContacts() {
    try {
        const response = await fetch(API_URL);
        const contacts = await response.json();
        
        const contactsList = document.getElementById('contactsList');
        
        if (contacts.length === 0) {
            contactsList.innerHTML = `
                <div class="empty-state">
                    <p>No contacts yet. Add one to get started! 👇</p>
                </div>
            `;
            return;
        }

        contactsList.innerHTML = contacts
            .map(contact => `
                <div class="contact-card">
                    <div class="contact-name">${contact.name}</div>
                    <div class="contact-info">
                        <div class="contact-item">
                            <span>Email:</span>
                            <span>${contact.email}</span>
                        </div>
                        <div class="contact-item">
                            <span>Phone:</span>
                            <span>${contact.phone}</span>
                        </div>
                        <div class="contact-item">
                            <span>Company:</span>
                            <span>${contact.company}</span>
                        </div>
                    </div>
                    <div class="contact-actions">
                        <button class="btn-edit" onclick="openEditModal(${contact.id}, '${contact.name}', '${contact.email}', '${contact.phone}', '${contact.company}')">Edit</button>
                        <button class="btn-delete" onclick="deleteContact(${contact.id})">Delete</button>
                    </div>
                </div>
            `)
            .join('');
    } catch (error) {
        console.error('Error loading contacts:', error);
        showToast('Failed to load contacts', 'error');
    }
}

// Add New Contact
document.getElementById('contactForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const name = document.getElementById('name').value;
    const email = document.getElementById('email').value;
    const phone = document.getElementById('phone').value;
    const company = document.getElementById('company').value;

    try {
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ name, email, phone, company })
        });

        if (response.ok) {
            showToast('Contact added successfully!');
            document.getElementById('contactForm').reset();
            loadContacts();
        } else {
            showToast('Failed to add contact', 'error');
        }
    } catch (error) {
        console.error('Error adding contact:', error);
        showToast('Error adding contact', 'error');
    }
});

// Open Edit Modal
function openEditModal(id, name, email, phone, company) {
    currentEditingId = id;
    document.getElementById('editName').value = name;
    document.getElementById('editEmail').value = email;
    document.getElementById('editPhone').value = phone;
    document.getElementById('editCompany').value = company;
    document.getElementById('editModal').classList.add('active');
}

// Close Edit Modal
function closeEditModal() {
    document.getElementById('editModal').classList.remove('active');
    currentEditingId = null;
}

// Save Edited Contact
document.getElementById('editForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const name = document.getElementById('editName').value;
    const email = document.getElementById('editEmail').value;
    const phone = document.getElementById('editPhone').value;
    const company = document.getElementById('editCompany').value;

    try {
        const response = await fetch(`${API_URL}/${currentEditingId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ name, email, phone, company })
        });

        if (response.ok) {
            showToast('Contact updated successfully!');
            closeEditModal();
            loadContacts();
        } else {
            showToast('Failed to update contact', 'error');
        }
    } catch (error) {
        console.error('Error updating contact:', error);
        showToast('Error updating contact', 'error');
    }
});

// Delete Contact
async function deleteContact(id) {
    if (!confirm('Are you sure you want to delete this contact?')) {
        return;
    }

    try {
        const response = await fetch(`${API_URL}/${id}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            showToast('Contact deleted successfully!');
            loadContacts();
        } else {
            showToast('Failed to delete contact', 'error');
        }
    } catch (error) {
        console.error('Error deleting contact:', error);
        showToast('Error deleting contact', 'error');
    }
}

// Close modal when clicking outside
document.getElementById('editModal').addEventListener('click', (e) => {
    if (e.target === document.getElementById('editModal')) {
        closeEditModal();
    }
});

// Load contacts on page load
loadContacts();
