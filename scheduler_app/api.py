import frappe
from frappe.model.document import Document
from typing import List, Dict, Any
from datetime import datetime, timedelta
import json

@frappe.whitelist(allow_guest=True)
def get_csrf_token():
    """Get a valid CSRF token for the session."""
    return frappe.session.csrf_token


def _build_event_filters(start: str | None, end: str | None) -> List[List[Any]]:
    filters: List[List[Any]] = []
    if start:
        filters.append(["start_time", ">=", start])
    if end:
        filters.append(["end_time", "<=", end])
    return filters


@frappe.whitelist(allow_guest=True)
def get_events(start: str | None = None, end: str | None = None, resource: str | None = None) -> List[Dict[str, Any]]:
    """Get all events/appointments with optional filtering"""
    try:
        filters = _build_event_filters(start, end)
        
        # Add resource filter if provided
        if resource:
            filters.append(["resource", "=", resource])
        
        events = frappe.get_all(
            "Appointments",
            filters=filters,
            fields=[
                "name as id",
                "customer as title",
                "start_time as start",
                "end_time as end",
                "category",
                "all_day",
                "status",
                "recurring",
                "rrule",
                "resource",
                "assigned_to"
            ],
            order_by="start_time asc",
            ignore_permissions=True,
        )
        
        # Ensure category defaults and format dates properly
        for event in events:
            event['category'] = event.get('category') or 'meeting'
            event['all_day'] = bool(event.get('all_day', 0))
            event['recurring'] = bool(event.get('recurring', 0))
            
            # Add resource ID for FullCalendar
            if event.get('resource'):
                event['resourceId'] = event['resource']
            
            # Add color coding based on category
            event_colors = {
                'meeting': {'backgroundColor': '#714b67', 'borderColor': '#714b67', 'textColor': '#fff'},
                'call': {'backgroundColor': '#0052cc', 'borderColor': '#0052cc', 'textColor': '#fff'},
                'appointment': {'backgroundColor': '#eef3fb', 'borderColor': '#714b67', 'textColor': '#714b67'},
                'task': {'backgroundColor': '#f8f9fa', 'borderColor': '#714b67', 'textColor': '#714b67'},
                'break': {'backgroundColor': '#6c757d', 'borderColor': '#6c757d', 'textColor': '#fff'}
            }
            
            category = event.get('category', 'meeting')
            if category in event_colors:
                event.update(event_colors[category])
        
        return events
        frappe.log_error(f"get_events error: {str(e)}", "Scheduler API")
        return []


@frappe.whitelist(allow_guest=True)
def get_csrf_token():
    """Get a valid CSRF token for the session."""
    return frappe.session.csrf_token


@frappe.whitelist(allow_guest=True)
def get_resources() -> List[Dict[str, Any]]:
    """Get all active resources for the calendar"""
    try:
        # Check cache first
        cached = frappe.cache().get_value("scheduler_resources")
        if cached:
            return json.loads(cached)
        
        resources = frappe.get_all(
            "Resource",
            filters={"is_active": 1},
            fields=["name as id", "resource_name as title", "resource_type", "color", "capacity"],
            order_by="resource_name asc",
            ignore_permissions=True
        )
        
        # Format for FullCalendar
        for resource in resources:
            resource['eventColor'] = resource.get('color', '#714b67')
        
        # Cache for 5 minutes
        frappe.cache().set_value("scheduler_resources", json.dumps(resources), expires_in_sec=300)
        
        return resources
    except Exception as e:
        frappe.log_error(f"get_resources error: {str(e)}", "Scheduler API")
        return []
            ignore_permissions=True
        )
        
        # Format for FullCalendar
        for resource in resources:
            resource['eventColor'] = resource.get('color', '#714b67')
        
        # Cache for 5 minutes
        frappe.cache().set_value("scheduler_resources", json.dumps(resources), expires_in_sec=300)
        
        return resources
    except Exception as e:
        frappe.log_error(f"get_resources error: {str(e)}", "Scheduler API")
        return []


@frappe.whitelist(allow_guest=True)
def check_availability(resource: str, start: str, end: str, exclude_event: str | None = None) -> Dict[str, Any]:
    """Check if a resource is available for the given time slot"""
    try:
        # Get resource details
        resource_doc = frappe.get_doc("Resource", resource)
        
        if not resource_doc.is_active:
            return {"available": False, "reason": "Resource is not active"}
        
        # Check for conflicting appointments
        filters = [
            ["resource", "=", resource],
            ["status", "!=", "Cancelled"],
            ["start_time", "<", end],
            ["end_time", ">", start]
        ]
        
        if exclude_event:
            filters.append(["name", "!=", exclude_event])
        
        conflicts = frappe.get_all(
            "Appointments",
            filters=filters,
            fields=["name", "customer", "start_time", "end_time"],
            ignore_permissions=True
        )
        
        # Check capacity
        if len(conflicts) >= resource_doc.capacity:
            return {
                "available": False,
                "reason": f"Resource is at full capacity ({resource_doc.capacity})",
                "conflicts": conflicts
            }
        
        # Check working hours
        start_dt = datetime.fromisoformat(start.replace('Z', '+00:00'))
        day_name = start_dt.strftime('%A')
        
        working_hours = [wh for wh in resource_doc.working_hours if wh.day_of_week == day_name and wh.is_working_day]
        
        if working_hours:
            start_time = start_dt.time()
            for wh in working_hours:
                if wh.start_time <= start_time <= wh.end_time:
                    return {"available": True, "conflicts": conflicts}
            
            return {"available": False, "reason": f"Outside working hours for {day_name}"}
        
        return {"available": True, "conflicts": conflicts}
        
    except Exception as e:
        frappe.log_error(f"check_availability error: {str(e)}", "Scheduler API")
        return {"available": False, "reason": str(e)}


@frappe.whitelist(allow_guest=True)
def book_slot(
    customer: str, 
    start: str, 
    end: str, 
    category: str = "meeting", 
    all_day: bool = False, 
    recurring: bool = False, 
    rrule: str = "", 
    resource: str = "", 
    assigned_to: str | None = None,
    resourceId: str = ""
) -> Dict[str, Any]:
    """Book a new appointment slot"""
    try:
        # Convert string 'true'/'false' to boolean if needed
        if isinstance(all_day, str):
            all_day = all_day.lower() in ('true', '1', 'yes')
        if isinstance(recurring, str):
            recurring = recurring.lower() in ('true', '1', 'yes')
        
        # Use resourceId if resource is not provided
        if not resource and resourceId:
            resource = resourceId
        
        # Check availability if resource is specified
        if resource:
            availability = check_availability(resource, start, end)
            if not availability.get("available"):
                return {
                    "status": "error", 
                    "message": f"Resource not available: {availability.get('reason')}"
                }
        
        doc: Document = frappe.get_doc({
            "doctype": "Appointments",
            "customer": customer or "Guest",
            "start_time": start,
            "end_time": end,
            "category": category or "meeting",
            "all_day": int(all_day),
            "recurring": int(recurring),
            "rrule": rrule or "",
            "resource": resource or "",
            "assigned_to": assigned_to,
            "status": "Scheduled"
        })
        doc.insert(ignore_permissions=True)
        frappe.db.commit()
        
        return {"status": "success", "id": doc.name, "message": "Appointment booked successfully"}
    except Exception as e:
        frappe.log_error(f"book_slot error: {str(e)}", "Scheduler API")
        return {"status": "error", "message": str(e)}


@frappe.whitelist(allow_guest=True)
def update_event(
    id: str, 
    start: str, 
    end: str, 
    customer: str | None = None,
    category: str | None = None, 
    all_day: bool | None = None, 
    recurring: bool | None = None, 
    rrule: str | None = None, 
    resource: str | None = None,
    resourceId: str | None = None,
    assigned_to: str | None = None
) -> Dict[str, Any]:
    """Update an existing appointment"""
    try:
        doc: Document = frappe.get_doc("Appointments", id)
        
        # Use resourceId if resource is not provided
        if resourceId and not resource:
            resource = resourceId
        
        # Check availability if resource changed or time changed
        if resource and (resource != doc.resource or start != str(doc.start_time) or end != str(doc.end_time)):
            availability = check_availability(resource, start, end, exclude_event=id)
            if not availability.get("available"):
                return {
                    "status": "error",
                    "message": f"Resource not available: {availability.get('reason')}"
                }
        
        doc.start_time = start
        doc.end_time = end
        
        if customer is not None:
            doc.customer = customer
        if category is not None:
            doc.category = category
        if all_day is not None:
            doc.all_day = int(all_day)
        if recurring is not None:
            doc.recurring = int(recurring)
        if rrule is not None:
            doc.rrule = rrule
        if resource is not None:
            doc.resource = resource
        if assigned_to is not None:
            doc.assigned_to = assigned_to
        
        doc.save(ignore_permissions=True)
        frappe.db.commit()
        
        return {"status": "success", "message": "Appointment updated successfully"}
    except Exception as e:
        frappe.log_error(f"update_event error: {str(e)}", "Scheduler API")
        return {"status": "error", "message": str(e)}


@frappe.whitelist(allow_guest=True)
def delete_event(id: str) -> Dict[str, Any]:
    """Delete an appointment"""
    try:
        frappe.delete_doc("Appointments", id, ignore_permissions=True)
        frappe.db.commit()
        return {"status": "success", "message": "Appointment deleted successfully"}
    except Exception as e:
        frappe.log_error(f"delete_event error: {str(e)}", "Scheduler API")
        return {"status": "error", "message": str(e)}


@frappe.whitelist(allow_guest=True)
def get_available_slots(resource: str, date: str, duration: int = 60) -> List[Dict[str, Any]]:
    """Get available time slots for a resource on a given date"""
    try:
        resource_doc = frappe.get_doc("Resource", resource)
        
        if not resource_doc.is_active:
            return []
        
        # Parse date
        date_obj = datetime.fromisoformat(date.replace('Z', '+00:00'))
        day_name = date_obj.strftime('%A')
        
        # Get working hours for the day
        working_hours = [wh for wh in resource_doc.working_hours if wh.day_of_week == day_name and wh.is_working_day]
        
        if not working_hours:
            return []
        
        available_slots = []
        
        for wh in working_hours:
            # Create datetime objects for start and end
            start_dt = datetime.combine(date_obj.date(), wh.start_time)
            end_dt = datetime.combine(date_obj.date(), wh.end_time)
            
            # Generate slots
            current = start_dt
            while current + timedelta(minutes=duration) <= end_dt:
                slot_end = current + timedelta(minutes=duration)
                
                # Check if slot is available
                availability = check_availability(
                    resource,
                    current.isoformat(),
                    slot_end.isoformat()
                )
                
                if availability.get("available"):
                    available_slots.append({
                        "start": current.isoformat(),
                        "end": slot_end.isoformat(),
                        "title": f"Available ({duration} min)"
                    })
                
                # Move to next slot (30 min intervals)
                current += timedelta(minutes=30)
        
        return available_slots
        
    except Exception as e:
        frappe.log_error(f"get_available_slots error: {str(e)}", "Scheduler API")
        return []
