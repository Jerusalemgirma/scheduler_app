### Scheduler App - Modern Appointment Scheduling for Frappe/ERPNext

A feature-rich, modern appointment scheduling system built with **FullCalendar v6**, **Vue 3**, and **Frappe Framework**. This app provides a complete scheduling solution similar to Calendly with advanced features like resource management, conflict detection, drag-and-drop, and multiple calendar views.

![Scheduler App](https://img.shields.io/badge/version-1.0.0-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Frappe](https://img.shields.io/badge/frappe-v14%2B-orange)

## Features

### Calendar Views
- **Day View**: Detailed hourly schedule
- **Week View**: 7-day overview with time slots
- **Month View**: Monthly calendar grid
- **Year View**: Multi-month display
- **List View**: Agenda-style event list
- **Resource Timeline**: Staff/room allocation view
- **Resource Grid**: Time-grid with resource columns

### Event Management
- **Drag & Drop**: Create events by dragging from sidebar
- **Click to Create**: Select time slots to create events
- **Resize Events**: Adjust duration by dragging edges
- **Move Events**: Drag events to new time slots
- **Recurring Events**: Daily, weekly, monthly, yearly patterns
- **All-Day Events**: Full-day appointments
- **Event Categories**: Meeting, Call, Appointment, Task, Break
- **Color Coding**: Visual distinction by category

### Resource Management
- **Resource Types**: Staff, Doctors, Rooms, equipment, Vehicles
- **Custom Colors**: Visual identification
- **Working Hours**: Define availability schedules
- **Capacity Control**: Max concurrent bookings
- **Availability Periods**: Set available/unavailable dates
- **Conflict Detection**: Real-time availability checking

### Advanced Features
- **Smart Filters**: Filter by category, resource, status
- **Statistics Dashboard**: Event counts (today, week, month)
- **Business Hours**: Define working periods
- **Status Tracking**: Scheduled, Completed, Cancelled
- **Responsive Design**: Works on desktop and mobile
- **Multi-language Support**: Ready for internationalization
- **Permission Control**: Role-based access

### Backend APIs
- `get_events`: Fetch appointments with filtering
- `get_resources`: Get all active resources
- `book_slot`: Create appointment with availability check
- `update_event`: Update existing appointment
- `delete_event`: Delete appointment
- `check_availability`: Check resource availability
- `get_available_slots`: Get available time slots

## Screenshots

### Calendar Views
- Multiple view options (Day, Week, Month, Year, List, Timeline)
- Drag-and-drop event creation
- Resource allocation views

### Sidebar Features
- Quick event creation
- Filters (Category, Resource, Status)
- Statistics dashboard
- Color legend

## Quick Start

### Prerequisites
- Frappe Framework v14 or higher
- Node.js v16 or higher
- npm or yarn

### Installation

1. **Get the app** (if not already in your bench)
```bash
cd /home/jerusalem/frappe-bench/frappe-benchh
```

2. **Install on site**
```bash
bench --site your-site.local install-app scheduler_app
```

3. **Build frontend**
```bash
cd apps/scheduler_app/frontend
npm install
npm run build
```

4. **Run migrations**
```bash
bench --site your-site.local migrate
bench --site your-site.local clear-cache
```

5. **Create sample resources (optional)**
```bash
bench --site your-site.local execute "scheduler_app.setup.create_sample_resources"
```

### Automated Setup

```bash
cd apps/scheduler_app
chmod +x setup_scheduler.sh
./setup_scheduler.sh your-site.local
```

## Usage

Access the scheduler at: `https://your-site.local/scheduler`

See [SETUP.md](SETUP.md) for detailed documentation.

## License

MIT

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/scheduler_app
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade

### License

mit
