# Scheduler App - Setup Guide

## Overview
A modern, feature-rich appointment scheduling system built with FullCalendar, Vue 3, and Frappe Framework. This app provides a complete scheduling solution similar to Calendly with advanced features like resource management, conflict detection, and drag-and-drop functionality.

## Features Implemented

### ✅ Core Calendar Features
- **Multiple Views**: Day, Week, Month, Year, List, Resource Timeline
- **Drag & Drop**: Create events by dragging from sidebar or selecting time slots
- **Event Management**: Create, edit, delete, resize, and move events
- **Recurring Events**: Support for daily, weekly, monthly, yearly patterns
- **All-Day Events**: Support for full-day appointments

### ✅ Resource Management
- **Dynamic Resources**: Staff, Doctors, Rooms, Equipment, Vehicles
- **Resource Views**: Timeline and grid views showing resource allocation
- **Capacity Management**: Control max concurrent bookings per resource
- **Working Hours**: Define availability schedules for each resource
- **Color Coding**: Visual distinction between different resources

### ✅ Advanced Features
- **Availability Checking**: Real-time conflict detection
- **Business Hours**: Define working hours and non-working periods
- **Event Categories**: Meeting, Call, Appointment, Task, Break
- **Status Tracking**: Scheduled, Completed, Cancelled
- **Sidebar Filters**: Filter by category, resource, status
- **Statistics Dashboard**: Today, week, and month event counts
- **Responsive Design**: Works on desktop and mobile

### ✅ Backend APIs
- `get_events`: Fetch appointments with filtering
- `get_resources`: Get all active resources
- `book_slot`: Create new appointment with availability check
- `update_event`: Update existing appointment
- `delete_event`: Delete appointment
- `check_availability`: Check resource availability
- `get_available_slots`: Get available time slots for a resource

## Installation Steps

### 1. Install the App

```bash
cd /home/jerusalem/frappe-bench/frappe-benchh
bench --site [your-site] install-app scheduler_app
```

### 2. Create Doctypes

The following doctypes will be created automatically:
- **Appointments**: Main appointment/event doctype
- **Resource**: Staff, rooms, equipment management
- **Resource Availability**: Define availability periods
- **Resource Working Hours**: Define working schedules

### 3. Build Frontend

```bash
cd apps/scheduler_app/frontend
npm install
npm run build
```

### 4. Migrate Database

```bash
bench --site [your-site] migrate
```

### 5. Clear Cache

```bash
bench --site [your-site] clear-cache
bench --site [your-site] clear-website-cache
```

## Configuration

### 1. Create Resources

Navigate to: **Scheduler App > Resource > New**

Create resources for your organization:
- Staff members (Dr. Smith, Dr. Johnson, etc.)
- Rooms (Room A, Room B, etc.)
- Equipment (X-Ray Machine, etc.)

For each resource, configure:
- **Resource Name**: Display name
- **Resource Type**: Staff/Doctor/Room/Equipment/Vehicle
- **Color**: Visual identifier on calendar
- **Capacity**: Max concurrent bookings (default: 1)
- **Working Hours**: Define availability by day of week

Example Working Hours:
```
Monday: 09:00 - 18:00
Tuesday: 09:00 - 18:00
Wednesday: 09:00 - 18:00
Thursday: 09:00 - 18:00
Friday: 09:00 - 17:00
```

### 2. Set Business Hours

Edit `apps/scheduler_app/frontend/src/components/Calendar.vue`:

```javascript
businessHours: {
  daysOfWeek: [1, 2, 3, 4, 5], // Monday - Friday
  startTime: '09:00',
  endTime: '18:00'
}
```

### 3. Customize Event Categories

Edit categories in `Appointments` doctype or modify the API to add more categories.

## Usage

### Access the Scheduler

1. **Via URL**: Navigate to `https://your-site.com/scheduler`
2. **Via Desk**: Add a custom link in your workspace

### Creating Appointments

**Method 1: Drag & Drop**
1. Drag an event type from the sidebar
2. Drop it on the desired time slot
3. Fill in the appointment details

**Method 2: Click & Select**
1. Click on a time slot or drag to select a range
2. Fill in the appointment form
3. Assign to a resource if needed

**Method 3: External Events**
1. Drag pre-defined event types from sidebar
2. Drop on calendar
3. Optionally remove from sidebar after drop

### Managing Appointments

- **Edit**: Click on an event to open the edit dialog
- **Move**: Drag an event to a new time slot
- **Resize**: Drag the event edges to change duration
- **Delete**: Click event > Delete button
- **Assign Resource**: Select from dropdown in event form

### Filtering Events

Use the sidebar filters to:
- Filter by category (Meeting, Call, etc.)
- Filter by resource (specific staff/room)
- Filter by status (Scheduled, Completed, Cancelled)

### Viewing Statistics

The sidebar shows:
- Today's event count
- This week's event count
- This month's event count

## Integration with Flora Hub

### Option 1: Embed in Flora Hub Page

Create a new page in Flora Hub:

```python
# flora_hub/flora_hub/page/scheduler/scheduler.py
import frappe

def get_context(context):
    context.no_cache = 1
    return context
```

```html
<!-- flora_hub/flora_hub/page/scheduler/scheduler.html -->
<div id="scheduler-container">
    <iframe src="/scheduler" style="width: 100%; height: 100vh; border: none;"></iframe>
</div>
```

### Option 2: Direct Integration

Import the scheduler component in Flora Hub:

```javascript
import SchedulerApp from '../../../scheduler_app/frontend/src/components/SchedulerApp.vue'

export default {
  components: {
    SchedulerApp
  }
}
```

### Option 3: Workspace Link

Add to Flora Hub workspace:

```python
# In flora_hub hooks.py
workspace = {
    "Scheduler": {
        "icon": "calendar",
        "color": "#714b67",
        "link": "/scheduler"
    }
}
```

## API Usage

### Get Events

```javascript
fetch('/api/method/scheduler_app.api.get_events?start=2025-01-01&end=2025-12-31')
  .then(res => res.json())
  .then(data => console.log(data.message))
```

### Book Appointment

```javascript
fetch('/api/method/scheduler_app.api.book_slot', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    customer: 'John Doe',
    start: '2025-10-03T10:00:00',
    end: '2025-10-03T11:00:00',
    category: 'meeting',
    resource: 'staff-1'
  })
})
```

### Check Availability

```javascript
fetch('/api/method/scheduler_app.api.check_availability', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    resource: 'staff-1',
    start: '2025-10-03T10:00:00',
    end: '2025-10-03T11:00:00'
  })
})
```

## Customization

### Change Color Scheme

Edit `Calendar.vue`:

```javascript
const eventColors = {
  meeting: { backgroundColor: '#YOUR_COLOR', borderColor: '#YOUR_COLOR', textColor: '#fff' },
  // ... more categories
}
```

### Add Custom Fields

1. Customize the `Appointments` doctype
2. Update the API to handle new fields
3. Update the frontend form in `Calendar.vue`

### Modify Working Hours

Edit default working hours in `Calendar.vue`:

```javascript
slotMinTime: '06:00:00',  // Start time
slotMaxTime: '22:00:00',  // End time
slotDuration: '00:30:00'  // Slot interval
```

## Troubleshooting

### Frontend Not Loading

```bash
cd apps/scheduler_app/frontend
npm install
npm run build
bench --site [your-site] clear-cache
```

### API Errors

Check error logs:
```bash
bench --site [your-site] console
```

### Resources Not Showing

1. Ensure resources are created and marked as active
2. Clear cache: `bench --site [your-site] clear-cache`
3. Check browser console for errors

### Events Not Saving

1. Check API permissions in `api.py`
2. Verify database migrations: `bench --site [your-site] migrate`
3. Check error logs

## Development

### Run Frontend Dev Server

```bash
cd apps/scheduler_app/frontend
npm run dev
```

### Watch for Changes

```bash
bench --site [your-site] watch
```

### Debug Mode

Enable debug mode in `site_config.json`:
```json
{
  "developer_mode": 1
}
```

## Performance Optimization

### Enable Caching

Resources are cached for 5 minutes by default. Adjust in `api.py`:

```python
frappe.cache().set_value("scheduler_resources", json.dumps(resources), expires_in_sec=300)
```

### Database Indexing

Ensure indexes on:
- `Appointments.start_time`
- `Appointments.end_time`
- `Appointments.resource`
- `Appointments.status`

## Security

### API Permissions

By default, APIs use `allow_guest=True` for demo purposes. For production:

```python
@frappe.whitelist()  # Remove allow_guest=True
def book_slot(...):
    # Add permission checks
    if not frappe.has_permission("Appointments", "create"):
        frappe.throw("No permission to create appointments")
```

### Role-Based Access

Configure roles in Appointments doctype:
- System Manager: Full access
- Scheduler User: Create, read, update
- Scheduler Viewer: Read only

## Support

For issues or questions:
1. Check the error logs
2. Review this documentation
3. Check the code comments
4. Contact the development team

## License

MIT License - See LICENSE file for details
