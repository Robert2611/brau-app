// Values calculated from a batch. They are never saved. Each function returns
// null while something it needs is missing.

const HOT_WORT = 0.96; // volume after cooling down; the volume after the boil is measured hot
const USUAL_PLATO = 12; // for planning, before anything is measured
const ETHANOL_KG_PER_L = 0.789;
const ETHANOL_PER_SUGAR = 0.51; // grams from one gram of sugar

const known = (...values) => values.every((value) => value !== null);

const density = (plato) => 1 + plato / (258.6 - (227.1 * plato) / 258.2);

const platoOf = (gravity) => (258.6 * (gravity - 1)) / (1 + (227.1 / 258.2) * (gravity - 1));

// The wort after the boil in °P. The density is more accurate, the optical value only a substitute.
function wort(brew) {
  const { plato, plato_optical: optical } = brew.measurements.post_boil;
  return plato ?? optical;
}

// The apparent extract after fermentation in °P. The alcohol raises the optical
// value, which Terrill's linear formula corrects with the optical value before.
function apparentExtract(brew) {
  const { plato, plato_optical: optical } = brew.measurements.post_fermentation;
  const before = brew.measurements.post_boil.plato_optical ?? wort(brew);
  if (plato !== null || !known(optical, before)) return plato;
  return platoOf(1 - 0.00085683 * before + 0.0034941 * optical);
}

// Alcohol by volume in %: {total, sugar}, sugar being the part from the sugar in
// the bottle. Balling's formula, with the real extract from the apparent one.
export function alcohol(brew) {
  const before = wort(brew);
  const after = apparentExtract(brew);
  if (!known(before, after) || after > before) return null;
  let sugar = 0;
  if (brew.sugar_g_per_bottle) {
    if (!brew.bottle_size_l) return null;
    sugar = ((brew.sugar_g_per_bottle / brew.bottle_size_l) * ETHANOL_PER_SUGAR) / (ETHANOL_KG_PER_L * 10);
  }
  const realExtract = 0.1808 * before + 0.8192 * after;
  const byWeight = (before - realExtract) / (2.0665 - 0.010665 * before);
  return { total: (byWeight * density(after)) / ETHANOL_KG_PER_L + sugar, sugar };
}

// Bitterness after Tinseth: {ibu, planned}, planned being true while a measured
// value is missing. Whirlpool and dry hops don't count, first wort hops boil all the time.
export function bitterness(brew) {
  const plato = wort(brew);
  const measured = brew.measurements.post_boil.volume_l;
  const volume = measured === null ? brew.planned_volume_l : measured * HOT_WORT;
  if (!volume || brew.hops.length === 0) return null;
  const forGravity = 1.65 * 0.000125 ** (density(plato ?? USUAL_PLATO) - 1);
  let ibu = 0;
  for (const hop of brew.hops) {
    if (hop.type !== "boil" && hop.type !== "first_wort") continue;
    const minutes = hop.type === "boil" ? hop.time_min : brew.boil_min;
    if (!known(hop.amount_g, hop.alpha_pct, minutes)) return null;
    const forTime = (1 - Math.exp(-0.04 * minutes)) / 4.15;
    ibu += (forGravity * forTime * hop.amount_g * hop.alpha_pct * 10) / volume;
  }
  return { ibu, planned: !known(plato, measured) };
}

// Brewhouse efficiency in %: the share of the malt that is extract in the wort after the boil.
export function efficiency(brew) {
  const plato = wort(brew);
  const volume = brew.measurements.post_boil.volume_l;
  if (!known(plato, volume, ...brew.malts.map((malt) => malt.amount_kg))) return null;
  const malt = brew.malts.reduce((sum, { amount_kg: amount }) => sum + amount, 0);
  return malt === 0 ? null : (volume * HOT_WORT * density(plato) * plato) / malt;
}
