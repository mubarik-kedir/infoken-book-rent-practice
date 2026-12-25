const ADDIS_ABABA_FORMATTER = new Intl.DateTimeFormat("en-GB", {
  timeZone: "Africa/Addis_Ababa",
  year: "numeric",
  month: "short",
  day: "2-digit",
  hour: "2-digit",
  minute: "2-digit",
});

export function formatAddisTime(isoString) {
  if (!isoString) {
    return "—";
  }
  const date = new Date(isoString);
  if (Number.isNaN(date.getTime())) {
    return String(isoString);
  }
  return `${ADDIS_ABABA_FORMATTER.format(date)} EAT`;
}
