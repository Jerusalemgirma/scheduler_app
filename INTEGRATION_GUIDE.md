# Flora Hub Integration Guide

## Overview

This guide explains how to integrate the Scheduler App with Flora Hub. The scheduler is fully functional and ready to be embedded or linked from Flora Hub.

## Integration Options

### Option 1: Direct Link (Easiest)

Add a link to the scheduler in Flora Hub's navigation or workspace.

**In Flora Hub workspace configuration:**

```python
# flora_hub/flora_hub/config/desktop.py
from frappe import _

def get_data():
    return [
        {
            "module_name": "Scheduler",
            "color": "#714b67",
            "icon": "octicon octicon-calendar",
            "type": "link",
            "link": "/scheduler",
            "label": _("Appointment Scheduler")
        }
    ]
```

### Option 2: Iframe Embed

Embed the scheduler as an iframe in a Flora Hub page.

**Create page in Flora Hub:**

```python
# flora_hub/flora_hub/page/appointments/appointments.py
import frappe

def get_context(context):
    context.no_cache = 1
    context.title = "Appointments"
    return context
```

```html
<!-- flora_hub/flora_hub/page/appointments/appointments.html -->
<!DOCTYPE html>
<html>
<head>
    <title>Appointments</title>
    <style>
        body, html {
            margin: 0;
            padding: 0;
            height: 100%;
            overflow: hidden;
        }
        #scheduler-frame {
            width: 100%;
            height: 100vh;
            border: none;
        }
    </style>
</head>
<body>
    <iframe id="scheduler-frame" src="/scheduler"></iframe>
</body>
</html>
```

### Option 3: Vue Component Import

Import the scheduler Vue components directly into Flora Hub.

**If Flora Hub uses Vue 3:**

```javascript
// In your Flora Hub Vue component
import SchedulerApp from '../../../scheduler_app/frontend/src/components/SchedulerApp.vue'

export default {
  name: 'FloraHubScheduler',
  components: {
    SchedulerApp
  },
  template: `
    <div class="flora-scheduler-wrapper">
      <SchedulerApp />
    </div>
  `
}
```

### Option 4: API Integration

Use the scheduler APIs to build custom scheduling interfaces in Flora Hub.

```javascript
// Example: Fetch appointments for a specific resource
async function getResourceAppointments(resourceId) {
  const response = await fetch(
    `/api/method/scheduler_app.api.get_events?resource=${resourceId}`
  )
  const data = await response.json()
  return data.message
}

// Example: Book appointment from Flora Hub
async function bookAppointment(appointmentData) {
  const response = await fetch('/api/method/scheduler_app.api.book_slot', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(appointmentData)
  })
  const result = await response.json()
  return result
}

// Example: Check availability before booking
async function checkAvailability(resource, start, end) {
  const response = await fetch('/api/method/scheduler_app.api.check_availability', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ resource, start, end })
  })
  const result = await response.json()
  return result.message
}
```

## Custom Integration Examples

### Example 1: Customer Portal Booking

Create a customer-facing booking page in Flora Hub:

```python
# flora_hub/flora_hub/page/book_appointment/book_appointment.py
import frappe
from frappe import _

def get_context(context):
    context.no_cache = 1
    
    # Get available resources
    resources = frappe.get_all(
        "Resource",
        filters={"is_active": 1},
        fields=["name", "resource_name", "resource_type"]
    )
    
    context.resources = resources
    context.title = _("Book Appointment")
    
    return context
```

```html
<!-- flora_hub/flora_hub/page/book_appointment/book_appointment.html -->
<div class="booking-form">
    <h2>Book an Appointment</h2>
    
    <form id="booking-form">
        <div class="form-group">
            <label>Select Service Provider</label>
            <select id="resource" required>
                {% for resource in resources %}
                <option value="{{ resource.name }}">
                    {{ resource.resource_name }} ({{ resource.resource_type }})
                </option>
                {% endfor %}
            </select>
        </div>
        
        <div class="form-group">
            <label>Your Name</label>
            <input type="text" id="customer" required>
        </div>
        
        <div class="form-group">
            <label>Date & Time</label>
            <input type="datetime-local" id="start" required>
        </div>
        
        <div class="form-group">
            <label>Duration (minutes)</label>
            <select id="duration">
                <option value="30">30 minutes</option>
                <option value="60" selected>1 hour</option>
                <option value="90">1.5 hours</option>
                <option value="120">2 hours</option>
            </select>
        </div>
        
        <button type="submit" class="btn btn-primary">Book Appointment</button>
    </form>
    
    <div id="message"></div>
</div>

<script>
document.getElementById('booking-form').addEventListener('submit', async (e) => {
    e.preventDefault()
    
    const resource = document.getElementById('resource').value
    const customer = document.getElementById('customer').value
    const start = new Date(document.getElementById('start').value).toISOString()
    const duration = parseInt(document.getElementById('duration').value)
    const end = new Date(new Date(start).getTime() + duration * 60000).toISOString()
    
    // Check availability first
    const availCheck = await fetch('/api/method/scheduler_app.api.check_availability', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ resource, start, end })
    })
    const availability = await availCheck.json()
    
    if (!availability.message.available) {
        document.getElementById('message').innerHTML = 
            `<div class="alert alert-danger">Not available: ${availability.message.reason}</div>`
        return
    }
    
    // Book the appointment
    const response = await fetch('/api/method/scheduler_app.api.book_slot', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            customer,
            start,
            end,
            resource,
            category: 'appointment'
        })
    })
    
    const result = await response.json()
    
    if (result.message.status === 'success') {
        document.getElementById('message').innerHTML = 
            '<div class="alert alert-success">Appointment booked successfully!</div>'
        document.getElementById('booking-form').reset()
    } else {
        document.getElementById('message').innerHTML = 
            `<div class="alert alert-danger">Error: ${result.message.message}</div>`
    }
})
</script>
```

### Example 2: Dashboard Widget

Add a scheduler widget to Flora Hub dashboard:

```python
# flora_hub/flora_hub/dashboard_chart/upcoming_appointments/upcoming_appointments.py
import frappe
from frappe import _
from datetime import datetime, timedelta

def get_data():
    today = datetime.now()
    week_later = today + timedelta(days=7)
    
    appointments = frappe.get_all(
        "Appointments",
        filters={
            "start_time": [">=", today.isoformat()],
            "start_time": ["<=", week_later.isoformat()],
            "status": "Scheduled"
        },
        fields=["customer", "start_time", "category", "resource"],
        order_by="start_time asc",
        limit=10
    )
    
    return {
        "labels": [a.customer for a in appointments],
        "datasets": [{
            "name": "Upcoming Appointments",
            "values": [1] * len(appointments)
        }]
    }
```

### Example 3: Mobile-Friendly Booking

Create a mobile-optimized booking interface:

```html
<!-- flora_hub/flora_hub/page/mobile_booking/mobile_booking.html -->
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Quick Booking</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            padding: 16px;
            background: #f5f5f5;
        }
        .booking-card {
            background: white;
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 16px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        .time-slot {
            display: inline-block;
            padding: 12px 20px;
            margin: 8px;
            background: #714b67;
            color: white;
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.2s;
        }
        .time-slot:hover {
            background: #5a3a52;
            transform: translateY(-2px);
        }
        .time-slot.unavailable {
            background: #ccc;
            cursor: not-allowed;
        }
    </style>
</head>
<body>
    <div class="booking-card">
        <h2>Quick Booking</h2>
        <p>Select a time slot to book your appointment</p>
        
        <div id="time-slots"></div>
        
        <button id="book-btn" class="btn btn-primary" style="display:none;">
            Confirm Booking
        </button>
    </div>
    
    <script>
    // Load available slots
    async function loadSlots() {
        const resource = 'Dr. Smith' // Or get from URL parameter
        const date = new Date().toISOString().split('T')[0]
        
        const response = await fetch(
            `/api/method/scheduler_app.api.get_available_slots?resource=${resource}&date=${date}&duration=60`
        )
        const data = await response.json()
        const slots = data.message
        
        const container = document.getElementById('time-slots')
        container.innerHTML = slots.map(slot => {
            const time = new Date(slot.start).toLocaleTimeString('en-US', {
                hour: '2-digit',
                minute: '2-digit'
            })
            return `<div class="time-slot" data-start="${slot.start}" data-end="${slot.end}">
                ${time}
            </div>`
        }).join('')
        
        // Add click handlers
        document.querySelectorAll('.time-slot').forEach(slot => {
            slot.addEventListener('click', () => {
                document.querySelectorAll('.time-slot').forEach(s => 
                    s.style.background = '#714b67'
                )
                slot.style.background = '#0052cc'
                document.getElementById('book-btn').style.display = 'block'
                document.getElementById('book-btn').dataset.start = slot.dataset.start
                document.getElementById('book-btn').dataset.end = slot.dataset.end
            })
        })
    }
    
    loadSlots()
    </script>
</body>
</html>
```

## Shared Resources

If Flora Hub and Scheduler App need to share resources:

### Option 1: Link Resources to Flora Hub Entities

```python
# Add custom field to Resource doctype
frappe.get_doc({
    "doctype": "Custom Field",
    "dt": "Resource",
    "fieldname": "flora_hub_employee",
    "label": "Flora Hub Employee",
    "fieldtype": "Link",
    "options": "Employee"  # Or your Flora Hub entity
}).insert()
```

### Option 2: Sync Resources

Create a sync function:

```python
# flora_hub/flora_hub/sync_scheduler.py
import frappe

def sync_employees_to_scheduler():
    """Sync Flora Hub employees to Scheduler resources"""
    
    employees = frappe.get_all(
        "Employee",  # Your Flora Hub employee doctype
        filters={"status": "Active"},
        fields=["name", "employee_name", "department", "user_id"]
    )
    
    for emp in employees:
        # Check if resource exists
        if not frappe.db.exists("Resource", emp.name):
            # Create resource
            resource = frappe.get_doc({
                "doctype": "Resource",
                "resource_name": emp.employee_name,
                "resource_type": "Staff",
                "email": emp.user_id,
                "is_active": 1,
                "capacity": 1,
                "color": "#714b67"
            })
            resource.insert(ignore_permissions=True)
            print(f"Created resource for {emp.employee_name}")
    
    frappe.db.commit()
```

## Webhooks & Events

Set up webhooks to notify Flora Hub of scheduler events:

```python
# In scheduler_app hooks.py
doc_events = {
    "Appointments": {
        "after_insert": "flora_hub.api.on_appointment_created",
        "on_update": "flora_hub.api.on_appointment_updated",
        "on_trash": "flora_hub.api.on_appointment_cancelled"
    }
}
```

```python
# In flora_hub/flora_hub/api.py
import frappe

def on_appointment_created(doc, method):
    """Handle new appointment creation"""
    # Send notification, update dashboard, etc.
    frappe.publish_realtime(
        event='appointment_created',
        message={
            'customer': doc.customer,
            'start_time': doc.start_time,
            'resource': doc.resource
        }
    )

def on_appointment_updated(doc, method):
    """Handle appointment updates"""
    pass

def on_appointment_cancelled(doc, method):
    """Handle appointment cancellation"""
    pass
```

## Testing Integration

### Test Checklist

- [ ] Scheduler accessible from Flora Hub navigation
- [ ] Resources sync correctly between apps
- [ ] Appointments created from Flora Hub appear in scheduler
- [ ] Appointments created in scheduler appear in Flora Hub
- [ ] Permissions work correctly
- [ ] Mobile interface responsive
- [ ] API calls work from Flora Hub pages
- [ ] Webhooks trigger correctly

### Test Script

```python
# Run from bench console
import frappe

# Test 1: Create appointment via API
result = frappe.call(
    "scheduler_app.api.book_slot",
    customer="Test Customer",
    start="2025-10-03T10:00:00",
    end="2025-10-03T11:00:00",
    category="meeting",
    resource="Dr. Smith"
)
print("Appointment created:", result)

# Test 2: Check availability
availability = frappe.call(
    "scheduler_app.api.check_availability",
    resource="Dr. Smith",
    start="2025-10-03T10:00:00",
    end="2025-10-03T11:00:00"
)
print("Availability:", availability)

# Test 3: Get events
events = frappe.call(
    "scheduler_app.api.get_events",
    start="2025-10-01",
    end="2025-10-31"
)
print(f"Found {len(events)} events")
```

## Security Considerations

1. **API Access**: Ensure Flora Hub users have appropriate permissions
2. **CORS**: Configure if Flora Hub is on different domain
3. **Authentication**: Use Frappe's built-in auth
4. **Rate Limiting**: Implement for public-facing booking pages

## Support

For integration issues:
1. Check error logs: `bench --site your-site.local console`
2. Review API responses in browser dev tools
3. Verify permissions in both apps
4. Check SETUP.md for detailed configuration

---

**Integration Complete!** The scheduler is ready to work seamlessly with Flora Hub.
