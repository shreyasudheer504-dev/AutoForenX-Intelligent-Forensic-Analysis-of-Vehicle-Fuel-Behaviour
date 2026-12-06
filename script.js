const forgotBox =
  document.getElementById("forgotBox");

function showForgotPassword() {
  loginBox.style.display = "none";
  registerBox.style.display = "none";

  if (forgotBox)
    forgotBox.style.display = "block";
}
// ===== REGISTER DOM ELEMENTS =====
const regName = document.getElementById("regName");
const regPhone = document.getElementById("regPhone");
const regPassword = document.getElementById("regPassword");
const regEmail = document.getElementById("regEmail");
const regMsg = document.getElementById("regMsg");
const otpBox = document.getElementById("otpBox");
const otpInput = document.getElementById("otpInput");
const timer = document.getElementById("timer");
const loginBox = document.getElementById("loginBox");
const registerBox = document.getElementById("registerBox");

/* ================= FRAUD MODE (GLOBAL) ================= */
let fraudMode = false;

function triggerFuelFraud() {
  fraudMode = true;
  alert("🚨 Fuel Fraud Simulation Activated!");
}

/* ================= AUTO REDIRECT ================= */
if (
  window.location.pathname.includes("login") &&
  localStorage.getItem("loggedInUser")
) {
  window.location.href = "AutoForenX.html";
}

/* ================= LOGIN ================= */

function login() {
  fetch("http://127.0.0.1:5000/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      identifier: document.getElementById("loginPhone").value,
      password: document.getElementById("loginPassword").value
    })
  })
    .then(res => {
      if (!res.ok) throw new Error();
      return res.json();
    })
    .then(data => {
      localStorage.setItem("loggedInUser", data.username);
      window.location.href = "AutoForenX.html";
    })
    .catch(() => {
      const msg = document.getElementById("loginMsg");
      if (msg) msg.innerText = "Invalid username / phone or password";
    });
}

/* ================= REGISTER + OTP ================= */

let otpTimer;
let timeLeft = 60;

function sendOTP() {
  if (!regName.value || !regPhone.value || !regPassword.value) {
    regMsg.innerText = "Please fill all required fields";
    return;
  }

  if (
    regPassword.value.toLowerCase() ===
    regName.value.toLowerCase()
  ) {
    regMsg.innerText =
      "Password cannot be same as username";
    return;
  }

  if (
    regPassword.value === regPhone.value
  ) {
    regMsg.innerText =
      "Password cannot be same as phone number";
    return;
  }

  if (
    regPassword.value.length < 6
  ) {
    regMsg.innerText =
      "Password must be at least 6 characters";
    return;
  }
  fetch("http://127.0.0.1:5000/send-otp", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      name: regName.value,
      phone: regPhone.value,
      password: regPassword.value,
      email: regEmail.value
    })
  })
    .then(res => res.json())
    .then(() => {
      otpBox.style.display = "block";
      regMsg.innerText = "OTP sent successfully";
      startOTPTimer();
    })
    .catch(() => {
      regMsg.innerText = "Failed to send OTP";
    });
}

function verifyOTP() {
  fetch("http://127.0.0.1:5000/verify-otp", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      phone: regPhone.value,
      otp: otpInput.value
    })
  })
    .then(res => {
      if (!res.ok) throw new Error();
      return res.json();
    })
    .then(() => {
      regMsg.innerText = "Registration successful. Please login.";
      showLogin();
    })
    .catch(() => {
      regMsg.innerText = "Invalid or expired OTP";
    });
}

function startOTPTimer() {
  clearInterval(otpTimer);
  timeLeft = 60;

  otpTimer = setInterval(() => {
    if (!timer) return;

    if (timeLeft > 0) {
      timer.innerText = `Resend OTP in ${timeLeft--}s`;
    } else {
      timer.innerText = "You can resend OTP";
      clearInterval(otpTimer);
    }
  }, 1000);
}

function showRegister() {
  loginBox.style.display = "none";
  registerBox.style.display = "block";
}

function showLogin() {

  registerBox.style.display = "none";

  if (forgotBox)
    forgotBox.style.display = "none";

  loginBox.style.display = "block";
}

/* ================= USER SESSION ================= */

function loadUser() {
  const user = localStorage.getItem("loggedInUser");
  if (!user) window.location.href = "login.html";
  const el = document.getElementById("username");
  if (el) el.innerText = user;
}

function logout() {
  localStorage.removeItem("loggedInUser");
  window.location.href = "login.html";
}

/* ================= SIDEBAR ACTIVE ================= */

document.querySelectorAll(".nav-link").forEach(link => {
  const page = window.location.pathname.split("/").pop() || "AutoForenX.html";
  if (link.getAttribute("href") === page) {
    link.classList.add("active");
  }
});

/* ================= CHART ================= */

let chart;

function loadChart() {
  const canvas = document.getElementById("mileageChart");
  if (!canvas) return;

  fetch("http://127.0.0.1:5000/history")
    .then(res => res.json())
    .then(rows => {
      const labels = rows.map(r => r[2]);
      const fuel = rows.map(r => r[0]);
      const temp = rows.map(r => r[1]);

      if (chart) chart.destroy();

      chart = new Chart(canvas, {
        type: "line",
        data: {
          labels,
          datasets: [
            { label: "Fuel Level", data: fuel, tension: 0.4 },
            { label: "Temperature", data: temp, tension: 0.4 }
          ]
        }
      });
    });
}

/* ================= LIVE DATA ================= */

function startLiveData() {
  fetchLiveData();
  setInterval(fetchLiveData, 5000);
  setInterval(loadChart, 10000);
}

function fetchLiveData() {
  let url = "http://127.0.0.1:5000/live-data";

  if (fraudMode) {
    url += "?fraud=1";
    fraudMode = false; // one-time trigger
  }

  fetch(url)
    .then(res => res.json())
    .then(data => {
      const metrics = document.querySelectorAll(".metric b");
      if (metrics.length >= 4) {
        metrics[0].innerText =
          (data.distance / (100 - data.fuel + 1)).toFixed(2) + " km/L";
        metrics[1].innerText = data.fuel + "%";
        metrics[2].innerText = data.smoke;
        metrics[3].innerText = data.temperature + "°C";
      }

      updateMetricGlow(data);
      updateDashboard(data);
      updateFuelPage(data);
      updateSmokePage(data);
      updateServicePage(data);
      updateXAI(data);
    });
}

/* ================= METRIC GLOW ================= */

function updateMetricGlow(data) {
  const map = [
    ["fuelCard", data.fuel_status === "Normal"],
    ["smokeCard", data.smoke === "Low"],
    ["tempCard", data.temperature < 95],
    ["mileageCard", data.fuel_spam === "Normal"]
  ];

  map.forEach(([id, good]) => {
    const el = document.getElementById(id);
    if (el) el.className = good ? "metric good" : "metric bad";
  });
}

/* ================= DASHBOARD ALERTS ================= */

function updateDashboard(data) {
  const alertBox = document.getElementById("alertBox");
  if (!alertBox) return;

  alertBox.innerHTML = "";

  if (!data.alerts || data.alerts.length === 0) {
    alertBox.innerHTML = "<div>All systems normal</div>";
    return;
  }

  data.alerts.forEach(a => {
    const div = document.createElement("div");
    div.innerText = "⚠ " + a;
    alertBox.appendChild(div);
  });
}

/* ================= FUEL PAGE ================= */

function updateFuelPage(data) {
  const fuelValue = document.getElementById("fuelValue");
  const fuelStatus = document.getElementById("fuelStatus");
  const speedValue = document.getElementById("speedValue");
  const fuelPageAlert = document.getElementById("fuelPageAlert");

  if (fuelValue) fuelValue.innerText = data.fuel + "%";
  if (fuelStatus) fuelStatus.innerText = data.fuel_status;
  if (speedValue) speedValue.innerText = data.speed;

  if (!fuelPageAlert) return;

  if (data.fuel_status !== "Normal") {
    fuelPageAlert.innerText = "⚠ Fuel Level is " + data.fuel_status;
  } 
  else if (data.fuel_spam !== "Normal") {
    fuelPageAlert.innerText =
      `⚠ ${data.fuel_spam} (${data.fuel_spam_confidence}%)`;
  } 
  else {
    fuelPageAlert.innerText = "Fuel system normal";
  }
}

/* ================= SMOKE PAGE ================= */

function updateSmokePage(data) {
  const smokeValue = document.getElementById("smokeValue");
  const tempValue = document.getElementById("tempValue");
  const emissionStatus = document.getElementById("emissionStatus");
  const smokeAlert = document.getElementById("smokePageAlert");

  if (smokeValue) smokeValue.innerText = data.smoke;
  if (tempValue) tempValue.innerText = data.temperature;

  if (emissionStatus) {
    emissionStatus.innerText =
      data.smoke === "High" ? "Critical" : "Normal";
  }

  if (smokeAlert) {
    smokeAlert.innerText =
      data.smoke === "High"
        ? "⚠ High smoke emission detected. Service recommended."
        : "Emission level normal.";
  }
}

/* ================= SERVICE PAGE ================= */

function updateServicePage(data) {
  const serviceReasons = document.getElementById("serviceReasons");
  if (!serviceReasons) return;

  serviceReasons.innerHTML = "";

  if (data.fuel_spam !== "Normal") {
    const li = document.createElement("li");
    li.innerText =
      `Fuel Fraud Detected (${data.fuel_spam_confidence}% confidence, Risk: ${data.fuel_spam_risk})`;
    serviceReasons.appendChild(li);
  }

  if (data.smoke === "High") {
    const li = document.createElement("li");
    li.innerText = "Sustained high smoke emission detected";
    serviceReasons.appendChild(li);
  }

  if (data.fuel_status !== "Normal") {
    const li = document.createElement("li");
    li.innerText = `Fuel Level ${data.fuel_status}`;
    serviceReasons.appendChild(li);
  }

  if (serviceReasons.children.length === 0) {
    serviceReasons.innerHTML = "<li>No service required</li>";
  }
}

/* ================= EXPLAINABLE AI ================= */

function updateXAI(data) {
  const xaiStatus = document.getElementById("xaiStatus");
  const xaiConfidence = document.getElementById("xaiConfidence");
  const xaiRisk = document.getElementById("xaiRisk");
  const xaiReasons = document.getElementById("xaiReasons");

  if (!xaiStatus) return;

  xaiStatus.innerText = data.fuel_spam;
  xaiConfidence.innerText = data.fuel_spam_confidence;
  xaiRisk.innerText = data.fuel_spam_risk;

  xaiReasons.innerHTML = "";

  if (!data.fuel_spam_explanation) return;

  data.fuel_spam_explanation.forEach(r => {
    const li = document.createElement("li");
    li.innerText = "• " + r;
    xaiReasons.appendChild(li);
  });
}

function requestService() {
  fetch("http://127.0.0.1:5000/request-service", {
    method: "POST"
  })
    .then(res => {
      if (!res.ok) throw new Error();
      alert("Service request sent successfully!");
    })
    .catch(() => {
      alert("Failed to send service request");
    });
}

function goService() {
  window.location.href = "service.html";
}