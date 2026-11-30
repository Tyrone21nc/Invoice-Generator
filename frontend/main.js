import { fetchClients, fetchHistory, fetchTimesheets, generateInvoice, getDownloadUrl } from "./client.js";

const form = document.getElementById("invoice-form");
const clientSelect = document.getElementById("client-select");
const monthInput = document.getElementById("billing-month");
const generateBtn = document.getElementById("generate-btn");
const statusBox = document.getElementById("status-box");
const historyBody = document.getElementById("history-body");
const timesheetsHead = document.getElementById("timesheets-head");
const timesheetsBody = document.getElementById("timesheets-body");

function showStatus(message, isError = false) {
  statusBox.innerHTML = message;
  statusBox.className = `status ${isError ? "error" : "success"}`;
}

async function loadClientsDropdown() {
  try {
    const clients = await fetchClients();
    clientSelect.innerHTML = `<option value="">-- Select a Client --</option>`;

    // Supports either a dict {"CL-001": {...}} or a list [{"client_id": "CL-001", ...}]
    const entries = Array.isArray(clients)
      ? clients.map((c) => [c.client_id || c.id, c])
      : Object.entries(clients);

    for (const [id, info] of entries) {
      const option = document.createElement("option");
      option.value = id;
      option.textContent = `${id} — ${info.company_name || id}`;
      clientSelect.appendChild(option);
    }
  } catch (err) {
    clientSelect.innerHTML = `<option value="">Error loading clients (is backend running?)</option>`;
  }
}

async function loadHistoryTable() {
  try {
    const rows = await fetchHistory();
    if (!rows.length) {
      historyBody.innerHTML = `<tr><td colspan="5" class="empty-state">No invoices generated yet.</td></tr>`;
      return;
    }

    historyBody.innerHTML = rows
      .slice()
      .reverse()
      .map((row) => {
        const filename = row.output_file.split(/[/\\]/).pop();
        return `
          <tr>
            <td><strong>${row.invoice_number}</strong></td>
            <td>${row.company_name} (${row.client_id})</td>
            <td>${row.billing_month}</td>
            <td>$${Number(row.total_amount).toLocaleString("en-US", { minimumFractionDigits: 2 })}</td>
            <td><a href="${getDownloadUrl(filename)}" download>Download .xlsx</a></td>
          </tr>
        `;
      })
      .join("");
  } catch (err) {
    console.error(err);
  }
}

async function loadTimesheetsTable() {
  try {
    const data = await fetchTimesheets();

    if (!Array.isArray(data) || !data.length) {
      timesheetsBody.innerHTML = `<tr><td colspan="5" class="empty-state">No timesheets found.</td></tr>`;
      return;
    }

    // Handle 2D array from csv.reader vs array of objects from csv.DictReader
    const isArrayOfArrays = Array.isArray(data[0]);
    const headers = isArrayOfArrays ? data[0] : Object.keys(data[0]);
    const rows = isArrayOfArrays ? data.slice(1) : data;

    if (!rows.length) {
      timesheetsBody.innerHTML = `<tr><td colspan="${headers.length}" class="empty-state">No timesheets found.</td></tr>`;
      return;
    }

    // Format headers nicely (e.g., "client_id" -> "Client Id")
    timesheetsHead.innerHTML = `
      <tr>
        ${headers.map((h) => `<th>${String(h).replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase())}</th>`).join("")}
      </tr>
    `;

    timesheetsBody.innerHTML = rows
      .map((row) => {
        const cells = isArrayOfArrays ? row : headers.map((h) => row[h] ?? "");
        return `
          <tr>
            ${cells
              .map((val, idx) => (idx === 0 ? `<td><strong>${val}</strong></td>` : `<td>${val}</td>`))
              .join("")}
          </tr>
        `;
      })
      .join("");
  } catch (err) {
    console.error(err);
    timesheetsBody.innerHTML = `<tr><td colspan="5" class="empty-state">Error loading timesheets.</td></tr>`;
  }
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const clientId = clientSelect.value;
  const billingMonth = monthInput.value;

  if (!clientId || !billingMonth) return;

  generateBtn.disabled = true;
  generateBtn.textContent = "Generating...";

  try {
    const result = await generateInvoice(clientId, billingMonth);
    const downloadLink = getDownloadUrl(result.filename);

    showStatus(
      `Generated <strong>${result.invoice_number}</strong> ($${result.grand_total.toFixed(2)} due ${result.due_date}) — ` +
      `<a href="${downloadLink}" download>Download ${result.filename}</a>`
    );

    await loadHistoryTable();
  } catch (err) {
    showStatus(`Error: ${err.message}`, true);
  } finally {
    generateBtn.disabled = false;
    generateBtn.textContent = "Generate Excel Invoice";
  }
});

// Initialize page
loadClientsDropdown();
loadHistoryTable();
loadTimesheetsTable();
