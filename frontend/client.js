const API_BASE = "http://127.0.0.1:8000";

export async function fetchClients() {
  const res = await fetch(`${API_BASE}/clients`);
  if (!res.ok) throw new Error("Failed to load clients");
  return res.json();
}

export async function fetchHistory() {
  const res = await fetch(`${API_BASE}/history`);
  if (!res.ok) throw new Error("Failed to load invoice history");
  return res.json();
}

export async function fetchTimesheets() {
  const res = await fetch(`${API_BASE}/timesheet`);
  if (!res.ok) throw new Error("Failed to load timesheets");
  return res.json();
}

export async function generateInvoice(clientId, billingMonth) {
  const res = await fetch(`${API_BASE}/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ client_id: clientId, billing_month: billingMonth }),
  });

  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.detail || "Failed to generate invoice");
  }
  return data;
}

export function getDownloadUrl(filename) {
  return `${API_BASE}/download/${encodeURIComponent(filename)}`;
}
