export function selectRecords(records, { text = "", mode = "", province = "", year = "" } = {}) {
  const terms = text.trim().toLowerCase().split(/\s+/).filter(Boolean);
  return records.filter(row => {
    if ((mode && row.mode !== mode) || (province && row.province !== province) || (year && !row.date.startsWith(year + "-"))) return false;
    const haystack = [row.id, row.mode, row.province, row.place, row.type, row.category].join(" ").toLowerCase();
    return terms.every(term => haystack.includes(term));
  });
}

export function csvCell(value) {
  const text = String(value ?? "");
  const safe = /^[=+@-]/.test(text) ? "'" + text : text;
  return '"' + safe.replaceAll('"', '""') + '"';
}
