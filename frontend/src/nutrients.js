// The nutrients on a hay analysis, in the order a report usually lists them.
// key: the Swedish name the API uses (KEYWORDS in src/ocr/report_parser.py)
// required: matches REQUIRED in src/ocr/hay_builder.py
export const HAY_NUTRIENTS = [
  { key: 'torrsubstans', label: 'Dry matter', swedish: 'Torrsubstans', unit: '%', required: true },
  { key: 'energi', label: 'Energy', swedish: 'Omsättbar energi', unit: 'MJ/kg DM', required: true },
  { key: 'smältbart', label: 'Digestible crude protein', swedish: 'Smältbart råprotein', unit: 'g/kg DM', required: true },
  { key: 'kalcium', label: 'Calcium', swedish: 'Kalcium', unit: 'g/kg DM', required: true },
  { key: 'fosfor', label: 'Phosphorus', swedish: 'Fosfor', unit: 'g/kg DM', required: true },
  { key: 'magnesium', label: 'Magnesium', swedish: 'Magnesium', unit: 'g/kg DM', required: true },
  { key: 'natrium', label: 'Sodium', swedish: 'Natrium', unit: 'g/kg DM', required: false },
  { key: 'koppar', label: 'Copper', swedish: 'Koppar', unit: 'mg/kg DM', required: false },
  { key: 'zink', label: 'Zinc', swedish: 'Zink', unit: 'mg/kg DM', required: false },
  { key: 'mangan', label: 'Manganese', swedish: 'Mangan', unit: 'mg/kg DM', required: false },
  { key: 'järn', label: 'Iron', swedish: 'Järn', unit: 'mg/kg DM', required: false },
]

// Keys of nutrient_coverage in the /ration answer. The values are amounts per day.
export const COVERAGE_LABELS = {
  energy_mj_per_kg_dm: { label: 'Energy', unit: 'MJ' },
  digestible_protein_g_per_kg_dm: { label: 'Digestible protein', unit: 'g' },
  calcium_g_per_kg_dm: { label: 'Calcium', unit: 'g' },
  phosphorus_g_per_kg_dm: { label: 'Phosphorus', unit: 'g' },
  magnesium_g_per_kg_dm: { label: 'Magnesium', unit: 'g' },
  salt_g_per_kg_dm: { label: 'Salt', unit: 'g' },
  copper_mg_per_kg_dm: { label: 'Copper', unit: 'mg' },
  zinc_mg_per_kg_dm: { label: 'Zinc', unit: 'mg' },
  manganese_mg_per_kg_dm: { label: 'Manganese', unit: 'mg' },
  iron_mg_per_kg_dm: { label: 'Iron', unit: 'mg' },
  selenium_mg_per_kg_dm: { label: 'Selenium', unit: 'mg' },
}

// Feed names in dataset/concentrates.csv, with their category
const FEEDS = {
  oats: { label: 'Oats', category: 'Grain' },
  barley: { label: 'Barley', category: 'Grain' },
  corn: { label: 'Maize', category: 'Grain' },
  wheat: { label: 'Wheat', category: 'Grain' },
  wheat_bran: { label: 'Wheat bran', category: 'Grain by-product' },
  sugar_beet_pulp: { label: 'Sugar beet pulp', category: 'Fibre' },
  lucerne_chaff: { label: 'Lucerne chaff', category: 'Legume roughage' },
  lucerne_pellets: { label: 'Lucerne pellets', category: 'Legume roughage' },
  soybean_meal: { label: 'Soybean meal', category: 'Protein' },
  potato_protein: { label: 'Potato protein', category: 'Protein' },
  field_beans: { label: 'Field beans', category: 'Protein' },
  peas: { label: 'Peas', category: 'Protein' },
  rapeseed_meal: { label: 'Rapeseed meal', category: 'Protein' },
  crushed_linseed: { label: 'Crushed linseed', category: 'Oilseed' },
  linseed_oil: { label: 'Linseed oil', category: 'Oil' },
  rapeseed_oil: { label: 'Rapeseed oil', category: 'Oil' },
  calcium_carbonate: { label: 'Limestone (calcium carbonate)', category: 'Mineral' },
  magnesium_oxide: { label: 'Magnesium oxide', category: 'Mineral' },
  salt: { label: 'Salt', category: 'Mineral' },
}

export function feedInfo(name) {
  if (FEEDS[name]) {
    return FEEDS[name]
  }
  // A feed added to the dataset later: "new_feed" → "New feed"
  const words = name.replace(/_/g, ' ')
  return { label: words.charAt(0).toUpperCase() + words.slice(1), category: 'Feed' }
}

// Show amounts without pointless decimals: 70.00000036 → "70", 0.0566 → "0.06"
export function formatAmount(value) {
  if (value === 0) {
    return '0'
  }
  if (Math.abs(value) >= 100) {
    return Math.round(value).toString()
  }
  if (Math.abs(value) >= 10) {
    return (Math.round(value * 10) / 10).toString()
  }
  return (Math.round(value * 100) / 100).toString()
}
