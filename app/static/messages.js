// The error codes of the backend in German.

const MESSAGES = {
  name_taken: "Diesen Namen gibt es schon, vielleicht im Archiv.",
  not_found: "Diesen Eintrag gibt es nicht mehr.",
  unknown_reference: "Diese Sorte gibt es nicht mehr.",
  recipe_address: "Das ist nicht die Adresse eines Rezepts auf maischemalzundmehr.de.",
  recipe_not_found: "Dieses Rezept gibt es auf maischemalzundmehr.de nicht mehr.",
  recipe_site_unavailable: "maischemalzundmehr.de ist gerade nicht erreichbar.",
  recipe_format: "Dieses Rezept kann die App nicht lesen.",
  no_connection: "Keine Verbindung zur App.",
};

export function message(error) {
  if (error.code === "validation_error") return "Diese Eingabe ist nicht gültig.";
  return MESSAGES[error.code] ?? "Das hat nicht geklappt.";
}
