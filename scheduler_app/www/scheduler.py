import frappe

def get_context(context):
    """Context for scheduler page"""
    context.no_cache = 1
    context.show_sidebar = False
    
    # Add page title and meta
    context.title = "Scheduler - Appointment Calendar"
    context.description = "Modern appointment scheduling calendar"
    
    # Check if user has permission
    if frappe.session.user == "Guest":
        frappe.throw("Please login to access the scheduler", frappe.PermissionError)

    
    return context
