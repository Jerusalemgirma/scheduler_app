<template>
  <div class="scheduler-app">
    <Sidebar 
      :resources="resources" 
      :stats="stats"
      @filter-change="handleFilterChange"
    />
    <Calendar 
      ref="calendarRef"
      :filters="filters"
    />
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import Sidebar from './Sidebar.vue'
import Calendar from './Calendar.vue'

const calendarRef = ref(null)
const resources = ref([])
const events = ref([])
const filters = reactive({
  category: '',
  resource: '',
  status: ''
})

const stats = computed(() => {
  const now = new Date()
  const today = now.toISOString().split('T')[0]
  
  const todayEvents = events.value.filter(e => {
    const eventDate = new Date(e.start).toISOString().split('T')[0]
    return eventDate === today
  })
  
  const weekStart = new Date(now)
  weekStart.setDate(now.getDate() - now.getDay())
  const weekEnd = new Date(weekStart)
  weekEnd.setDate(weekStart.getDate() + 7)
  
  const weekEvents = events.value.filter(e => {
    const eventDate = new Date(e.start)
    return eventDate >= weekStart && eventDate < weekEnd
  })
  
  const monthStart = new Date(now.getFullYear(), now.getMonth(), 1)
  const monthEnd = new Date(now.getFullYear(), now.getMonth() + 1, 0)
  
  const monthEvents = events.value.filter(e => {
    const eventDate = new Date(e.start)
    return eventDate >= monthStart && eventDate <= monthEnd
  })
  
  return {
    today: todayEvents.length,
    week: weekEvents.length,
    month: monthEvents.length
  }
})

function handleFilterChange(newFilters) {
  Object.assign(filters, newFilters)
  // Trigger calendar refetch with filters
  if (calendarRef.value) {
    calendarRef.value.refetchEvents()
  }
}

async function fetchAllEvents() {
  if (calendarRef.value) {
    const calendarApi = calendarRef.value.getApi();
    events.value = await calendarApi.getEvents().map(e => e.toPlainObject());
  }
}

onMounted(async () => {
  // Wait for the calendar to be ready and fetch initial events
  setTimeout(fetchAllEvents, 1000); // Use a timeout to ensure calendar is mounted
});
</script>

<style scoped>
.scheduler-app {
  display: flex;
  gap: 16px;
  padding: 16px;
  min-height: 100vh;
  background: white;
  width: 100%;
  box-sizing: border-box;
}

@media (max-width: 768px) {
  .scheduler-app {
    flex-direction: column;
  }
}
</style>
