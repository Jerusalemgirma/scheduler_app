import frappe
from frappe.model.document import Document

class Resource(Document):
    def validate(self):
        """Validate resource data"""
        if not self.color:
            self.color = "#714b67"
        
        if not self.capacity or self.capacity < 1:
            self.capacity = 1
    
    def on_update(self):
        """Clear cache when resource is updated"""
        frappe.cache().delete_value("scheduler_resources")
