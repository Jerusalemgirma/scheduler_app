<template>
    <FullCalendar
      :plugins="[timeGridPlugin, interactionPlugin]"
      initial-view="timeGridWeek"
      :events="fetchEvents"
      selectable
      editable
      @select="handleSelect"
      @eventDrop="handleUpdate"
      @eventResize="handleUpdate"
    />
  </template>
  
  <script>
  import FullCalendar from "@fullcalendar/vue3"
  import timeGridPlugin from "@fullcalendar/timegrid"
  import listPlugin from "@fullcalendar/list"
  import interactionPlugin from "@fullcalendar/interaction"
  
  export default {
    components: { FullCalendar },
    methods: {
      async fetchEvents(fetchInfo, successCallback) {
        const res = await fetch(
          `/api/method/scheduler_app.api.get_events?start=${fetchInfo.startStr}&end=${fetchInfo.endStr}`
        );
        const data = await res.json();
        successCallback(data.message);
      },
      async handleSelect(info) {
        let customer = prompt("Enter customer name:");
        if (customer) {
          await fetch("/api/method/scheduler_app.api.book_slot", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              customer: customer,
              start: info.startStr,
              end: info.endStr
            })
          });
          this.$refs.fc.getApi().refetchEvents();
        }
      },
      async handleUpdate(info) {
        await fetch("/api/method/scheduler_app.api.update_event", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            id: info.event.id,
            start: info.event.startStr,
            end: info.event.endStr
          })
        });
        this.$refs.fc.getApi().refetchEvents();
      }
    }
  }
  </script>
  