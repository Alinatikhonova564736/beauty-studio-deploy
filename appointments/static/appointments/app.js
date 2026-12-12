const API_BASE = "/appointments/api";
const csrfToken = document.querySelector("[name=csrfmiddlewaretoken]").value;

async function apiRequest(url, options = {}) {
    const response = await fetch(url, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": csrfToken,
            ...(options.headers || {})
        },
        credentials: "same-origin"
    });
    let data = null;
    if (response.status !== 204) {
        data = await response.json().catch(() => null);
    }
    if (!response.ok) {
        let msg = "Ошибка запроса";
        if (data) {
            if (data.error) msg = data.error;
            else msg = Object.entries(data)
                .map(([k, v]) => `${k}: ${Array.isArray(v) ? v.join("; ") : v}`)
                .join("\n");
        }
        throw new Error(msg);
    }
    return data;
}

const message = document.getElementById("message");
function showMessage(text, isError = false) {
    message.textContent = text;
    message.className = "alert " + (isError ? "alert-danger" : "alert-success");
    setTimeout(() => { message.textContent = ""; message.className = ""; }, 4000);
}

const serviceSelect = document.getElementById("service");
const masterSelect = document.getElementById("master");
const masterFilter = document.getElementById("master-filter");

let mastersCache = [];

async function loadServices() {
    const services = await apiRequest(`${API_BASE}/services/`);
    serviceSelect.replaceChildren();
    for (const s of services) {
        const opt = document.createElement("option");
        opt.value = s.id;
        opt.textContent = `${s.name} — ${s.price} ₽ (${s.duration_min} мин)`;
        serviceSelect.append(opt);
    }
}

async function loadMasters() {
    mastersCache = await apiRequest(`${API_BASE}/masters/`);
    masterSelect.replaceChildren();
    const noneOpt = document.createElement("option");
    noneOpt.value = "";
    noneOpt.textContent = "— Без мастера —";
    masterSelect.append(noneOpt);
    for (const m of mastersCache) {
        const opt = document.createElement("option");
        opt.value = m.id;
        opt.textContent = `${m.name} (★${m.rating})`;
        masterSelect.append(opt);
    }
    masterFilter.replaceChildren();
    const allOpt = document.createElement("option");
    allOpt.value = "";
    allOpt.textContent = "Все мастера";
    masterFilter.append(allOpt);
    for (const m of mastersCache) {
        const opt = document.createElement("option");
        opt.value = m.id;
        opt.textContent = m.name;
        masterFilter.append(opt);
    }
}

const form = document.getElementById("booking-form");
form.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
        await apiRequest(`${API_BASE}/bookings/`, {
            method: "POST",
            body: JSON.stringify({
                service: Number(serviceSelect.value),
                appointment_date: document.getElementById("appointment_date").value,
                notes: ""
            })
        });
        showMessage("✅ Запись успешно создана");
        await loadBookings();
    } catch (err) {
        showMessage("Ошибка: " + err.message, true);
    }
});

const list = document.getElementById("bookings-list");
const statusFilter = document.getElementById("status-filter");

const STATUS_LABELS = {
    pending: "Ожидает", assigned: "Мастер назначен",
    confirmed: "Подтверждена", completed: "Завершена", cancelled: "Отменена"
};
const STATUS_COLORS = {
    pending: "bg-yellow-lt", assigned: "bg-purple-lt",
    confirmed: "bg-blue-lt", completed: "bg-green-lt", cancelled: "bg-red-lt"
};

function mastersOptionsHtml() {
    return mastersCache.map(m => `<option value="${m.id}">${m.name} (★${m.rating})</option>`).join("");
}

async function loadBookings() {
    const params = new URLSearchParams();
    if (statusFilter.value) params.set("status", statusFilter.value);
    if (masterFilter.value) params.set("master", masterFilter.value);
    const url = `${API_BASE}/bookings/` + (params.toString() ? "?" + params : "");
    try {
        const bookings = await apiRequest(url);
        list.replaceChildren();
        if (!bookings.length) {
            list.innerHTML = "<p>Записей не найдено</p>";
            return;
        }
        for (const b of bookings) {
            const row = document.createElement("div");
            row.className = "border-bottom py-3";
            row.dataset.bookingId = b.id;
            const masterInfo = b.master_name
                ? `<br><small class="text-muted">👤 ${b.master_name}</small>` : "";
            const eventsHtml = (b.events || []).map(ev => `
                <div class="event-item">
                    <strong>${ev.event_type}</strong>
                    <span class="text-muted">(${ev.old_status || "—"} → ${ev.new_status || "—"})</span>
                    <br><small>${ev.user_name} · ${new Date(ev.created_at).toLocaleString("ru-RU")}</small>
                    ${ev.comment ? `<br><small class="text-muted">💬 ${ev.comment}</small>` : ""}
                </div>
            `).join("");
            row.innerHTML = `
                <div class="d-flex justify-content-between align-items-start gap-3">
                    <div>
                        <strong>${b.service_name}</strong><br>
                        <small class="text-muted">${new Date(b.appointment_date).toLocaleString("ru-RU")} · ${b.service_price} ₽${masterInfo}</small>
                    </div>
                    <span class="badge ${STATUS_COLORS[b.status]}">${STATUS_LABELS[b.status]}</span>
                    <div class="btn-group">
                        ${b.status === "pending"
                            ? `<button class="btn btn-sm btn-secondary" data-act="assign" data-id="${b.id}">Назначить мастера</button>`
                            : ""}
                        ${b.status === "assigned"
                            ? `<button class="btn btn-sm btn-success" data-act="confirm" data-id="${b.id}">Подтвердить</button>`
                            : ""}
                        ${b.status === "confirmed"
                            ? `<button class="btn btn-sm btn-primary" data-act="complete" data-id="${b.id}">Завершить</button>`
                            : ""}
                        ${(b.status === "pending" || b.status === "assigned" || b.status === "confirmed")
                            ? `<button class="btn btn-sm btn-danger" data-act="cancel" data-id="${b.id}">Отменить</button>`
                            : ""}
                        <button class="btn btn-sm btn-outline-danger" data-act="delete" data-id="${b.id}">🗑</button>
                    </div>
                </div>
                <div class="assign-panel mt-2" hidden>
                    <div class="row g-2 align-items-end">
                        <div class="col-md-6">
                            <label class="form-label small">Выберите мастера:</label>
                            <select class="form-select form-select-sm assign-master-select">
                                <option value="">— выберите —</option>
                                ${mastersOptionsHtml()}
                            </select>
                        </div>
                        <div class="col-md-6">
                            <button class="btn btn-sm btn-success assign-confirm-btn" data-id="${b.id}">Подтвердить назначение</button>
                            <button class="btn btn-sm btn-link assign-cancel-btn">Отмена</button>
                        </div>
                    </div>
                </div>
                <div class="mt-2 events-panel" hidden>
                    <h4 class="text-muted small">История событий</h4>
                    ${eventsHtml || "<p class='text-muted small'>Событий нет</p>"}
                </div>
                <div class="mt-2">
                    <button class="btn btn-sm btn-link" data-act="toggle-events" data-id="${b.id}">
                        Показать историю (${(b.events || []).length})
                    </button>
                </div>
            `;
            list.append(row);
        }
    } catch (err) {
        showMessage("Ошибка загрузки: " + err.message, true);
    }
}

list.addEventListener("click", async (e) => {
    const btn = e.target.closest("button[data-act]");
    if (btn) {
        const id = btn.dataset.id;
        const act = btn.dataset.act;
        try {
            if (act === "toggle-events") {
                const card = btn.closest(".border-bottom");
                const panel = card.querySelector(".events-panel");
                panel.hidden = !panel.hidden;
                btn.textContent = panel.hidden
                    ? `Показать историю (${panel.querySelectorAll(".event-item").length})`
                    : "Скрыть историю";
                return;
            }
            if (act === "assign") {
                const card = btn.closest(".border-bottom");
                const panel = card.querySelector(".assign-panel");
                panel.hidden = !panel.hidden;
                return;
            }
            if (act === "confirm") {
                await apiRequest(`${API_BASE}/bookings/${id}/confirm/`, {
                    method: "POST", body: JSON.stringify({})
                });
                showMessage("✅ Запись подтверждена");
            } else if (act === "complete") {
                await apiRequest(`${API_BASE}/bookings/${id}/complete/`, {
                    method: "POST", body: JSON.stringify({})
                });
                showMessage("✅ Запись завершена");
            } else if (act === "cancel") {
                await apiRequest(`${API_BASE}/bookings/${id}/cancel/`, {
                    method: "POST", body: JSON.stringify({ reason: "Отмена клиентом" })
                });
                showMessage("✅ Запись отменена");
            } else if (act === "delete") {
                if (!confirm("Удалить запись?")) return;
                await apiRequest(`${API_BASE}/bookings/${id}/`, { method: "DELETE" });
                showMessage("Запись удалена");
            }
            await loadBookings();
        } catch (err) {
            showMessage("Ошибка: " + err.message, true);
        }
        return;
    }

    const confirmAssignBtn = e.target.closest(".assign-confirm-btn");
    if (confirmAssignBtn) {
        const id = confirmAssignBtn.dataset.id;
        const card = confirmAssignBtn.closest(".border-bottom");
        const select = card.querySelector(".assign-master-select");
        const masterId = select.value;
        if (!masterId) {
            showMessage("Выберите мастера из списка", true);
            return;
        }
        try {
            await apiRequest(`${API_BASE}/bookings/${id}/assign/`, {
                method: "POST",
                body: JSON.stringify({ master: Number(masterId) })
            });
            showMessage("✅ Мастер назначен");
            await loadBookings();
        } catch (err) {
            showMessage("Ошибка: " + err.message, true);
        }
        return;
    }

    const cancelAssignBtn = e.target.closest(".assign-cancel-btn");
    if (cancelAssignBtn) {
        const card = cancelAssignBtn.closest(".border-bottom");
        card.querySelector(".assign-panel").hidden = true;
    }
});

statusFilter.addEventListener("change", loadBookings);
masterFilter.addEventListener("change", loadBookings);

(async () => {
    try {
        await loadServices();
        await loadMasters();
        await loadBookings();
    } catch (err) {
        showMessage("Ошибка инициализации: " + err.message, true);
    }
})();