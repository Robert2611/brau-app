// The error codes of the backend in German.

const MESSAGES = {
  name_taken: "Diesen Namen gibt es schon, vielleicht im Archiv.",
  not_found: "Diesen Eintrag gibt es nicht mehr.",
  unknown_reference: "Diese Sorte gibt es nicht mehr.",
  no_connection: "Keine Verbindung zur App.",
};

export function message(error) {
  if (error.code === "validation_error") return "Diese Eingabe ist nicht gültig.";
  return MESSAGES[error.code] ?? "Das hat nicht geklappt.";
}
