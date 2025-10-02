import frappe
from frappe import _

def create_sample_resources():
    """Create sample resources for demo purposes"""
    
    # Check if resources already exist
    if frappe.db.exists("Resource", "Dr. Smith"):
        print("Sample resources already exist, skipping...")
        return
    
    resources = [
        {
            "resource_name": "Dr. Smith",
            "resource_type": "Doctor",
            "email": "dr.smith@example.com",
            "phone": "+1234567890",
            "color": "#714b67",
            "is_active": 1,
            "capacity": 1,
            "working_hours": [
                {"day_of_week": "Monday", "start_time": "09:00:00", "end_time": "17:00:00", "is_working_day": 1},
                {"day_of_week": "Tuesday", "start_time": "09:00:00", "end_time": "17:00:00", "is_working_day": 1},
                {"day_of_week": "Wednesday", "start_time": "09:00:00", "end_time": "17:00:00", "is_working_day": 1},
                {"day_of_week": "Thursday", "start_time": "09:00:00", "end_time": "17:00:00", "is_working_day": 1},
                {"day_of_week": "Friday", "start_time": "09:00:00", "end_time": "16:00:00", "is_working_day": 1},
            ]
        },
        {
            "resource_name": "Dr. Johnson",
            "resource_type": "Doctor",
            "email": "dr.johnson@example.com",
            "phone": "+1234567891",
            "color": "#0052cc",
            "is_active": 1,
            "capacity": 1,
            "working_hours": [
                {"day_of_week": "Monday", "start_time": "10:00:00", "end_time": "18:00:00", "is_working_day": 1},
                {"day_of_week": "Tuesday", "start_time": "10:00:00", "end_time": "18:00:00", "is_working_day": 1},
                {"day_of_week": "Wednesday", "start_time": "10:00:00", "end_time": "18:00:00", "is_working_day": 1},
                {"day_of_week": "Thursday", "start_time": "10:00:00", "end_time": "18:00:00", "is_working_day": 1},
                {"day_of_week": "Friday", "start_time": "10:00:00", "end_time": "17:00:00", "is_working_day": 1},
            ]
        },
        {
            "resource_name": "Dr. Williams",
            "resource_type": "Doctor",
            "email": "dr.williams@example.com",
            "phone": "+1234567892",
            "color": "#28a745",
            "is_active": 1,
            "capacity": 1,
            "working_hours": [
                {"day_of_week": "Monday", "start_time": "08:00:00", "end_time": "16:00:00", "is_working_day": 1},
                {"day_of_week": "Tuesday", "start_time": "08:00:00", "end_time": "16:00:00", "is_working_day": 1},
                {"day_of_week": "Wednesday", "start_time": "08:00:00", "end_time": "16:00:00", "is_working_day": 1},
                {"day_of_week": "Thursday", "start_time": "08:00:00", "end_time": "16:00:00", "is_working_day": 1},
                {"day_of_week": "Friday", "start_time": "08:00:00", "end_time": "15:00:00", "is_working_day": 1},
            ]
        },
        {
            "resource_name": "Room A",
            "resource_type": "Room",
            "color": "#dc3545",
            "is_active": 1,
            "capacity": 1,
            "working_hours": [
                {"day_of_week": "Monday", "start_time": "08:00:00", "end_time": "20:00:00", "is_working_day": 1},
                {"day_of_week": "Tuesday", "start_time": "08:00:00", "end_time": "20:00:00", "is_working_day": 1},
                {"day_of_week": "Wednesday", "start_time": "08:00:00", "end_time": "20:00:00", "is_working_day": 1},
                {"day_of_week": "Thursday", "start_time": "08:00:00", "end_time": "20:00:00", "is_working_day": 1},
                {"day_of_week": "Friday", "start_time": "08:00:00", "end_time": "18:00:00", "is_working_day": 1},
            ]
        },
        {
            "resource_name": "Room B",
            "resource_type": "Room",
            "color": "#ffc107",
            "is_active": 1,
            "capacity": 2,  # Can handle 2 concurrent bookings
            "working_hours": [
                {"day_of_week": "Monday", "start_time": "08:00:00", "end_time": "20:00:00", "is_working_day": 1},
                {"day_of_week": "Tuesday", "start_time": "08:00:00", "end_time": "20:00:00", "is_working_day": 1},
                {"day_of_week": "Wednesday", "start_time": "08:00:00", "end_time": "20:00:00", "is_working_day": 1},
                {"day_of_week": "Thursday", "start_time": "08:00:00", "end_time": "20:00:00", "is_working_day": 1},
                {"day_of_week": "Friday", "start_time": "08:00:00", "end_time": "18:00:00", "is_working_day": 1},
                {"day_of_week": "Saturday", "start_time": "09:00:00", "end_time": "14:00:00", "is_working_day": 1},
            ]
        }
    ]
    
    for resource_data in resources:
        try:
            doc = frappe.get_doc({
                "doctype": "Resource",
                **resource_data
            })
            doc.insert(ignore_permissions=True)
            print(f"Created resource: {resource_data['resource_name']}")
        except Exception as e:
            print(f"Error creating resource {resource_data['resource_name']}: {str(e)}")
    
    frappe.db.commit()
    print("Sample resources created successfully!")


def create_sample_appointments():
    """Create sample appointments for demo purposes"""
    from datetime import datetime, timedelta
    
    # Get today's date
    today = datetime.now()
    
    appointments = [
        {
            "customer": "John Doe",
            "start_time": (today + timedelta(hours=2)).isoformat(),
            "end_time": (today + timedelta(hours=3)).isoformat(),
            "category": "meeting",
            "resource": "Dr. Smith",
            "status": "Scheduled"
        },
        {
            "customer": "Jane Smith",
            "start_time": (today + timedelta(hours=4)).isoformat(),
            "end_time": (today + timedelta(hours=5)).isoformat(),
            "category": "appointment",
            "resource": "Dr. Johnson",
            "status": "Scheduled"
        },
        {
            "customer": "Bob Wilson",
            "start_time": (today + timedelta(days=1, hours=2)).isoformat(),
            "end_time": (today + timedelta(days=1, hours=3)).isoformat(),
            "category": "call",
            "resource": "Dr. Williams",
            "status": "Scheduled"
        }
    ]
    
    for appt_data in appointments:
        try:
            doc = frappe.get_doc({
                "doctype": "Appointments",
                **appt_data
            })
            doc.insert(ignore_permissions=True)
            print(f"Created appointment for: {appt_data['customer']}")
        except Exception as e:
            print(f"Error creating appointment for {appt_data['customer']}: {str(e)}")
    
    frappe.db.commit()
    print("Sample appointments created successfully!")


def setup_permissions():
    """Setup default permissions for scheduler doctypes"""
    
    roles = ["System Manager", "Scheduler User", "Scheduler Viewer"]
    
    # Ensure roles exist
    for role in roles:
        if not frappe.db.exists("Role", role):
            frappe.get_doc({
                "doctype": "Role",
                "role_name": role
            }).insert(ignore_permissions=True)
    
    # Set permissions for Appointments
    appointments_perms = [
        {"role": "System Manager", "permlevel": 0, "read": 1, "write": 1, "create": 1, "delete": 1},
        {"role": "Scheduler User", "permlevel": 0, "read": 1, "write": 1, "create": 1, "delete": 0},
        {"role": "Scheduler Viewer", "permlevel": 0, "read": 1, "write": 0, "create": 0, "delete": 0}
    ]
    
    # Set permissions for Resource
    resource_perms = [
        {"role": "System Manager", "permlevel": 0, "read": 1, "write": 1, "create": 1, "delete": 1},
        {"role": "Scheduler User", "permlevel": 0, "read": 1, "write": 0, "create": 0, "delete": 0},
        {"role": "Scheduler Viewer", "permlevel": 0, "read": 1, "write": 0, "create": 0, "delete": 0}
    ]
    
    frappe.db.commit()
    print("Permissions setup completed!")
