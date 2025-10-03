<template>
  <div class="sidebar">
    <div class="sidebar-section">
      <h4>📅 Quick Create</h4>
      <div class="quick-create-dropdown">
        <label for="quick-create-type">Quick Create:</label>
        <select id="quick-create-type" v-model="selectedQuickCreate" @change="handleQuickCreate">
          <option value="">Select Type</option>
          <option value="appointment">📅 Appointment</option>
          <option value="task">✅ Task</option>
        </select>
      </div>
      <div v-if="selectedQuickCreate" class="external-events">
        <div v-if="selectedQuickCreate === 'appointment'" class="external-event appointment-event" :data-event="JSON.stringify({'title':'New Appointment','category':'appointment','color':'#eef3fb','textColor':'#714b67'})">📅 New Appointment</div>
        <div v-if="selectedQuickCreate === 'task'" class="external-event task-event" :data-event="JSON.stringify({'title':'New Task','category':'task','color':'#f8f9fa','textColor':'#714b67','taskId':''})">✅ New Task</div>
      </div>
    </div>

    <div class="sidebar-section">
      <h4>🔍 Filters</h4>
      <div class="filter-group">
        <label>Category</label>
        <select v-model="filters.category" @change="$emit('filter-change', filters)">
          <option value="">All Categories</option>
          <option value="meeting">Meeting</option>
          <option value="call">Call</option>
          <option value="appointment">Appointment</option>
          <option value="task">Task</option>
          <option value="break">Break</option>
        </select>
      </div>

      <div class="filter-group">
        <label>Resource</label>
        <select v-model="filters.resource" @change="$emit('filter-change', filters)">
          <option value="">All Resources</option>
          <option v-for="res in resources" :key="res.id" :value="res.id">
            {{ res.title }}
          </option>
        </select>
      </div>

      <div class="filter-group">
        <label>Status</label>
        <select v-model="filters.status" @change="$emit('filter-change', filters)">
          <option value="">All Status</option>
          <option value="Scheduled">Scheduled</option>
          <option value="Completed">Completed</option>
          <option value="Cancelled">Cancelled</option>
        </select>
      </div>

      <button class="btn-clear" @click="clearFilters">Clear Filters</button>
    </div>

    <div class="sidebar-section">
      <h4>📊 Statistics</h4>
      <div class="stats">
        <div class="stat-item">
          <span class="stat-label">Today's Events</span>
          <span class="stat-value">{{ stats.today }}</span>
        </div>
        <div class="stat-item">
          <span class="stat-label">This Week</span>
          <span class="stat-value">{{ stats.week }}</span>
        </div>
        <div class="stat-item">
          <span class="stat-label">This Month</span>
          <span class="stat-value">{{ stats.month }}</span>
        </div>
      </div>
    </div>

    <div class="sidebar-section">
      <h4>🎨 Legend</h4>
      <div class="legend">
        <div class="legend-item">
          <span class="legend-color" style="background: #714b67"></span>
          <span>Meeting</span>
        </div>
        <div class="legend-item">
          <span class="legend-color" style="background: #0052cc"></span>
          <span>Call</span>
        </div>
        <div class="legend-item">
          <span class="legend-color" style="background: #eef3fb; border: 2px solid #714b67"></span>
          <span>Appointment</span>
        </div>
        <div class="legend-item">
          <span class="legend-color" style="background: #f8f9fa; border: 2px solid #714b67"></span>
          <span>Task</span>
        </div>
        <div class="legend-item">
          <span class="legend-color" style="background: #6c757d"></span>
          <span>Break</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref, defineProps, defineEmits } from 'vue'

const props = defineProps({
  resources: {
    type: Array,
    default: () => []
  },
  stats: {
    type: Object,
  }
})

const emit = defineEmits(['filter-change'])

const filters = reactive({
      category: '',
      resource: '',
      status: ''
    })

const selectedQuickCreate = ref('')
const tasks = ref([])

function handleQuickCreate() {
  // Handle quick create selection change
  console.log('Quick create type selected:', selectedQuickCreate.value);
  console.log('External events container exists:', !!document.querySelector('.external-events'));

  // Force update the draggable elements
  setTimeout(() => {
    const container = document.querySelector('.external-events');
    if (container) {
      console.log('Container children after selection:', container.children.length);
      const draggableElements = container.querySelectorAll('.external-event');
      console.log('Draggable elements after selection:', draggableElements.length);
    }
  }, 100);
}

function clearFilters() {
  filters.category = ''
  filters.resource = ''
  filters.status = ''
  emit('filter-change', filters)
}
</script>

<style scoped>
.sidebar {
  width: 280px;
  padding: 16px;
  background: #000000;
  border-radius: 8px;
  border: 1px solid #714b6730;
  box-shadow: 0 2px 6px rgba(113, 75, 103, 0.1);
  max-height: calc(100vh - 32px);
  overflow-y: auto;
}

.sidebar-section {
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #714b6720;
}

.sidebar-section:last-child {
  border-bottom: none;
}

.sidebar-section h4 {
  margin: 0 0 12px 0;
  color: #ffffff;
  font-size: 14px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.quick-create-dropdown {
  margin-bottom: 16px;
}

.quick-create-dropdown label {
  display: block;
  font-weight: 600;
  margin-bottom: 6px;
  color: #ffffff;
  font-size: 13px;
}

.quick-create-dropdown select {
  width: 100%;
  padding: 8px 10px;
  border: 2px solid #714b6730;
  border-radius: 6px;
  font-size: 13px;
  transition: all 0.2s ease;
  background: white;
}

.quick-create-dropdown select:focus {
  border-color: #714b67;
  box-shadow: 0 0 0 3px rgba(113, 75, 103, 0.1);
  outline: none;
}

.external-event {
  padding: 10px 12px;
  background: #714b67;
  color: white;
  border-radius: 6px;
  cursor: move;
  font-size: 14px;
  font-weight: 500;
  text-align: center;
  user-select: none;
  transition: all 0.2s ease;
  border: 2px solid #714b67;
}

.external-event:hover {
  background: white;
  color: #714b67;
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(113, 75, 103, 0.2);
}

.drag-hint {
  margin-top: 12px;
  font-size: 12px;
  color: #6c757d;
}

.drag-hint input {
  margin-right: 6px;
}

.filter-group {
  margin-bottom: 12px;
}

.filter-group label {
  display: block;
  font-weight: 600;
  margin-bottom: 6px;
  color: #ffffff;
  font-size: 13px;
}

.filter-group select {
  width: 100%;
  padding: 8px 10px;
  border: 2px solid #714b6730;
  border-radius: 6px;
  font-size: 13px;
  transition: all 0.2s ease;
  background: white;
}

.filter-group select:focus {
  border-color: #714b67;
  box-shadow: 0 0 0 3px rgba(113, 75, 103, 0.1);
  outline: none;
}

.btn-clear {
  width: 100%;
  padding: 8px 12px;
  background: white;
  color: #714b67;
  border: 2px solid #714b67;
  border-radius: 6px;
  font-weight: 600;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-clear:hover {
  background: #714b67;
  color: white;
  transform: translateY(-1px);
}

.stats {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 12px;
  background: white;
  border-radius: 6px;
  border: 1px solid #714b6720;
}

.stat-label {
  font-size: 13px;
  color: #ffffff;
  font-weight: 500;
}

.stat-value {
  font-size: 18px;
  font-weight: 700;
  color: #714b67;
}

.legend {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 13px;
  color: #ffffff;
}

.legend-color {
  width: 20px;
  height: 20px;
  border-radius: 4px;
  flex-shrink: 0;
}

/* Scrollbar styling */
.sidebar::-webkit-scrollbar {
  width: 6px;
}

.sidebar::-webkit-scrollbar-track {
  background: #333333;
  border-radius: 3px;
}

.sidebar::-webkit-scrollbar-thumb {
  background: #714b67;
  border-radius: 3px;
}

.sidebar::-webkit-scrollbar-thumb:hover {
  background: #5a3a52;
}
</style>
