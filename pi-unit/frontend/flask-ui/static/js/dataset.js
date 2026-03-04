let selected = new Set();

function toggleSelection(id) {
  const card = document.querySelector(`[data-id="${id}"]`);
  const iconBox = card.querySelector(".checkBoxIcon i");

  if (selected.has(id)) {
    selected.delete(id);
    card.classList.remove("ring-2", "ring-blue-500");
    iconBox.setAttribute("data-lucide", "square");
  } else {
    selected.add(id);
    card.classList.add("ring-2", "ring-blue-500");
    iconBox.setAttribute("data-lucide", "check-square");
  }

  updateControls();
  lucide.createIcons();
}

function toggleSelectAll() {
  const cards = document.querySelectorAll("[data-id]");
  selected.size === cards.length ? selected.clear() : cards.forEach(c => selected.add(c.dataset.id));

  cards.forEach(card => {
    const icon = card.querySelector(".checkBoxIcon i");
    if (selected.has(card.dataset.id)) {
      card.classList.add("ring-2", "ring-blue-500");
      icon.setAttribute("data-lucide", "check-square");
    } else {
      card.classList.remove("ring-2", "ring-blue-500");
      icon.setAttribute("data-lucide", "square");
    }
  });

  updateControls();
  lucide.createIcons();
}

function updateControls() {
  document.getElementById("deleteSelectedBtn").classList.toggle("hidden", selected.size === 0);
}

function deleteImage(id, e) {
  e.stopPropagation();
  fetch(`/delete/${id}`, { method: "POST" })
    .then(() => location.reload());
}

function deleteSelected() {
  selected.forEach(id => fetch(`/delete/${id}`, { method: "POST" }));
  setTimeout(() => location.reload(), 500);
}

function deleteAllImages() {
  if (!confirm("Delete all images?")) return;
  selected.forEach(id => fetch(`/delete/${id}`, { method: "POST" }));
  setTimeout(() => location.reload(), 500);
}

function uploadImages() {
  const target_ip = prompt("Enter training server IP:");
  if (!target_ip) return;

  fetch("/transfer", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ target_ip })
  })
    .then(res => res.json())
    .then(() => alert("Images uploaded successfully"));
}