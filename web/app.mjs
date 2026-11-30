import { csvCell, selectRecords } from "./model.mjs";

const get = id => document.getElementById(id);
const form = get("calculator");
const list = get("records");
const status = get("status");
const railSource = "https://www.tsb.gc.ca/eng/stats/rail/data-5.html";
const rowsPerPage = 30;
const fields = ["id", "mode", "date", "province", "place", "type", "category", "url"];
let current = [];
let pageNumber = 0;
let all;

async function data(file) {
  const response = await fetch(new URL("data/" + file, import.meta.url));
  if (!response.ok) throw new Error("The published records could not be opened.");
  return response.json();
}

function link(label, url) {
  const item = document.createElement("a");
  item.textContent = label;
  item.href = url;
  return item;
}

function showRecord(row, update) {
  const card = get("record");
  card.hidden = false;
  const title = document.createElement("h3");
  title.textContent = `${row.id} · ${row.type || "Occurrence"}`;
  const body = document.createElement("p");
  body.textContent = [row.mode, row.date, row.place, row.province, row.category].filter(Boolean).join(" · ");
  card.replaceChildren(title, body, link(row.url ? "Read the TSB source record" : "Open the TSB rail dataset", row.url ?? railSource));
  if (row.traffic) {
    const context = document.createElement("p");
    const traffic = row.traffic;
    context.textContent = `${traffic.airport} recorded ${traffic.passengers.toLocaleString("en-CA")} passenger boardings and arrivals in ${traffic.year}. `;
    context.append(link("Source table", traffic.source), " · ", link("Compare airport traffic over time", traffic.history));
    card.append(context);
  }
  if (update) {
    const url = new URL(location.href);
    url.searchParams.set("id", row.id);
    history.replaceState(null, "", url);
    card.focus();
  }
}

function page() {
  list.replaceChildren();
  const start = pageNumber * rowsPerPage;
  for (const row of current.slice(start, start + rowsPerPage)) {
    const tr = list.insertRow();
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = row.id;
    button.addEventListener("click", () => showRecord(row, true));
    tr.insertCell().append(button);
    for (const value of [row.date, row.mode, [row.place, row.province].filter(Boolean).join(", "), row.type]) {
      tr.insertCell().textContent = value || "Unreported";
    }
  }
  status.textContent = current.length ? `Showing ${start + 1}–${Math.min(start + rowsPerPage, current.length)} of ${current.length.toLocaleString("en-CA")} records.` : "No records match those filters.";
  get("previous").disabled = pageNumber === 0;
  get("next").disabled = (pageNumber + 1) * rowsPerPage >= current.length;
  get("download").disabled = !current.length;
}

function filter() {
  if (!all) return;
  pageNumber = 0;
  current = selectRecords(all, Object.fromEntries(new FormData(form)));
  page();
}

form.addEventListener("submit", e => { e.preventDefault(); filter(); });
for (const name of ["mode", "province", "year"]) get(name).addEventListener("change", filter);
get("previous").addEventListener("click", () => { pageNumber--; page(); });
get("next").addEventListener("click", () => { pageNumber++; page(); });
get("download").addEventListener("click", () => {
  const text = [fields.join(","), ...current.map(row => fields.map(key => csvCell(row[key])).join(","))].join("\r\n");
  const url = URL.createObjectURL(new Blob([text], { type: "text/csv" }));
  const a = link("Download", url);
  a.download = "transportation-occurrences.csv";
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
try {
  const [rail, investigations] = await Promise.all([data("rail.json"), data("investigations.json")]);
  all = [...rail.records, ...investigations].sort((a, b) => b.date.localeCompare(a.date) || a.id.localeCompare(b.id));
  const options = {
    mode: all.map(row => row.mode), province: all.map(row => row.province), year: all.map(row => row.date.slice(0, 4)),
  };
  for (const [id, raw] of Object.entries(options)) {
    const values = [...new Set(raw.filter(Boolean))].sort();
    if (id === "year") values.reverse();
    for (const value of values) get(id).add(new Option(value, value));
  }
  get("coverage").textContent = `Rail: ${rail.records.length.toLocaleString("en-CA")} records from ${rail.firstYear} onward in the Transport Canada layer, retrieved ${rail.captured.slice(0, 10)} UTC. Other modes: ${investigations.length} selected TSB records.`;
  const preset = new URL(location.href).searchParams;
  for (const name of ["mode", "province", "year"]) {
    const value = preset.get(name);
    if ([...get(name).options].some(option => option.value === value)) get(name).value = value;
  }
  filter();
  const id = preset.get("id");
  const record = all.find(row => row.id === id);
  if (record) showRecord(record, false);
} catch (error) {
  status.textContent = error.message;
}
