<template>
  <div class="scheduler-wrapper-dark">
    <FullCalendar ref="fc" :options="calendarOptions" />

    <!-- Modal for new/edit appointments -->
    <div v-if="showDialog" class="modal-overlay" @click.self="closeDialog">
      <div class="modal-dark">
        <h3>{{ isTask ? (dialogMode === 'new' ? 'New Task' : 'Edit Task') : (dialogMode === 'new' ? 'New Appointment' : 'Edit Appointment') }}</h3>
        <div class="field">
          <label>{{ isTask ? 'Task Title' : 'Customer' }}</label>
          <input v-model="form.customer" type="text" :placeholder="isTask ? 'e.g., Complete project proposal' : 'e.g., John Doe'" />
        </div>
        <div v-if="!isTask" class="field">
          <label>Category</label>
          <select v-model="form.category">
            <option value="meeting">Meeting</option>
            <option value="call">Call</option>
          </select>
        </div>
        <div v-if="isTask" class="field">
          <label>Project</label>
          <input v-model="form.project" type="text" placeholder="e.g., Website Redesign" />
        </div>
        <div class="field">
          <label>Start</label>
          <input v-model="form.start" type="datetime-local" />
        </div>
        <div class="field">
          <label>End</label>
          <input v-model="form.end" type="datetime-local" />
        </div>
        <div v-if="errorMessage" class="error">{{ errorMessage }}</div>
        <div class="actions">
          <button v-if="dialogMode === 'edit'" @click="deleteEvent" class="danger" :disabled="isSubmitting">Delete</button>
          <button @click="closeDialog" :disabled="isSubmitting">Cancel</button>
          <button @click="saveDialog" class="primary" :disabled="isSubmitting">{{ isSubmitting ? 'Saving...' : 'Save' }}</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue';
import FullCalendar from '@fullcalendar/vue3';
import dayGridPlugin from '@fullcalendar/daygrid';
import timeGridPlugin from '@fullcalendar/timegrid';
import interactionPlugin from '@fullcalendar/interaction';

const API_BASE = window.API_BASE || 'http://127.0.0.1:8000';

// Get CSRF token from server and set it properly
async function getCsrfToken() {
  try {
    console.log('Fetching CSRF token...');
    const response = await fetch(`${API_BASE}/api/method/scheduler_app.api.get_csrf_token`, {
      credentials: 'same-origin'
    });
    const data = await response.json();
    console.log('CSRF token response:', data);
    return data.message;
  } catch (error) {
    console.warn('Failed to fetch CSRF token:', error);
    return 'scheduler-app-token';
  }
}

// Initialize CSRF token
let CSRF_TOKEN = 'scheduler-app-token';

// Fetch CSRF token on mount
onMounted(async () => {
  try {
    CSRF_TOKEN = await getCsrfToken();
    console.log('CSRF token fetched successfully:', CSRF_TOKEN);
  } catch (error) {
    console.error('Failed to fetch CSRF token:', error);
    CSRF_TOKEN = 'scheduler-app-token'; // fallback
  }
});

const emit = defineEmits(['events-updated']);

const fc = ref(null);
const showDialog = ref(false);
const dialogMode = ref('new');
const isSubmitting = ref(false);
const errorMessage = ref('');
const isTask = ref(false);
const form = reactive({ id: '', customer: '', category: 'meeting', start: '', end: '', project: '' });

// Expose the FullCalendar API to parent components
defineExpose({
  getApi: () => fc.value?.getApi(),
  refetchEvents: () => fc.value?.getApi()?.refetchEvents()
});

async function apiCall(method, body) {
  // Ensure CSRF token is available and refresh it if needed
  if (CSRF_TOKEN === 'scheduler-app-token') {
    CSRF_TOKEN = await getCsrfToken();
  }

  console.log(`Making API call to ${method} with CSRF token:`, CSRF_TOKEN);
  console.log('Request body:', body);

  try {
    const res = await fetch(`${API_BASE}/api/method/scheduler_app.api.${method}`, {
      method: 'POST',
      headers: { 
        'Content-Type': 'application/json', 
        'X-Frappe-CSRF-Token': CSRF_TOKEN
      },
      body: JSON.stringify(body),
      credentials: 'include' // Changed from 'same-origin' to 'include'
    });

    console.log('Response status:', res.status);

    // If we get a CSRF error, refresh the token and retry once
    if (res.status === 400) {
      const errorData = await res.json();
      if (errorData.exc_type === 'CSRFTokenError') {
        console.log('CSRF token expired, refreshing...');
        CSRF_TOKEN = await getCsrfToken();
        
        // Retry the request with new token
        const retryRes = await fetch(`${API_BASE}/api/method/scheduler_app.api.${method}`, {
          method: 'POST',
          headers: { 
            'Content-Type': 'application/json', 
            'X-Frappe-CSRF-Token': CSRF_TOKEN
          },
          body: JSON.stringify(body),
          credentials: 'include'
        });
        
        if (!retryRes.ok) {
          throw new Error(`HTTP ${retryRes.status} after CSRF retry`);
        }
        
        const result = await retryRes.json();
        console.log('API call successful after CSRF retry:', result);
        return result;
      }
    }

    if (!res.ok) {
      let errorMessage = `HTTP ${res.status}`;
      try {
        const errorData = await res.json();
        errorMessage = errorData.message || errorMessage;
        console.error('Response error data:', errorData);
      } catch (parseError) {
        console.error('Failed to parse error response:', parseError);
      }
      throw new Error(errorMessage);
    }

    const result = await res.json();
    console.log('API call successful:', result);
    return result;
  } catch (error) {
    console.error('API call failed:', error);
    throw error;
  }
}
function openDialogNew(info) {
  dialogMode.value = 'new';
  errorMessage.value = '';
  const startDate = info.start || info.date || new Date();
  const endDate = info.end || new Date(startDate.getTime() + 60*60*1000);
  Object.assign(form, { id: '', customer: '', category: 'meeting', start: toLocalInputValue(startDate), end: toLocalInputValue(endDate), project: '' });
  isTask.value = false;
  showDialog.value = true;
}

function openDialogEdit(info) {
  dialogMode.value = 'edit';
  errorMessage.value = '';
  const ev = info.event;
  // Check if this is a task or appointment based on event properties
  isTask.value = ev.extendedProps && ev.extendedProps.taskId !== undefined;
  Object.assign(form, { 
    id: ev.id, 
    customer: ev.title, 
    category: ev.extendedProps.category || 'meeting', 
    start: toLocalInputValue(ev.start), 
    end: toLocalInputValue(ev.end || ev.start),
    project: ev.extendedProps.project || ''
  });
  showDialog.value = true;
}

async function saveDialog() {
  isSubmitting.value = true;
  errorMessage.value = '';
  try {
    const payload = { ...form, start: toIso(form.start), end: toIso(form.end) };
    console.log('Sending payload to API:', payload);
    
    if (isTask.value) {
      // Map customer field to subject for tasks
      const taskPayload = { 
        id: payload.id,
        subject: payload.customer,
        start: payload.start,
        end: payload.end,
        project: payload.project || ''
      };
      await apiCall(dialogMode.value === 'new' ? 'create_task' : 'update_task', taskPayload);
    } else {
      await apiCall(dialogMode.value === 'new' ? 'book_slot' : 'update_event', payload);
    }
    
    closeDialog();
    emit('events-updated');
  } catch (e) {
    console.error('Save dialog error:', e);
    errorMessage.value = `Failed to save: ${e.message}`;
  } finally {
    isSubmitting.value = false;
  }
}

async function deleteEvent() {
  if (!form.id) return;
  isSubmitting.value = true;
  try {
    if (isTask.value) {
      await apiCall('delete_task', { id: form.id });
    } else {
      await apiCall('delete_event', { id: form.id });
    }
    closeDialog();
    emit('events-updated');
  } catch (e) {
    errorMessage.value = `Failed to delete: ${e.message}`;
  } finally {
    isSubmitting.value = false;
  }
}

function closeDialog() { showDialog.value = false; }

async function handleEventUpdate(info) {
  try {
    await apiCall('update_event', { id: info.event.id, start: info.event.startStr, end: info.event.endStr });
    emit('events-updated');
  } catch (e) {
    console.error('Update event error:', e); info.revert();
  }
}

async function handleExternalDrop(info) {
  console.log('Drop event triggered:', info);
  const eventData = JSON.parse(info.draggedEl.dataset.event || '{}');
  console.log('Dropped event data:', eventData);

  if (eventData.taskId) { // It's a task
    try {
      await apiCall('update_task_time', { task_id: eventData.taskId, start: info.dateStr, end: new Date(info.date.getTime() + 60*60*1000).toISOString() });
      emit('events-updated');
      if (document.getElementById('drop-remove')?.checked) info.draggedEl.parentNode?.removeChild(info.draggedEl);
    } catch (e) {
      console.error('Failed to schedule task:', e);
      info.revert();
    }
  } else { // It's a regular draggable event (appointment or task creation)
    try {
      const startDate = info.date;
      const endDate = new Date(info.date.getTime() + 60*60*1000);

      if (eventData.category === 'task') {
        // Create a new task
        await apiCall('create_task', {
          subject: eventData.title || 'New Task',
          start: startDate.toISOString(),
          end: endDate.toISOString(),
          project: '',
          status: 'Open',
          priority: 'Medium'
        });
      } else {
        // Create a new appointment
        await apiCall('book_slot', {
          customer: eventData.title || 'New Appointment',
          start: startDate.toISOString(),
          end: endDate.toISOString(),
          category: eventData.category || 'meeting',
          all_day: false,
          recurring: false,
          rrule: '',
          resource: '',
          assigned_to: null,
          resourceId: ''
        });
      }

      emit('events-updated');
      if (document.getElementById('drop-remove')?.checked) info.draggedEl.parentNode?.removeChild(info.draggedEl);
    } catch (e) {
      console.error('Failed to create event:', e);
      info.revert();
    }
  }
}

const calendarOptions = {
  plugins: [dayGridPlugin, timeGridPlugin, interactionPlugin],
  headerToolbar: { left: 'prev,next today', center: 'title', right: 'dayGridMonth,timeGridWeek,timeGridDay' },
  initialView: 'dayGridMonth',
  editable: true, selectable: true, droppable: true,
  events: (fetchInfo, success, failure) => {
    console.log('Fetching events for:', fetchInfo.startStr, 'to', fetchInfo.endStr);
    fetch(`${API_BASE}/api/method/scheduler_app.api.get_events?start=${fetchInfo.startStr}&end=${fetchInfo.endStr}`)
      .then(res => {
        console.log('Events response status:', res.status);
        return res.json();
      })
      .then(data => {
        console.log('Events data received:', data);
        success(data.message || []);
      })
      .catch(err => {
        console.error('Failed to fetch events:', err);
        failure(err);
      });
  },
  select: (info) => {
    console.log('Calendar slot selected:', info);
    openDialogNew(info);
  },
  eventClick: (info) => {
    console.log('Calendar event clicked:', info.event);
    openDialogEdit(info);
  },
  eventDrop: (info) => {
    console.log('Event dropped:', info);
    handleEventUpdate(info);
  },
  eventResize: (info) => {
    console.log('Event resized:', info);
    handleEventUpdate(info);
  },
  drop: (info) => {
    console.log('External drop detected:', info);
    handleExternalDrop(info);
  },
  // Add dropAccept to ensure only external events are accepted
  dropAccept: '.external-event'
};

function toLocalInputValue(date) {
  if (!date) return '';
  const d = new Date(date);
  d.setMinutes(d.getMinutes() - d.getTimezoneOffset());
  return d.toISOString().slice(0, 16);
}

function toIso(localStr) {
  if (!localStr) return '';
  try {
    // Handle datetime-local format (YYYY-MM-DDTHH:MM)
    const date = new Date(localStr);
    if (isNaN(date.getTime())) {
      console.error('Invalid date format:', localStr);
      return '';
    }
    return date.toISOString();
  } catch (error) {
    console.error('Error converting date:', error, localStr);
    return '';
  }
}

onMounted(() => {
  // Draggable initialization moved to SchedulerApp component
  console.log('Calendar component mounted');
});
</script>

<style>
.scheduler-wrapper-dark {
  flex-grow: 1;
  padding: 24px;
  background-color: #1a1d21;
  color: #e2e2e2;
  min-height: 100%;
}

:root {
  --fc-border-color: #3a3f44;
  --fc-button-bg-color: #563d7c;
  --fc-button-text-color: #fff;
  --fc-button-hover-bg-color: #6c4f93;
  --fc-today-bg-color: rgba(86, 61, 124, 0.2);
}

.fc {
  background-color: #2c3136;
  padding: 20px;
  border-radius: 8px;
}

.fc .fc-toolbar.fc-header-toolbar { margin-bottom: 1.5em; }
.fc .fc-button { background: var(--fc-button-bg-color); color: var(--fc-button-text-color); border: none; border-radius: 6px; padding: 8px 16px; font-weight: 600; }
.fc .fc-button:hover { background: var(--fc-button-hover-bg-color); }
.fc-event { border-radius: 4px; padding: 4px 6px; font-size: 13px; }

/* Modal Styles */
.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.7); display: flex; align-items: center; justify-content: center; z-index: 1000; }
.modal-dark { background: #2c3136; border-radius: 12px; padding: 24px; width: 500px; max-width: 90vw; border: 1px solid #3a3f44; }
.modal-dark h3 { margin-top: 0; color: #fff; }
.field { margin-bottom: 16px; }
label { display: block; font-weight: 600; margin-bottom: 6px; color: #a0a0a0; }
input, select { width: 100%; padding: 10px; border: 1px solid #3a3f44; border-radius: 6px; background-color: #1a1d21; color: #e2e2e2; }
.actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 24px; }
button { padding: 10px 16px; border-radius: 6px; border: none; cursor: pointer; }
.primary { background: #563d7c; color: white; }
.danger { background: #dc3545; color: white; margin-right: auto; }
.error { color: #ff8a80; margin-bottom: 12px; }
</style>