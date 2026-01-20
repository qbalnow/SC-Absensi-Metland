<script setup>
import { ref, computed, onMounted } from "vue";

let rfidInput = ""; // Variabel untuk menyimpan data RFID
const currentStatus = ref("check_in"); // Default status
const currentTime = ref(new Date()); // Current time for clock

// Card ID mappings
const checkInCards = ['4125123068']; // Control cards to change state to check_in
const checkOutCards = ['1469273554']; // Control cards to change state to check_out
const isStateChangeCard = (rfid) => checkInCards.includes(rfid) || checkOutCards.includes(rfid);

// Computed property untuk display status
const statusDisplay = computed(() => {
  return currentStatus.value === "check_in" ? "MASUK (Check-In)" : "KELUAR (Check-Out)";
});

const statusColor = computed(() => {
  return currentStatus.value === "check_in" ? "#38ef7d" : "#eb3349";
});

// Computed property untuk clock display
const clockDisplay = computed(() => {
  return currentTime.value.toLocaleTimeString('id-ID', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false
  });
});

const dateDisplay = computed(() => {
  return currentTime.value.toLocaleDateString('id-ID', {
    weekday: 'long',
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  });
});

// Function to determine status from card ID
function getStatusFromCard(rfid) {
  if (checkOutCards.includes(rfid)) {
    return "check_out";
  } else if (checkInCards.includes(rfid)) {
    return "check_in";
  }
  return "check_in"; // Default
}

// Initialize status from localStorage and update clock
onMounted(() => {
  const savedStatus = localStorage.getItem("currentStatus");
  if (savedStatus) {
    currentStatus.value = savedStatus;
  }
  
  // Update clock every second
  setInterval(() => {
    currentTime.value = new Date();
  }, 1000);
});

document.addEventListener("keydown", (event) => {
  // Tangkap setiap input dari keyboard
  if (event.key === "Enter") {
    // Check if this is a state-change card
    if (isStateChangeCard(rfidInput)) {
      // Only change status, don't route
      const status = getStatusFromCard(rfidInput);
      currentStatus.value = status;
      localStorage.setItem("currentStatus", status);
      console.log(`Status changed to: ${status}`);
    } else {
      // Regular attendance card - route to UserView
      window.location.href = `/user/${rfidInput}`;
    }
    rfidInput = ""; // Reset variabel
  } else if (!isNaN(event.key) && event.key !== " ") {
    rfidInput += event.key; // Tambahkan karakter ke rfidInput
  }
});
</script>

<template>
  <main>
    
    <div class="container">
      <h2>Selamat Datang di Sistem Absensi Metland School</h2>
      <img src="https://smkmetland.net/ppdb/wp-content/uploads/2022/11/cropped-cropped-cropped-LOGO-SMK-METLAND2-copy-1024x1024-4-120x120.png" alt="" />
      
      <!-- Status Display -->
      <div class="status-box">
        <p class="status-label">Status Saat Ini:</p>
        <div class="time">{{ clockDisplay }}</div>
        <div class="date">{{ dateDisplay }}</div>
        <p class="status-value" :style="{ color: statusColor }">{{ statusDisplay }}</p>
      </div>
      
      <h2>Silahkan Tap Kartu Anda</h2>
    </div>
  </main>
</template>
<style>
.clock-box {
  position: fixed;
  top: 20px;
  left: 50%;
  transform: translateX(-50%);
  background: rgba(255, 255, 255, 0.1);
  padding: 15px 30px;
  border-radius: 15px;
  border: 1px solid rgba(255, 255, 255, 0.2);
  text-align: center;
  z-index: 100;
  backdrop-filter: blur(10px);
}

.time {
  font-size: 36px;
  font-weight: bold;
  color: #ffffff;
  margin: 0;
  font-family: 'Courier New', monospace;
}

.date {
  font-size: 14px;
  color: #ccc;
  margin: 5px 0 0 0;
  text-transform: capitalize;
}

.container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 30px;
}

.status-box {
  background: rgba(255, 255, 255, 0.1);
  padding: 25px 40px;
  border-radius: 12px;
  border: 2px solid rgba(255, 255, 255, 0.2);
  text-align: center;
  min-width: 300px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
}

.status-label {
  font-size: 16px;
  color: #ccc;
  margin: 0 0 10px 0;
  font-weight: 500;
}

.status-value {
  font-size: 20px;
  font-weight: bold;
  margin: 0;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
  transition: color 0.3s ease;
}
</style>
