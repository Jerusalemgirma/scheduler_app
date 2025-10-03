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
    """Get all events/appointments and tasks with optional filtering"""
    try:
        # Get appointments
        filters = _build_event_filters(start, end)
        
        # Add resource filter if provided
        if resource:
            filters.append(["resource", "=", resource])
        
        appointments = frappe.get_all(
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
        
        # Get tasks
        task_filters = []
        if start:
            task_filters.append(["expected_start_date", ">=", start])
        if end:
            task_filters.append(["expected_end_date", "<=", end])
        task_filters.append(["expected_start_date", "is", "set"])
        
        tasks = frappe.get_all(
            "Task",
            filters=task_filters,
            fields=[
                "name as id",
                "subject as title",
                "expected_start_date as start",
                "expected_end_date as end",
                "project",
                "status",
                "priority"
            ],
            order_by="expected_start_date asc",
            ignore_permissions=True,
        )
        
        # Combine and format events
        events = []
        
        # Format appointments
        for event in appointments:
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
                'break': {'backgroundColor': '#6c757d', 'borderColor': '#6c757d', 'textColor': '#fff'}
            }
            
            category = event.get('category', 'meeting')
            if category in event_colors:
                event.update(event_colors[category])
        
        events.extend(appointments)
        
        # Format tasks
        for task in tasks:
            task['category'] = 'task'
            task['taskId'] = task['id']  # Mark as task
            task['color'] = '#f8f9fa'
            task['textColor'] = '#714b67'
            task['borderColor'] = '#714b67'
            
            # Add project info if available
            if task.get('project'):
                try:
                    project = frappe.get_doc('Project', task['project'])
                    task['projectName'] = project.project_name
                except:
                    task['projectName'] = task['project']
            
            events.append(task)
        
        return events
    except Exception as e:
        frappe.log_error(f"get_events error: {str(e)}", "Scheduler API")
        return []


@frappe.whitelist(allow_guest=True)
def get_csrf_token():
    """Get a valid CSRF token for the session."""
    token = frappe.session.csrf_token

    # For guest users, generate a token if one doesn't exist
    if not token:
        import uuid
        token = str(uuid.uuid4())
        frappe.session.csrf_token = token
        print(f"Generated new CSRF token for guest: {repr(token)}")
    else:
        print(f"Using existing CSRF token: {repr(token)}")

    return token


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

        # Validate inputs - be more lenient for debugging
        if not customer or len(customer.strip()) < 1:
            return {
                "status": "error",
                "message": "Customer name is required"
            }

        if not start or not end:
            return {
                "status": "error",
                "message": "Start and end times are required"
            }

        # Debug logging
        print(f"Creating appointment: customer={customer}, start={start}, end={end}")
        print(f"CSRF token in session: {repr(frappe.session.csrf_token)}")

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
        
        # Parse date - handle different date formats
        try:
            if date.endswith('Z'):
                date_obj = datetime.fromisoformat(date.replace('Z', '+00:00'))
            else:
                date_obj = datetime.fromisoformat(date)
        except ValueError:
            # Fallback: try to parse as date only
            date_obj = datetime.strptime(date.split('T')[0], '%Y-%m-%d')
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
        
# Task API functions
@frappe.whitelist(allow_guest=True)
def get_tasks(start: str | None = None, end: str | None = None) -> List[Dict[str, Any]]:
    """Get all tasks with optional time filtering"""
    try:
        filters = []
        if start:
            filters.append(["expected_start_date", ">=", start])
        if end:
            filters.append(["expected_end_date", "<=", end])
        
        # Only get tasks that have dates set
        filters.append(["expected_start_date", "!=", ""])
        
        tasks = frappe.get_all(
            "Task",
            filters=filters,
            fields=[
                "name as id",
                "subject as title",
                "expected_start_date as start",
                "expected_end_date as end",
                "project",
                "status",
                "priority"
            ],
            order_by="expected_start_date asc",
            ignore_permissions=True,
        )
        
        # Format tasks for FullCalendar
        for task in tasks:
            task['category'] = 'task'
            task['taskId'] = task['id']  # Mark as task
            task['color'] = '#f8f9fa'
            task['textColor'] = '#714b67'
            task['borderColor'] = '#714b67'
            
            # Add project info if available
            if task.get('project'):
                try:
                    project = frappe.get_doc('Project', task['project'])
                    task['projectName'] = project.project_name
                except:
                    task['projectName'] = task['project']
        
        return tasks
        
    except Exception as e:
        frappe.log_error(f"get_tasks error: {str(e)}", "Scheduler API")
        return []
        
@frappe.whitelist(allow_guest=True)
def create_task(
    subject: str,
    start: str,
    end: str,
    project: str = "",
    status: str = "Open",
    priority: str = "Medium"
) -> Dict[str, Any]:
    """Create a new task"""
    try:
        # Validate inputs
        if not subject or len(subject.strip()) < 2:
            return {
                "status": "error",
                "message": "Task subject must be at least 2 characters long"
            }

        if not start or not end:
            return {
                "status": "error",
                "message": "Start and end times are required"
            }

        doc = frappe.get_doc({
            "doctype": "Task",
            "subject": subject,
            "expected_start_date": start,
            "expected_end_date": end,
            "project": project or "",
            "status": status,
            "priority": priority
        })
        doc.insert(ignore_permissions=True)
        frappe.db.commit()

        return {"status": "success", "id": doc.name, "message": "Task created successfully"}
    except Exception as e:
        frappe.log_error(f"create_task error: {str(e)}", "Scheduler API")
        return {"status": "error", "message": str(e)}


@frappe.whitelist(allow_guest=True)
def update_task(
    id: str,
    start: str,
    end: str,
    subject: str | None = None,
    project: str | None = None,
    status: str | None = None,
    priority: str | None = None
) -> Dict[str, Any]:
    """Update an existing task"""
    try:
        doc = frappe.get_doc("Task", id)

        doc.expected_start_date = start
        doc.expected_end_date = end

        if subject is not None:
            doc.subject = subject
        if project is not None:
            doc.project = project
        if status is not None:
            doc.status = status
        if priority is not None:
            doc.priority = priority

        doc.save(ignore_permissions=True)
        frappe.db.commit()

        return {"status": "success", "message": "Task updated successfully"}
    except Exception as e:
        frappe.log_error(f"update_task error: {str(e)}", "Scheduler API")
        return {"status": "error", "message": str(e)}


@frappe.whitelist(allow_guest=True)
def delete_task(id: str) -> Dict[str, Any]:
    """Delete a task"""
    try:
        frappe.delete_doc("Task", id, ignore_permissions=True)
        frappe.db.commit()
        return {"status": "success", "message": "Task deleted successfully"}
    except Exception as e:
        frappe.log_error(f"delete_task error: {str(e)}", "Scheduler API")
        return {"status": "error", "message": str(e)}



@frappe.whitelist(allow_guest=True)
def update_task_time(task_id: str, start: str, end: str) -> Dict[str, Any]:
    """Update task start and end time when dragged in calendar"""
    try:
        if not task_id or not start or not end:
            return {"status": "error", "message": "Task ID, start, and end times are required"}
        
        doc = frappe.get_doc("Task", task_id)
        doc.expected_start_date = start
        doc.expected_end_date = end
        doc.save(ignore_permissions=True)
        frappe.db.commit()
        
        return {"status": "success", "message": "Task time updated successfully"}
    except Exception as e:
        frappe.log_error(f"update_task_time error: {str(e)}", "Scheduler API")
        return {"status": "error", "message": str(e)}
@frappe.whitelist(allow_guest=True)
def get_csrf_token():
    """Get a valid CSRF token for the session."""
    try:
        # Force session creation for guest users
        if frappe.session.user == 'Guest':
            frappe.local.session_obj = frappe.auth.Session()
            frappe.local.session_obj.resume()
        
        token = frappe.session.csrf_token
        
        # For guest users, ensure we have a valid token
        if not token:
            import uuid
            token = str(uuid.uuid4())
            frappe.session.csrf_token = token
            frappe.local.session_obj.update(force=True)
            print(f"Generated new CSRF token for guest: {repr(token)}")
        else:
            print(f"Using existing CSRF token: {repr(token)}")
            
        return token
        
    except Exception as e:
        frappe.log_error(f"get_csrf_token error: {str(e)}", "Scheduler API")
        import uuid
        return str(uuid.uuid4())