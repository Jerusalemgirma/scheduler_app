<template>
  <div class="scheduler-wrapper">
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  
    <FullCalendar ref="fc" :options="calendarOptions" />
    <div v-if="showDialog" class="modal-overlay">
      <div class="modal">
        <h3>{{ dialogMode === 'new' ? 'Create Appointment' : 'Edit Appointment' }}</h3>
        <div v-if="errorMessage" class="error">{{ errorMessage }}</div>
        <form @submit.prevent="saveDialog">
          <div class="field">
            <label>Customer</label>
            <input v-model="form.customer" :disabled="dialogMode==='edit'" required />
          </div>
          <div class="field">
            <label>Category</label>
            <select v-model="form.category">
              <option value="meeting">Meeting</option>
              <option value="call">Call</option>
              <option value="appointment">Appointment</option>
              <option value="task">Task</option>
              <option value="break">Break</option>
            </select>
          </div>
          <div class="field">
            <label>Start</label>
            <input type="datetime-local" v-model="form.start" required />
          </div>
          <div class="field">
            <label>End</label>
            <input type="datetime-local" v-model="form.end" required />
          </div>
          <div class="field">
            <label>
              <input type="checkbox" v-model="form.allDay" /> All Day
            </label>
          </div>
          <div class="field">
            <label>
              <input type="checkbox" v-model="form.recurring" /> Recurring Event
            </label>
          </div>
          <div v-if="form.recurring" class="field">
            <label>Recurrence Pattern</label>
            <select v-model="form.rrule">
              <option value="FREQ=DAILY">Daily</option>
              <option value="FREQ=WEEKLY">Weekly</option>
              <option value="FREQ=MONTHLY">Monthly</option>
              <option value="FREQ=YEARLY">Yearly</option>
              <option value="FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR">Weekdays Only</option>
            </select>
          </div>
          <div class="field">
            <label>Assign to Staff/Resource</label>
            <select v-model="form.resource">
              <option value="">Unassigned</option>
              <option v-for="res in resources" :key="res.id" :value="res.id">
                {{ res.title }} ({{ res.resource_type || 'Staff' }})
              </option>
            </select>
          </div>
          <div class="actions">
            <button type="button" @click="closeDialog" :disabled="isSubmitting">Cancel</button>
            <button v-if="dialogMode==='edit'" type="button" class="danger" @click="deleteEvent" :disabled="isSubmitting">Delete</button>
            <button type="submit" class="primary" :disabled="isSubmitting">{{ isSubmitting ? 'Saving…' : 'Save' }}</button>
          </div>
        </form>
      </div>
    </div>
  </div>
  </template>
  
  <script setup>
import { ref, reactive, onMounted, defineExpose } from 'vue'
import FullCalendar from '@fullcalendar/vue3'
import dayGridPlugin from '@fullcalendar/daygrid'
import timeGridPlugin from '@fullcalendar/timegrid'
import listPlugin from '@fullcalendar/list'
import multiMonthPlugin from '@fullcalendar/multimonth'
import rrulePlugin from '@fullcalendar/rrule'
import resourcePlugin from '@fullcalendar/resource'
import resourceTimeGridPlugin from '@fullcalendar/resource-timegrid'
import resourceTimelinePlugin from '@fullcalendar/resource-timeline'
import interactionPlugin, { Draggable } from '@fullcalendar/interaction'

// --- STATE MANAGEMENT ---
const fc = ref(null)
const showDialog = ref(false)
const dialogMode = ref('new')
const isSubmitting = ref(false)
const errorMessage = ref('')
const resources = ref([])
const loadingResources = ref(false)
let csrfToken = ''

const form = reactive({
  id: '',
  customer: '',
  start: '',
  end: '',
  category: 'meeting',
  allDay: false,
  recurring: false,
  rrule: '',
  resource: ''
})

// --- EXPOSE METHODS TO PARENT ---
defineExpose({
  refetchEvents: () => fc.value?.getApi()?.refetchEvents(),
  getApi: () => fc.value?.getApi(),
});

// --- CONSTANTS ---
const API_BASE = (import.meta.env.DEV && !import.meta.env.VITE_FRAPPE_URL) ? '' : (import.meta.env.VITE_FRAPPE_URL || '')
const eventColors = {
  meeting: { backgroundColor: '#714b67', borderColor: '#714b67', textColor: '#fff' },
  call: { backgroundColor: '#0052cc', borderColor: '#0052cc', textColor: '#fff' },
  appointment: { backgroundColor: '#eef3fb', borderColor: '#714b67', textColor: '#714b67' },
  task: { backgroundColor: '#f8f9fa', borderColor: '#714b67', textColor: '#714b67' },
  break: { backgroundColor: '#6c757d', borderColor: '#6c757d', textColor: '#fff' }
}

// --- LIFECYCLE HOOKS ---
onMounted(async () => {
  await fetchCsrfToken();
  await fetchResources();

  const calendarApi = fc.value?.getApi();
  if (calendarApi && resources.value.length > 0) {
    calendarApi.refetchResources();
  }

  const draggableEl = document.querySelector('.external-events');
  if (draggableEl) {
      new Draggable(draggableEl, {
        itemSelector: '.external-event',
        eventData: function(eventEl) {
          return JSON.parse(eventEl.dataset.event || '{}')
        }
      });
  }
});


// --- API CALLS ---
async function fetchCsrfToken() {
  try {
    // Use a simple XMLHttpRequest to avoid fetch issues
    const xhr = new XMLHttpRequest();
    xhr.open('GET', `${API_BASE}/api/method/scheduler_app.api.get_csrf_token`, false);
    xhr.setRequestHeader('Accept', 'application/json');
    xhr.setRequestHeader('Cache-Control', 'no-cache');
    xhr.send();

    if (xhr.status === 200) {
      const data = JSON.parse(xhr.responseText);
      if (data.message) {
        csrfToken = data.message;
        console.log('CSRF token fetched successfully');
      } else {
        console.error("CSRF token not found in response");
      }
    } else {
      console.error('CSRF token fetch failed:', xhr.status, xhr.statusText);
    }
  } catch (e) {
    console.error('Failed to fetch CSRF token:', e);
  }
}

async function fetchResources() {
  loadingResources.value = true;
  try {
    // Use XMLHttpRequest to avoid fetch issues
    const xhr = new XMLHttpRequest();
    xhr.open('GET', `${API_BASE}/api/method/scheduler_app.api.get_resources`, false);
    xhr.setRequestHeader('Accept', 'application/json');
    xhr.setRequestHeader('Cache-Control', 'no-cache');
    xhr.send();

    if (xhr.status === 200) {
      const data = JSON.parse(xhr.responseText);
      resources.value = data.message || [];
    } else {
      throw new Error(`HTTP ${xhr.status}`);
    }
  } catch (e) {
    console.error('fetchResources error:', e);
    resources.value = [
      { id: 'staff-1', title: 'Dr. Smith' },
      { id: 'staff-2', title: 'Dr. Johnson' },
    ];
  } finally {
    loadingResources.value = false;
  }
}

async function fetchEvents(fetchInfo, successCallback, failureCallback) {
  try {
    // Use XMLHttpRequest to avoid fetch issues
    const xhr = new XMLHttpRequest();
    const url = `${API_BASE}/api/method/scheduler_app.api.get_events?start=${encodeURIComponent(fetchInfo.startStr)}&end=${encodeURIComponent(fetchInfo.endStr)}`;
    xhr.open('GET', url, false);
    xhr.setRequestHeader('Accept', 'application/json');
    xhr.setRequestHeader('Cache-Control', 'no-cache');
    xhr.send();

    if (xhr.status === 200) {
      const data = JSON.parse(xhr.responseText);
      const events = (data.message || []).map(event => ({
        ...event,
        ...eventColors[event.category || 'meeting']
      }));
      successCallback(events);
    } else {
      throw new Error(`HTTP ${xhr.status}`);
    }
  } catch (e) {
    console.error('fetchEvents error:', e);
    if (failureCallback) failureCallback(e);
    successCallback([]);
  }
}

async function apiCall(method, body) {
    return new Promise((resolve, reject) => {
        const xhr = new XMLHttpRequest();
        xhr.open('POST', `${API_BASE}/api/method/scheduler_app.api.${method}`);
        xhr.setRequestHeader('Content-Type', 'application/json');
        xhr.setRequestHeader('X-Frappe-CSRF-Token', csrfToken);
        xhr.setRequestHeader('Accept', 'application/json');

        xhr.onload = function() {
            if (xhr.status >= 200 && xhr.status < 300) {
                try {
                    const data = JSON.parse(xhr.responseText);
                    resolve(data);
                } catch (e) {
                    reject(new Error('Invalid JSON response'));
                }
            } else {
                reject(new Error(`HTTP ${xhr.status}: ${xhr.responseText}`));
            }
        };

        xhr.onerror = function() {
            reject(new Error('Network error'));
        };

        xhr.send(JSON.stringify(body));
    });
}


// --- DIALOG & FORM LOGIC ---
function openDialogNew(info) {
  dialogMode.value = 'new';
  errorMessage.value = '';
  Object.assign(form, {
    id: '', customer: '', category: 'meeting', allDay: info.allDay || false,
    recurring: false, rrule: '', resource: info.resource?.id || '',
    start: toLocalInputValue(info.start), end: toLocalInputValue(info.end)
  });
  showDialog.value = true;
}

function openDialogEdit(clickInfo) {
  dialogMode.value = 'edit';
  errorMessage.value = '';
  const ev = clickInfo.event;
  Object.assign(form, {
    id: ev.id, customer: ev.title || '', category: ev.extendedProps?.category || 'meeting',
    allDay: ev.allDay || false, recurring: !!ev.extendedProps?.rrule, rrule: ev.extendedProps?.rrule || '',
    resource: ev.getResources()?.[0]?.id || '', start: toLocalInputValue(ev.start),
    end: toLocalInputValue(ev.end || ev.start)
  });
  showDialog.value = true;
}

function closeDialog() {
  showDialog.value = false;
}

async function saveDialog() {
  isSubmitting.value = true;
  errorMessage.value = '';
  try {
    const startIso = toIso(form.start);
    const endIso = toIso(form.end);
    if (!startIso || !endIso) throw new Error('Invalid start/end time');

    const payload = {
        customer: form.customer || 'Guest', category: form.category, all_day: form.allDay,
        rrule: form.recurring ? form.rrule : '', resourceId: form.resource,
        start: startIso, end: endIso
    };

    if (dialogMode.value === 'new') {
        await apiCall('book_slot', payload);
    } else {
        payload.id = form.id;
        await apiCall('update_event', payload);
    }
    closeDialog();
    fc.value?.getApi()?.refetchEvents();
  } catch (e) {
    errorMessage.value = `Failed to save: ${e.message}`;
  } finally {
    isSubmitting.value = false;
  }
}

async function deleteEvent() {
  if (!form.id) return;
  isSubmitting.value = true;
  try {
    await apiCall('delete_event', { id: form.id });
    closeDialog();
    fc.value?.getApi()?.refetchEvents();
  } catch (e) {
    errorMessage.value = `Failed to delete: ${e.message}`;
  } finally {
    isSubmitting.value = false;
  }
}


// --- FULLCALENDAR EVENT HANDLERS ---
async function handleEventUpdate(info) {
  try {
    await apiCall('update_event', {
      id: info.event.id,
      start: info.event.startStr,
      end: info.event.endStr,
      all_day: info.event.allDay,
      resourceId: info.event.getResources()?.[0]?.id || ''
    });
    fc.value?.getApi()?.refetchEvents();
  } catch (e) {
    console.error('Update event error:', e);
    info.revert();
  }
}

function handleExternalDrop(info) {
  const eventData = JSON.parse(info.draggedEl.dataset.event || '{}');
  const startDate = info.date || new Date();
  const endDate = new Date(startDate.getTime() + 60 * 60 * 1000); // 1 hour default
  
  openDialogNew({ start: startDate, end: endDate, allDay: info.allDay });
  form.customer = eventData.title || '';
  form.category = getCategoryFromTitle(eventData.title);
  
  if (document.getElementById('drop-remove')?.checked) {
    info.draggedEl.parentNode?.removeChild(info.draggedEl);
  }
}


// --- UTILITY FUNCTIONS ---
function toLocalInputValue(date) {
  if (!date) return '';
  const d = new Date(date);
  d.setMinutes(d.getMinutes() - d.getTimezoneOffset());
  return d.toISOString().slice(0, 16);
}

function toIso(localStr) {
  if (!localStr) return '';
  return new Date(localStr).toISOString();
}

function getCategoryFromTitle(title) {
  const titleLower = (title || '').toLowerCase();
  if (titleLower.includes('call')) return 'call';
  if (titleLower.includes('appointment')) return 'appointment';
  if (titleLower.includes('task')) return 'task';
  if (titleLower.includes('break')) return 'break';
  return 'meeting';
}


// --- FULLCALENDAR OPTIONS ---
const calendarOptions = {
  plugins: [ dayGridPlugin, timeGridPlugin, listPlugin, multiMonthPlugin, rrulePlugin, resourcePlugin, resourceTimeGridPlugin, resourceTimelinePlugin, interactionPlugin ],
  initialView: 'dayGridMonth',
  headerToolbar: {
    left: 'prev,next today',
    center: 'title',
    right: 'dayGridMonth,timeGridWeek,timeGridDay,resourceTimeGridWeek,listMonth'
  },
  editable: true,
  selectable: true,
  droppable: true,
  events: fetchEvents,
  select: openDialogNew,
  eventClick: openDialogEdit,
  eventDrop: handleEventUpdate,
  eventResize: handleEventUpdate,
  drop: handleExternalDrop,
  eventReceive: handleExternalDrop,
  resources: resources.value,
  businessHours: {
    daysOfWeek: [ 1, 2, 3, 4, 5 ], // Monday - Friday
    startTime: '09:00',
    endTime: '18:00',
  },
};
</script>
  
<style scoped>
.scheduler-wrapper {
  flex-grow: 1;
  position: relative;
  max-width: calc(100vw - 320px); /* Adjust based on sidebar width */
}

/* Ensure the calendar expands */
:deep(.fc) {
  flex: 1;
  min-width: 0;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  padding: 16px;
}

:deep(.fc-scrollgrid) {
  min-height: 70vh;
  background: white;
}

/* Global page background */
:deep(body), :deep(html) {
  background: white !important;
  margin: 0 !important;
  padding: 0 !important;
}

:deep(#app) {
  background: white !important;
  min-height: 100vh !important;
  margin: 0 !important;
  padding: 0 !important;
}

/* Override any dark backgrounds */
:deep(.fc-theme-standard) {
  background: white !important;
}

:deep(.fc-view-harness) {
  background: white !important;
}

/* Week numbers styling */
:deep(.fc-daygrid-week-number) {
  background: #f8f9fa;
  color: #6c757d;
  font-size: 12px;
}

/* Event styling enhancements */
:deep(.fc-event) {
  border-radius: 6px;
  border-width: 2px;
  font-size: 13px;
  font-weight: 500;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
  transition: all 0.2s ease;
}

:deep(.fc-event:hover) {
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(0,0,0,0.15);
}

:deep(.fc-event-title) {
  font-weight: 600;
  padding: 2px 4px;
}

/* Event resize handles - Make them more visible */
:deep(.fc-event-resizer) {
  background: rgba(255,255,255,0.9) !important;
  border: 2px solid #714b67 !important;
  width: 12px !important;
  height: 12px !important;
  border-radius: 6px !important;
  position: absolute !important;
  z-index: 10 !important;
}

:deep(.fc-event-resizer-start) {
  left: -6px !important;
  top: 50% !important;
  transform: translateY(-50%) !important;
  cursor: w-resize !important;
}

:deep(.fc-event-resizer-end) {
  right: -6px !important;
  top: 50% !important;
  transform: translateY(-50%) !important;
  cursor: e-resize !important;
}

:deep(.fc-event-resizer:hover) {
  background: #714b67 !important;
  border-color: white !important;
  transform: scale(1.2) !important;
}

/* Multi-day event styling */
:deep(.fc-event-main) {
  position: relative !important;
}

:deep(.fc-event:hover .fc-event-resizer) {
  opacity: 1 !important;
  visibility: visible !important;
}

:deep(.fc-event .fc-event-resizer) {
  opacity: 0.7 !important;
  transition: all 0.2s ease !important;
}

/* All-day events */
:deep(.fc-daygrid-event) {
  border-radius: 6px !important;
  margin: 1px !important;
  min-height: 20px !important;
}

:deep(.fc-daygrid-event .fc-event-main) {
  padding: 2px 6px !important;
}

/* Timeline events (for resource views) */
:deep(.fc-timeline-event) {
  border-radius: 6px !important;
  margin: 2px 0 !important;
}

/* Improve event selection visibility */
:deep(.fc-event-selected) {
  box-shadow: 0 0 0 3px rgba(113, 75, 103, 0.3) !important;
}

/* Dragging feedback */
:deep(.fc-event-dragging) {
  opacity: 0.8 !important;
  transform: rotate(2deg) !important;
  z-index: 999 !important;
}

:deep(.fc-event-resizing) {
  opacity: 0.8 !important;
  z-index: 999 !important;
}

/* Business hours styling */
:deep(.fc-non-business) {
  background: #f8f9fa;
}

/* Calendar header styling */
:deep(.fc-toolbar) {
  background: var(--bg-color, #f8f9fa);
  padding: 12px;
  border-radius: 8px;
  margin-bottom: 16px;
  border: 1px solid #714b6720;
}

:deep(.fc-button-primary) {
  background: #714b67 !important;
  border-color: #714b67 !important;
  color: white !important;
  font-weight: 600 !important;
  border-radius: 6px !important;
  padding: 6px 12px !important;
  transition: all 0.2s ease !important;
}

:deep(.fc-button-primary:hover) {
  background: var(--btn-default-hover-bg, white) !important;
  color: #714b67 !important;
  border-color: #714b67 !important;
  transform: translateY(-1px) !important;
}

:deep(.fc-button-primary:not(:disabled).fc-button-active) {
  background: #714b67 !important;
  border-color: #714b67 !important;
  color: white !important;
  box-shadow: 0 2px 4px rgba(113, 75, 103, 0.3) !important;
}

/* Today button */
:deep(.fc-today-button) {
  background: #0052cc !important;
  border-color: #0052cc !important;
}

:deep(.fc-today-button:hover) {
  background: white !important;
  color: #0052cc !important;
  border-color: #0052cc !important;
}

/* Calendar title */
:deep(.fc-toolbar-title) {
  color: #714b67 !important;
  font-weight: 700 !important;
  font-size: 1.5rem !important;
}

/* Day headers */
:deep(.fc-col-header-cell) {
  background: #eef3fb !important;
  color: #714b67 !important;
  font-weight: 600 !important;
}

/* Today highlighting */
:deep(.fc-day-today) {
  background: #eef3fb !important;
}

/* Resource headers */
:deep(.fc-resource-area-header) {
  background: #714b67 !important;
  color: white !important;
  font-weight: 600 !important;
}

:deep(.fc-resource) {
  background: #f8f9fa !important;
  border-color: #714b6720 !important;
  color: #714b67 !important;
  font-weight: 500 !important;
}

/* Simple modal styles */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.4);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}
.modal {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  width: 520px;
  max-width: 95vw;
  box-shadow: 0 8px 32px rgba(113, 75, 103, 0.15);
  border: 1px solid #714b6720;
}
.field { margin-bottom: 16px; }
label { display: block; font-weight: 600; margin-bottom: 8px; color: #714b67; }
input, select { 
  width: 100%; 
  padding: 10px 12px; 
  border: 2px solid #714b6730; 
  border-radius: 6px;
  font-size: 14px;
  transition: all 0.2s ease;
}
input:focus, select:focus {
  border-color: #714b67;
  box-shadow: 0 0 0 3px rgba(113, 75, 103, 0.1);
  outline: none;
}
input[type="checkbox"] { width: auto; margin-right: 8px; }
.actions { display: flex; gap: 8px; justify-content: flex-end; margin-top: 12px; }
.primary { 
  background: #714b67 !important; 
  color: #fff !important; 
  padding: 10px 20px !important; 
  border: 2px solid #714b67 !important; 
  border-radius: 6px !important;
  font-weight: 600 !important;
  transition: all 0.2s ease !important;
}
.primary:hover {
  background: var(--btn-default-hover-bg, white) !important;
  color: #714b67 !important;
  transform: translateY(-1px) !important;
}
.danger { 
  background: #dc3545 !important; 
  color: #fff !important; 
  padding: 10px 20px !important; 
  border: 2px solid #dc3545 !important; 
  border-radius: 6px !important;
  margin-left: auto !important;
  font-weight: 600 !important;
  transition: all 0.2s ease !important;
}
.danger:hover {
  background: white !important;
  color: #dc3545 !important;
}
.error { color: #b00020; margin-bottom: 8px; }
</style>
  