import json, csv, re, os

DATA_FILE = "contacts.json"

def load_contacts():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

def save_contacts(contacts):
    with open(DATA_FILE, "w") as f:
        json.dump(contacts, f, indent=2)

def validate_phone(phone):
    return re.fullmatch(r"\+?\d{7,15}", phone) is not None

def validate_email(email):
    return re.fullmatch(r"[^@]+@[^@]+\.[^@]+", email) is not None

def add_contact(contacts):
    name = input("Name: ").strip()
    phone = input("Phone: ").strip()
    email = input("Email: ").strip()
    address = input("Address: ").strip()
    if not validate_phone(phone):
        print("Invalid phone number."); return
    if not validate_email(email):
        print("Invalid email format."); return
    contacts.append({"name": name, "phone": phone, "email": email, "address": address})
    save_contacts(contacts)
    print("Contact added.")

def view_contacts(contacts):
    if not contacts:
        print("No contacts found."); return
    for i, c in enumerate(contacts, 1):
        print(f"{i}. {c['name']} - {c['phone']} - {c['email']} - {c['address']}")

def search_contacts(contacts):
    term = input("Search term: ").lower()
    results = [c for c in contacts if term in c['name'].lower() or term in c['phone'] or term in c['email'].lower()]
    if not results:
        print("No matches found."); return
    for c in results:
        print(f"{c['name']} - {c['phone']} - {c['email']} - {c['address']}")

def edit_contact(contacts):
    view_contacts(contacts)
    try:
        idx = int(input("Enter contact number to edit: ")) - 1
        if idx < 0 or idx >= len(contacts): raise ValueError
    except ValueError:
        print("Invalid selection."); return
    c = contacts[idx]
    c['name'] = input(f"Name [{c['name']}]: ") or c['name']
    phone = input(f"Phone [{c['phone']}]: ")
    if phone and not validate_phone(phone):
        print("Invalid phone number."); return
    c['phone'] = phone or c['phone']
    email = input(f"Email [{c['email']}]: ")
    if email and not validate_email(email):
        print("Invalid email."); return
    c['email'] = email or c['email']
    c['address'] = input(f"Address [{c['address']}]: ") or c['address']
    save_contacts(contacts)
    print("Contact updated.")

def delete_contact(contacts):
    view_contacts(contacts)
    try:
        idx = int(input("Enter contact number to delete: ")) - 1
        if idx < 0 or idx >= len(contacts): raise ValueError
    except ValueError:
        print("Invalid selection."); return
    contacts.pop(idx)
    save_contacts(contacts)
    print("Contact deleted.")

def export_to_csv(contacts):
    with open("contacts.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "phone", "email", "address"])
        writer.writeheader()
        writer.writerows(contacts)
    print("Contacts exported to contacts.csv.")

def main():
    contacts = load_contacts()
    actions = {
        "1": add_contact,
        "2": view_contacts,
        "3": search_contacts,
        "4": edit_contact,
        "5": delete_contact,
        "6": export_to_csv,
        "7": exit
    }
    while True:
        print("\n1. Add\n2. View\n3. Search\n4. Edit\n5. Delete\n6. Export CSV\n7. Exit")
        choice = input("Choose: ")
        action = actions.get(choice)
        if action:
            action(contacts)
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()
