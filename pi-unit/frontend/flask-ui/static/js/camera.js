let cameraActive = false;
let autoCapture = false;
let captureCount = 0;
let autoInterval = null;

const videoFeed = document.getElementById("videoFeed");
const inactive = document.getElementById("cameraInactive");
const activeBadge = document.getElementById("cameraActiveBadge");
const autoBadge = document.getElementById("autoCaptureBadge");

const startBtn = document.getElementById("startCameraBtn");
const autoBtn = document.getElementById("autoCaptureBtn");
const manualBtn = document.getElementById("manualCaptureBtn");
const stopBtn = document.getElementById("stopCameraBtn");
const finishBtn = document.getElementById("finishBtn");
const counter = document.getElementById("captureCount");

startBtn.onclick = () => {
  videoFeed.src = "/video_feed";
  videoFeed.classList.remove("hidden");
  inactive.classList.add("hidden");
  activeBadge.classList.remove("hidden");

  startBtn.classList.add("hidden");
  autoBtn.classList.remove("hidden");
  manualBtn.classList.remove("hidden");
  stopBtn.classList.remove("hidden");

  cameraActive = true;
};

manualBtn.onclick = captureImage;

autoBtn.onclick = () => {
  autoCapture = !autoCapture;

  if (autoCapture) {
    autoBtn.innerHTML = '<i data-lucide="square"></i> End Auto Capture';
    autoBtn.classList.replace("bg-blue-600", "bg-red-600");
    autoBadge.classList.remove("hidden");

    autoInterval = setInterval(captureImage, 1000);
  } else {
    stopAutoCapture();
  }

  lucide.createIcons();
};

stopBtn.onclick = () => {
  stopAutoCapture();
  videoFeed.src = "";
  videoFeed.classList.add("hidden");
  inactive.classList.remove("hidden");
  activeBadge.classList.add("hidden");

  startBtn.classList.remove("hidden");
  autoBtn.classList.add("hidden");
  manualBtn.classList.add("hidden");
  stopBtn.classList.add("hidden");

  if (captureCount > 0) finishBtn.classList.remove("hidden");
};

function stopAutoCapture() {
  autoCapture = false;
  autoBadge.classList.add("hidden");

  if (autoInterval) clearInterval(autoInterval);
  autoInterval = null;

  autoBtn.innerHTML = '<i data-lucide="play"></i> Start Auto Capture';
  autoBtn.classList.replace("bg-red-600", "bg-blue-600");

  lucide.createIcons();
}

function captureImage() {
  fetch("/capture", { method: "POST" })
    .then(res => res.json())
    .then(data => {
      if (data.status === "success") {
        captureCount++;
        counter.innerText = captureCount;
        finishBtn.classList.remove("hidden");
      }
    });
}