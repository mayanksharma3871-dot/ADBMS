// ============================================================================
// CartNova: Online Shopping Management System (ADBMS Capstone Project)
// File: 01_product_specs_setup.js
// Engine: MongoDB 9.0 (mongosh)
// Purpose: Populate `online_shopping_db.product_specs` with 30 heterogeneous,
//          schema-flexible product specification documents linked 1-to-1 with
//          MySQL `PRODUCT` via `product_id` and `_id` (`spec_001`..`spec_030`).
// ============================================================================

const shoppingDb = db.getSiblingDB("online_shopping_db");
shoppingDb.product_specs.drop();

const productSpecs = [
  {
    _id: "spec_001",
    product_id: 1,
    sku: "ELE-LAP-001",
    product_name: "NovaBook Pro 14 OLED Ultrabook",
    category_name: "Laptops & Tablets",
    brand: "NovaTech",
    price_inr: 84999,
    specs: {
      processor: "Intel Core Ultra 7 155H",
      ram_gb: 16,
      storage: { type: "NVMe Gen4 SSD", capacity_gb: 1024 },
      display: { size_inches: 14.0, resolution: "2880x1800", panel: "OLED", refresh_rate_hz: 120 },
      battery_whr: 72,
      weight_kg: 1.28,
      ports: ["2x Thunderbolt 4", "HDMI 2.1", "USB-A 3.2", "3.5mm Audio"],
      os: "Windows 11 Home",
      warranty_months: 24
    },
    variants: [
      { variant_sku: "ELE-LAP-001-SLV", color: "Space Silver", extra_price: 0, in_stock: true },
      { variant_sku: "ELE-LAP-001-BLK", color: "Obsidian Black", extra_price: 2000, in_stock: true }
    ],
    highlights: ["120Hz 2.8K OLED Panel", "16GB LPDDR5X RAM", "14-Hour Battery Life", "Wi-Fi 7 Ready"],
    tags: ["ultrabook", "oled", "laptop", "thunderbolt", "lightweight"],
    rating_summary: { avg_rating: 4.8, total_reviews: 142, verified_buyers: 128 },
    recent_reviews: [
      { reviewer: "Aarav S.", rating: 5, comment: "Razor-sharp OLED screen and silent thermals.", verified: true, date: "2026-11-10" },
      { reviewer: "Sneha I.", rating: 5, comment: "Compiles code effortlessly all day.", verified: true, date: "2026-10-28" }
    ]
  },
  {
    _id: "spec_002",
    product_id: 2,
    sku: "ELE-LAP-002",
    product_name: "NovaBook Air 13 M-Series",
    category_name: "Laptops & Tablets",
    brand: "NovaTech",
    price_inr: 69999,
    specs: {
      processor: "NovaSilicon M3 8-Core",
      ram_gb: 16,
      storage: { type: "NVMe SSD", capacity_gb: 512 },
      display: { size_inches: 13.6, resolution: "2560x1664", panel: "IPS Liquid", refresh_rate_hz: 60 },
      battery_whr: 54,
      weight_kg: 1.19,
      ports: ["2x USB4", "MagCharge", "3.5mm Audio"],
      fanless_design: true,
      warranty_months: 12
    },
    variants: [
      { variant_sku: "ELE-LAP-002-MID", color: "Midnight Blue", extra_price: 0, in_stock: true },
      { variant_sku: "ELE-LAP-002-STR", color: "Starlight", extra_price: 0, in_stock: true }
    ],
    highlights: ["Fanless Silent Cooling", "18-Hour All-Day Battery", "1.19 kg Featherweight"],
    tags: ["laptop", "fanless", "student", "portable", "long-battery"],
    rating_summary: { avg_rating: 4.7, total_reviews: 98, verified_buyers: 90 },
    recent_reviews: [
      { reviewer: "Neha K.", rating: 5, comment: "Battery genuinely lasts two full workdays.", verified: true, date: "2026-09-14" }
    ]
  },
  {
    _id: "spec_003",
    product_id: 3,
    sku: "ELE-LAP-003",
    product_name: "TitanForge X16 Gaming Laptop",
    category_name: "Laptops & Tablets",
    brand: "TitanForge",
    price_inr: 124999,
    specs: {
      processor: "AMD Ryzen 9 8945HS",
      gpu: "NVIDIA GeForce RTX 4070 8GB",
      ram_gb: 32,
      storage: { type: "PCIe 4.0 NVMe", capacity_gb: 1024 },
      display: { size_inches: 16.0, resolution: "2560x1600", panel: "Mini-LED", refresh_rate_hz: 240 },
      cooling: "Dual Vapor Chamber + Liquid Metal",
      weight_kg: 2.35,
      warranty_months: 24
    },
    variants: [
      { variant_sku: "ELE-LAP-003-TIT", color: "Titanium Grey", extra_price: 0, in_stock: true }
    ],
    highlights: ["240Hz QHD+ Mini-LED", "RTX 4070 140W TGP", "32GB DDR5-5600"],
    tags: ["gaming", "rtx-4070", "laptop", "240hz", "workstation"],
    rating_summary: { avg_rating: 4.9, total_reviews: 64, verified_buyers: 61 },
    recent_reviews: [
      { reviewer: "Ishaan P.", rating: 5, comment: "Runs ML workloads and AAA titles smoothly.", verified: true, date: "2026-08-19" }
    ]
  },
  {
    _id: "spec_004",
    product_id: 4,
    sku: "ELE-LAP-004",
    product_name: "SlatePad Pro 11 Tablet",
    category_name: "Laptops & Tablets",
    brand: "Zenith",
    price_inr: 42999,
    specs: {
      processor: "Snapdragon 8 Gen 3",
      ram_gb: 12,
      storage: { type: "UFS 4.0", capacity_gb: 256 },
      display: { size_inches: 11.2, resolution: "2880x1800", panel: "LTPO LCD", refresh_rate_hz: 144 },
      stylus_support: true,
      battery_mah: 8800,
      warranty_months: 12
    },
    variants: [
      { variant_sku: "ELE-LAP-004-256", color: "Graphite", extra_price: 0, in_stock: true },
      { variant_sku: "ELE-LAP-004-512", color: "Graphite 512GB", extra_price: 6000, in_stock: true }
    ],
    highlights: ["144Hz Adaptive Display", "Low-Latency Stylus Included", "Quad Dolby Speakers"],
    tags: ["tablet", "stylus", "note-taking", "portable"],
    rating_summary: { avg_rating: 4.6, total_reviews: 77, verified_buyers: 70 },
    recent_reviews: []
  },
  {
    _id: "spec_005",
    product_id: 5,
    sku: "ELE-AUD-005",
    product_name: "Apex ANC Studio Headphones",
    category_name: "Audio & Wearables",
    brand: "ApexSound",
    price_inr: 14999,
    specs: {
      driver_size_mm: 40,
      anc_db: 48,
      bluetooth_version: "5.4",
      codecs: ["LDAC", "AAC", "SBC", "aptX Adaptive"],
      battery_life_hours: 60,
      multipoint_pairing: true,
      weight_grams: 254,
      warranty_months: 18
    },
    variants: [
      { variant_sku: "ELE-AUD-005-BLK", color: "Matte Black", extra_price: 0, in_stock: true },
      { variant_sku: "ELE-AUD-005-SND", color: "Warm Sand", extra_price: 500, in_stock: true }
    ],
    highlights: ["48dB Hybrid Adaptive ANC", "60-Hour Playback", "Hi-Res LDAC Wireless"],
    tags: ["wireless", "noise-cancelling", "headphones", "bluetooth", "ldac"],
    rating_summary: { avg_rating: 4.7, total_reviews: 215, verified_buyers: 194 },
    recent_reviews: [
      { reviewer: "Diya V.", rating: 5, comment: "Blocks flight cabin noise completely.", verified: true, date: "2026-07-02" }
    ]
  },
  {
    _id: "spec_006",
    product_id: 6,
    sku: "ELE-AUD-006",
    product_name: "Apex Buds Pro 3 TWS Earbuds",
    category_name: "Audio & Wearables",
    brand: "ApexSound",
    price_inr: 6999,
    specs: {
      driver_type: "11mm Dynamic + Planar Tweeter",
      anc_db: 45,
      bluetooth_version: "5.4",
      water_resistance_ip: "IP55",
      battery_life_hours: 38,
      wireless_charging: true,
      codecs: ["LDAC", "AAC"]
    },
    variants: [
      { variant_sku: "ELE-AUD-006-WHT", color: "Pearl White", extra_price: 0, in_stock: true },
      { variant_sku: "ELE-AUD-006-GRN", color: "Sage Green", extra_price: 0, in_stock: true }
    ],
    highlights: ["Dual Coaxial Drivers", "IP55 Sweat & Dust Proof", "Low-Latency 45ms Gaming Mode"],
    tags: ["wireless", "earbuds", "noise-cancelling", "bluetooth", "tws"],
    rating_summary: { avg_rating: 4.5, total_reviews: 310, verified_buyers: 280 },
    recent_reviews: []
  },
  {
    _id: "spec_007",
    product_id: 7,
    sku: "ELE-AUD-007",
    product_name: "PulseWatch AMOLED SmartWatch",
    category_name: "Audio & Wearables",
    brand: "PulseGear",
    price_inr: 11999,
    specs: {
      display: { size_inches: 1.43, panel: "AMOLED", brightness_nits: 1200 },
      sensors: ["Dual-Band GPS", "SpO2", "Heart Rate", "Skin Temp", "Barometer"],
      water_resistance_ip: "5ATM",
      battery_life_days: 14,
      bluetooth_calling: true
    },
    variants: [
      { variant_sku: "ELE-AUD-007-46", color: "46mm Titanium", extra_price: 0, in_stock: true }
    ],
    highlights: ["14-Day Battery Life", "Dual-Frequency GPS", "5ATM Swim-Proof"],
    tags: ["smartwatch", "fitness", "gps", "amoled", "wireless"],
    rating_summary: { avg_rating: 4.6, total_reviews: 124, verified_buyers: 115 },
    recent_reviews: []
  },
  {
    _id: "spec_008",
    product_id: 8,
    sku: "ELE-AUD-008",
    product_name: "SoundBar 360 Dolby Home Speaker",
    category_name: "Audio & Wearables",
    brand: "ApexSound",
    price_inr: 18999,
    specs: {
      channels: "3.1.2 Dolby Atmos",
      rms_power_watts: 360,
      wireless_subwoofer: true,
      connectivity: ["HDMI eARC", "Optical", "Bluetooth 5.3", "Wi-Fi AirPlay 2"],
      dimensions_cm: { width: 96, height: 6.5, depth: 11 }
    },
    variants: [
      { variant_sku: "ELE-AUD-008-BLK", color: "Charcoal Mesh", extra_price: 0, in_stock: true }
    ],
    highlights: ["360W True Dolby Atmos", "Upward-Firing Height Channels", "Wireless Subwoofer"],
    tags: ["speaker", "dolby-atmos", "wireless", "home-theatre", "bluetooth"],
    rating_summary: { avg_rating: 4.7, total_reviews: 52, verified_buyers: 49 },
    recent_reviews: []
  },
  {
    _id: "spec_009",
    product_id: 9,
    sku: "ELE-MOB-009",
    product_name: "Zenith X5 Pro 5G Smartphone",
    category_name: "Smartphones",
    brand: "Zenith",
    price_inr: 54999,
    specs: {
      processor: "Snapdragon 8 Gen 3",
      ram_gb: 12,
      storage_gb: 256,
      display: { size_inches: 6.78, panel: "LTPO AMOLED", refresh_rate_hz: 120 },
      camera_mp: { main: 50, ultrawide: 50, telephoto_3x: 64, front: 32 },
      battery_mah: 5400,
      charging_watts: 100,
      water_resistance_ip: "IP68"
    },
    variants: [
      { variant_sku: "ELE-MOB-009-EMR", color: "Emerald Silk", extra_price: 0, in_stock: true },
      { variant_sku: "ELE-MOB-009-OBS", color: "Obsidian Matte", extra_price: 0, in_stock: true }
    ],
    highlights: ["50MP Triple OIS Camera", "100W SuperCharge (24 min full)", "IP68 Rated"],
    tags: ["5g", "smartphone", "amoled", "flagship", "camera"],
    rating_summary: { avg_rating: 4.8, total_reviews: 186, verified_buyers: 170 },
    recent_reviews: []
  },
  {
    _id: "spec_010",
    product_id: 10,
    sku: "ELE-MOB-010",
    product_name: "Zenith Lite 5G 128GB",
    category_name: "Smartphones",
    brand: "Zenith",
    price_inr: 24999,
    specs: {
      processor: "MediaTek Dimensity 7300",
      ram_gb: 8,
      storage_gb: 128,
      display: { size_inches: 6.67, panel: "AMOLED", refresh_rate_hz: 120 },
      battery_mah: 5000,
      charging_watts: 67
    },
    variants: [
      { variant_sku: "ELE-MOB-010-BLU", color: "Glacier Blue", extra_price: 0, in_stock: true }
    ],
    highlights: ["120Hz Vivid AMOLED", "Sony LYT-600 50MP Sensor", "4 Years Security Updates"],
    tags: ["5g", "smartphone", "budget-flagship", "amoled"],
    rating_summary: { avg_rating: 4.4, total_reviews: 205, verified_buyers: 188 },
    recent_reviews: []
  },
  {
    _id: "spec_011",
    product_id: 11,
    sku: "ELE-MOB-011",
    product_name: "NovaCharge 65W GaN Fast Charger",
    category_name: "Smartphones",
    brand: "NovaTech",
    price_inr: 2499,
    specs: {
      technology: "GaN III",
      max_output_watts: 65,
      ports: ["2x USB-C PD 3.0", "1x USB-A QC 3.0"],
      weight_grams: 112,
      foldable_plug: false,
      protections: ["Over-voltage", "Thermal Guard", "Short-circuit"]
    },
    variants: [
      { variant_sku: "ELE-MOB-011-BLK", color: "Charcoal", extra_price: 0, in_stock: true }
    ],
    highlights: ["Charges Laptop + Phone Simultaneously", "Compact GaN III Chip", "BIS Certified"],
    tags: ["charger", "gan", "usb-c", "fast-charging"],
    rating_summary: { avg_rating: 4.7, total_reviews: 412, verified_buyers: 390 },
    recent_reviews: []
  },
  {
    _id: "spec_012",
    product_id: 12,
    sku: "FSH-APP-012",
    product_name: "Vastra Linen Mandarin Collar Shirt",
    category_name: "Fashion & Apparel",
    brand: "VastraLoom",
    price_inr: 2199,
    specs: {
      fabric: "100% European Flax Linen",
      gsm: 155,
      fit_type: "Tailored Regular",
      available_sizes: ["S", "M", "L", "XL", "XXL"],
      care_instructions: ["Cold gentle wash", "Line dry in shade", "Warm steam iron"],
      occasion: "Smart Casual"
    },
    variants: [
      { variant_sku: "FSH-APP-012-IVO", color: "Ivory White", extra_price: 0, in_stock: true },
      { variant_sku: "FSH-APP-012-SAG", color: "Olive Sage", extra_price: 0, in_stock: true }
    ],
    highlights: ["Breathable Pure Linen", "Pre-Washed Soft Finish", "Mother-of-Pearl Buttons"],
    tags: ["shirt", "linen", "summer", "apparel", "breathable"],
    rating_summary: { avg_rating: 4.5, total_reviews: 89, verified_buyers: 82 },
    recent_reviews: []
  },
  {
    _id: "spec_013",
    product_id: 13,
    sku: "FSH-APP-013",
    product_name: "Vastra Merino Wool Crew Sweater",
    category_name: "Fashion & Apparel",
    brand: "VastraLoom",
    price_inr: 3499,
    specs: {
      fabric: "100% Extra-Fine Merino Wool (19.5 micron)",
      fit_type: "Classic Slim",
      available_sizes: ["S", "M", "L", "XL"],
      care_instructions: ["Hand wash cold", "Dry flat", "Do not tumble dry"],
      season: "Winter"
    },
    variants: [
      { variant_sku: "FSH-APP-013-NVY", color: "Deep Navy", extra_price: 0, in_stock: true },
      { variant_sku: "FSH-APP-013-BUR", color: "Burgundy", extra_price: 0, in_stock: true }
    ],
    highlights: ["Zero-Itch Merino Wool", "Thermoregulating Knit", "Ribbed Cuffs"],
    tags: ["sweater", "wool", "winter", "apparel"],
    rating_summary: { avg_rating: 4.6, total_reviews: 47, verified_buyers: 45 },
    recent_reviews: []
  },
  {
    _id: "spec_014",
    product_id: 14,
    sku: "FSH-APP-014",
    product_name: "UrbanDenim Selvedge Tapered Jeans",
    category_name: "Fashion & Apparel",
    brand: "UrbanDenim",
    price_inr: 2999,
    specs: {
      fabric: "98% Organic Cotton, 2% Elastane (12.5 oz)",
      fit_type: "Slim Tapered",
      available_sizes: ["28", "30", "32", "34", "36"],
      closure: "YKK Brass Zip & Button",
      wash: "Deep Indigo Rinse"
    },
    variants: [
      { variant_sku: "FSH-APP-014-IND", color: "Raw Indigo", extra_price: 0, in_stock: true }
    ],
    highlights: ["12.5 oz Comfort Stretch Denim", "Reinforced Chain-Stitch Hem"],
    tags: ["jeans", "denim", "apparel", "casual"],
    rating_summary: { avg_rating: 4.4, total_reviews: 112, verified_buyers: 101 },
    recent_reviews: []
  },
  {
    _id: "spec_015",
    product_id: 15,
    sku: "FSH-FTW-015",
    product_name: "StrideCraft AeroRun Marathon Shoes",
    category_name: "Men & Women Footwear",
    brand: "StrideCraft",
    price_inr: 5999,
    specs: {
      upper_material: "Engineered Jacquard Mesh",
      midsole: "Nitrogen-Infused PEBA Foam",
      heel_drop_mm: 8,
      weight_grams_uk8: 228,
      available_sizes_uk: [6, 7, 8, 9, 10, 11],
      surface: "Road Running"
    },
    variants: [
      { variant_sku: "FSH-FTW-015-COR", color: "Solar Coral", extra_price: 0, in_stock: true },
      { variant_sku: "FSH-FTW-015-ICE", color: "Ice Blue", extra_price: 0, in_stock: true }
    ],
    highlights: ["8mm Responsive Heel Drop", "High-Abrasion Carbon Rubber Outsole", "228g Ultra-Light"],
    tags: ["running-shoes", "footwear", "marathon", "fitness"],
    rating_summary: { avg_rating: 4.8, total_reviews: 163, verified_buyers: 150 },
    recent_reviews: []
  },
  {
    _id: "spec_016",
    product_id: 16,
    sku: "FSH-FTW-016",
    product_name: "StrideCraft Classic Court Sneakers",
    category_name: "Men & Women Footwear",
    brand: "StrideCraft",
    price_inr: 3999,
    specs: {
      upper_material: "Full-Grain Vegan Microfiber Leather",
      insole: "Ortholite Memory Foam",
      available_sizes_uk: [6, 7, 8, 9, 10],
      sole: "Vulcanized Cup Rubber"
    },
    variants: [
      { variant_sku: "FSH-FTW-016-WHT", color: "Crisp White/Navy", extra_price: 0, in_stock: true }
    ],
    highlights: ["All-Day Ortholite Cushioning", "Minimalist Court Silhouette"],
    tags: ["sneakers", "footwear", "casual"],
    rating_summary: { avg_rating: 4.5, total_reviews: 95, verified_buyers: 88 },
    recent_reviews: []
  },
  {
    _id: "spec_017",
    product_id: 17,
    sku: "FSH-FTW-017",
    product_name: "LeatherCraft Chelsea Formal Boots",
    category_name: "Men & Women Footwear",
    brand: "StrideCraft",
    price_inr: 6499,
    specs: {
      upper_material: "Full-Grain Argentinian Calf Leather",
      construction: "Blake Stitched",
      lining: "Breathable Kidskin",
      available_sizes_uk: [7, 8, 9, 10, 11]
    },
    variants: [
      { variant_sku: "FSH-FTW-017-TAN", color: "Burnished Tan", extra_price: 0, in_stock: true },
      { variant_sku: "FSH-FTW-017-ESP", color: "Espresso Brown", extra_price: 0, in_stock: true }
    ],
    highlights: ["Blake-Stitched Resoleable Construction", "Elasticated Side Gussets"],
    tags: ["boots", "formal", "leather", "footwear"],
    rating_summary: { avg_rating: 4.7, total_reviews: 54, verified_buyers: 51 },
    recent_reviews: []
  },
  {
    _id: "spec_018",
    product_id: 18,
    sku: "HOM-KIT-018",
    product_name: "HomeEase Barista Espresso Machine",
    category_name: "Kitchen Appliances",
    brand: "HomeEase",
    price_inr: 22999,
    specs: {
      pump_pressure_bar: 20,
      power_watts: 1450,
      water_tank_liters: 1.8,
      portafilter_mm: 58,
      pid_temp_control: true,
      steam_wand: "Commercial 360 Swivel",
      dimensions_cm: { width: 28, height: 32, depth: 31 },
      warranty_months: 24
    },
    variants: [
      { variant_sku: "HOM-KIT-018-SS", color: "Brushed Steel", extra_price: 0, in_stock: true }
    ],
    highlights: ["20-Bar Italian ULKA Pump", "PID Digital Temp Stability", "58mm Commercial Portafilter"],
    tags: ["espresso", "coffee", "kitchen", "appliance"],
    rating_summary: { avg_rating: 4.8, total_reviews: 73, verified_buyers: 68 },
    recent_reviews: []
  },
  {
    _id: "spec_019",
    product_id: 19,
    sku: "HOM-KIT-019",
    product_name: "HomeEase Digital Air Fryer 6.5L",
    category_name: "Kitchen Appliances",
    brand: "HomeEase",
    price_inr: 7499,
    specs: {
      capacity_liters: 6.5,
      power_watts: 1700,
      temp_range_c: "40C - 200C",
      presets_count: 10,
      basket_coating: "PTFE-Free Ceramic Non-Stick",
      energy_rating_stars: 5,
      warranty_months: 24
    },
    variants: [
      { variant_sku: "HOM-KIT-019-BLK", color: "Matte Onyx", extra_price: 0, in_stock: true }
    ],
    highlights: ["85% Less Oil Cooking", "Dishwasher-Safe Ceramic Basket", "Viewing Window"],
    tags: ["air-fryer", "kitchen", "appliance", "healthy-cooking"],
    rating_summary: { avg_rating: 4.6, total_reviews: 190, verified_buyers: 175 },
    recent_reviews: []
  },
  {
    _id: "spec_020",
    product_id: 20,
    sku: "HOM-KIT-020",
    product_name: "HomeEase NutriBlend 1200W Mixer",
    category_name: "Kitchen Appliances",
    brand: "HomeEase",
    price_inr: 5499,
    specs: {
      power_watts: 1200,
      motor_type: "Pure Copper 22,000 RPM",
      jars_included: ["1.5L Wet Jar", "1.0L Dry Jar", "0.5L Chutney Jar"],
      blades: "Japanese SS-304 6-Fin",
      warranty_months: 36
    },
    variants: [
      { variant_sku: "HOM-KIT-020-GRY", color: "Metallic Slate", extra_price: 0, in_stock: true }
    ],
    highlights: ["1200W Heavy-Duty Copper Motor", "3-Year Motor Warranty"],
    tags: ["mixer", "blender", "kitchen", "appliance"],
    rating_summary: { avg_rating: 4.5, total_reviews: 118, verified_buyers: 109 },
    recent_reviews: []
  },
  {
    _id: "spec_021",
    product_id: 21,
    sku: "HOM-APP-021",
    product_name: "PureAir HEPA-13 Smart Purifier",
    category_name: "Home & Kitchen",
    brand: "HomeEase",
    price_inr: 12999,
    specs: {
      cadr_m3_hr: 420,
      coverage_sqft: 520,
      filtration_stages: ["Pre-Filter", "True H13 HEPA", "Activated Carbon"],
      noise_db_sleep: 21,
      smart_features: ["Wi-Fi App Control", "PM2.5 Laser Sensor", "Alexa & Google Home"],
      energy_rating_stars: 5
    },
    variants: [
      { variant_sku: "HOM-APP-021-WHT", color: "Arctic White", extra_price: 0, in_stock: true }
    ],
    highlights: ["Captures 99.97% PM2.5 & Allergens", "Whisper-Quiet 21dB Sleep Mode"],
    tags: ["air-purifier", "smart-home", "hepa", "wireless"],
    rating_summary: { avg_rating: 4.7, total_reviews: 84, verified_buyers: 79 },
    recent_reviews: []
  },
  {
    _id: "spec_022",
    product_id: 22,
    sku: "HOM-APP-022",
    product_name: "RoboSweep LiDAR Robot Vacuum",
    category_name: "Home & Kitchen",
    brand: "HomeEase",
    price_inr: 27999,
    specs: {
      navigation: "360 LDS LiDAR + ToF",
      suction_pa: 5500,
      battery_mah: 5200,
      runtime_mins: 180,
      mopping_support: true,
      smart_features: ["Multi-Floor Mapping", "No-Go Zones", "Auto-Dock Recharge"]
    },
    variants: [
      { variant_sku: "HOM-APP-022-BLK", color: "Graphite Black", extra_price: 0, in_stock: true }
    ],
    highlights: ["5500Pa HyperSuction", "Vacuum + Electronically Controlled Mop", "LiDAR Room Mapping"],
    tags: ["robot-vacuum", "smart-home", "lidar", "wireless"],
    rating_summary: { avg_rating: 4.8, total_reviews: 67, verified_buyers: 62 },
    recent_reviews: []
  },
  {
    _id: "spec_023",
    product_id: 23,
    sku: "BOK-TEC-023",
    product_name: "Designing Data-Intensive Systems",
    category_name: "Books & Stationery",
    brand: "Lexicon",
    price_inr: 1499,
    specs: {
      author: "Martin Kleppmann",
      isbn_13: "978-1449373320",
      publisher: "O'Reilly / Lexicon India Edition",
      pages: 616,
      language: "English",
      format: "Paperback",
      topics: ["Distributed Systems", "Replication", "Consensus", "Stream Processing"]
    },
    variants: [
      { variant_sku: "BOK-TEC-023-PB", color: "Paperback", extra_price: 0, in_stock: true }
    ],
    highlights: ["Essential Distributed Databases Reference", "616 Illustrated Pages"],
    tags: ["book", "databases", "distributed-systems", "engineering"],
    rating_summary: { avg_rating: 4.9, total_reviews: 520, verified_buyers: 495 },
    recent_reviews: [
      { reviewer: "Varun C.", rating: 5, comment: "Must-read for every ADBMS and backend student.", verified: true, date: "2026-07-04" }
    ]
  },
  {
    _id: "spec_024",
    product_id: 24,
    sku: "BOK-TEC-024",
    product_name: "Database Internals Deep Dive",
    category_name: "Books & Stationery",
    brand: "Lexicon",
    price_inr: 1399,
    specs: {
      author: "Alex Petrov",
      isbn_13: "978-1492040347",
      publisher: "Lexicon Technical Press",
      pages: 373,
      language: "English",
      format: "Paperback",
      topics: ["B-Trees", "LSM-Trees", "Buffer Pools", "Distributed Transactions"]
    },
    variants: [
      { variant_sku: "BOK-TEC-024-PB", color: "Paperback", extra_price: 0, in_stock: true }
    ],
    highlights: ["B-Tree vs LSM-Tree Storage Engines", "Transaction Isolation & Recovery"],
    tags: ["book", "databases", "b-tree", "internals"],
    rating_summary: { avg_rating: 4.8, total_reviews: 210, verified_buyers: 198 },
    recent_reviews: []
  },
  {
    _id: "spec_025",
    product_id: 25,
    sku: "BOK-STA-025",
    product_name: "Archival Dotted Hardcover Journal",
    category_name: "Books & Stationery",
    brand: "Lexicon",
    price_inr: 699,
    specs: {
      paper_gsm: 120,
      pages: 192,
      ruling: "5mm Dot Grid",
      size: "A5 (148 x 210 mm)",
      binding: "Lay-Flat Thread Sewn",
      features: ["Dual Ribbon Bookmarks", "Back Expandable Pocket"]
    },
    variants: [
      { variant_sku: "BOK-STA-025-TEA", color: "Forest Teal", extra_price: 0, in_stock: true }
    ],
    highlights: ["120gsm Fountain-Pen Friendly Paper", "180-Degree Lay-Flat Binding"],
    tags: ["notebook", "stationery", "journal", "dot-grid"],
    rating_summary: { avg_rating: 4.7, total_reviews: 156, verified_buyers: 145 },
    recent_reviews: []
  },
  {
    _id: "spec_026",
    product_id: 26,
    sku: "SPT-FIT-026",
    product_name: "PulseGear Adjustable Dumbbell 24kg",
    category_name: "Sports & Fitness",
    brand: "PulseGear",
    price_inr: 8999,
    specs: {
      weight_range_kg: "2.5 kg to 24 kg",
      increments_count: 15,
      material: "Cast Iron Core + Nylon Coating",
      locking_mechanism: "One-Hand Dial Select",
      tray_included: true
    },
    variants: [
      { variant_sku: "SPT-FIT-026-SNG", color: "Single 24kg", extra_price: 0, in_stock: true }
    ],
    highlights: ["Replaces 15 Pairs of Dumbbells", "1-Second Weight Dial"],
    tags: ["fitness", "dumbbell", "home-gym", "strength"],
    rating_summary: { avg_rating: 4.7, total_reviews: 92, verified_buyers: 87 },
    recent_reviews: []
  },
  {
    _id: "spec_027",
    product_id: 27,
    sku: "SPT-FIT-027",
    product_name: "PulseGear Pro Grip TPE Yoga Mat",
    category_name: "Sports & Fitness",
    brand: "PulseGear",
    price_inr: 1799,
    specs: {
      material: "Eco-Friendly Dual-Layer TPE",
      thickness_mm: 6,
      dimensions_cm: { length: 183, width: 61 },
      carry_strap_included: true
    },
    variants: [
      { variant_sku: "SPT-FIT-027-IND", color: "Indigo/Grey", extra_price: 0, in_stock: true }
    ],
    highlights: ["6mm Joint-Cushioning Density", "Sweat-Resistant Anti-Slip Texture"],
    tags: ["yoga", "fitness", "mat", "workout"],
    rating_summary: { avg_rating: 4.6, total_reviews: 240, verified_buyers: 220 },
    recent_reviews: []
  },
  {
    _id: "spec_028",
    product_id: 28,
    sku: "SPT-FIT-028",
    product_name: "PulseGear Carbon Badminton Racket",
    category_name: "Sports & Fitness",
    brand: "PulseGear",
    price_inr: 4299,
    specs: {
      frame_material: "High-Modulus Toray Graphite",
      weight_class: "4U (82g)",
      max_tension_lbs: 30,
      balance: "Even-Head Heavy",
      factory_strung: true
    },
    variants: [
      { variant_sku: "SPT-FIT-028-RED", color: "Crimson Carbon", extra_price: 0, in_stock: true }
    ],
    highlights: ["82g Aerospace Carbon Frame", "Up to 30 lbs String Tension"],
    tags: ["badminton", "sports", "racket", "carbon"],
    rating_summary: { avg_rating: 4.7, total_reviews: 61, verified_buyers: 58 },
    recent_reviews: []
  },
  {
    _id: "spec_029",
    product_id: 29,
    sku: "ELE-LAP-029",
    product_name: "NovaDock 11-in-1 Thunderbolt Hub",
    category_name: "Laptops & Tablets",
    brand: "NovaTech",
    price_inr: 6499,
    specs: {
      host_interface: "USB4 / Thunderbolt 4 (40Gbps)",
      video_outputs: ["HDMI 2.1 (8K@30Hz / 4K@120Hz)", "DisplayPort 1.4"],
      pd_passthrough_watts: 100,
      ethernet: "2.5GbE RJ45",
      card_readers: ["SD 4.0 UHS-II", "microSD"],
      chassis: "CNC Anodized Aluminum"
    },
    variants: [
      { variant_sku: "ELE-LAP-029-SLV", color: "Space Grey", extra_price: 0, in_stock: true }
    ],
    highlights: ["4K@120Hz Dual Monitor Output", "100W PD Pass-Through", "2.5G Ethernet"],
    tags: ["hub", "dock", "thunderbolt", "usb-c", "accessories"],
    rating_summary: { avg_rating: 4.8, total_reviews: 134, verified_buyers: 126 },
    recent_reviews: []
  },
  {
    _id: "spec_030",
    product_id: 30,
    sku: "ELE-AUD-030",
    product_name: "Apex Studio Condenser USB Mic",
    category_name: "Audio & Wearables",
    brand: "ApexSound",
    price_inr: 5299,
    specs: {
      capsule: "16mm Electret Condenser",
      polar_pattern: "Cardioid",
      sample_rate: "24-bit / 192 kHz",
      zero_latency_monitoring: true,
      controls: ["Tap-to-Mute LED", "Gain Knob", "Headphone Volume"]
    },
    variants: [
      { variant_sku: "ELE-AUD-030-BLK", color: "Matte Black", extra_price: 0, in_stock: true }
    ],
    highlights: ["24-bit/192kHz Broadcast Audio", "Included Shock Mount & Pop Filter"],
    tags: ["microphone", "podcast", "usb-c", "audio"],
    rating_summary: { avg_rating: 4.6, total_reviews: 88, verified_buyers: 81 },
    recent_reviews: []
  }
];

const res = shoppingDb.product_specs.insertMany(productSpecs);
print("Inserted product specification documents:", Object.keys(res.insertedIds).length);
printjson(shoppingDb.product_specs.findOne({ _id: "spec_001" }));
