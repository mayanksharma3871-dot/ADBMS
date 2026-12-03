// ============================================================================
// CartNova: Online Shopping Management System (ADBMS Capstone Project)
// File: 03_indexes_and_benchmark.js
// Purpose: Create compound, multikey, sparse nested, and full-text indexes on
//          `online_shopping_db.product_specs` and run explain() verification.
// ============================================================================

const shoppingDb = db.getSiblingDB("online_shopping_db");

print("=== Dropping Existing Secondary Indexes ===");
shoppingDb.product_specs.dropIndexes();

print("=== Creating Production Indexes for Product Search ===");
shoppingDb.product_specs.createIndex(
  { category_name: 1, brand: 1, price_inr: 1 },
  { name: "idx_specs_cat_brand_price" }
);

shoppingDb.product_specs.createIndex(
  { tags: 1, "rating_summary.avg_rating": -1 },
  { name: "idx_specs_tags_rating" }
);

shoppingDb.product_specs.createIndex(
  { category_name: 1, "specs.ram_gb": 1 },
  { name: "idx_specs_cat_ram", sparse: true }
);

shoppingDb.product_specs.createIndex(
  { product_name: "text", highlights: "text", tags: "text" },
  { name: "ft_specs_search", weights: { product_name: 10, tags: 5, highlights: 3 } }
);

print("=== Active Indexes ===");
printjson(shoppingDb.product_specs.getIndexes());

print("=== Text Search Sample: 'wireless bluetooth' ===");
printjson(
  shoppingDb.product_specs
    .find(
      { $text: { $search: "wireless bluetooth" } },
      { score: { $meta: "textScore" }, product_id: 1, product_name: 1, price_inr: 1 }
    )
    .sort({ score: { $meta: "textScore" } })
    .toArray()
);

print("=== Explain Plan Check (Compound Index Scan) ===");
const exp = shoppingDb.product_specs
  .find({ category_name: "Audio & Wearables", brand: "ApexSound", price_inr: { $lte: 20000 } })
  .explain("executionStats");
print("Winning Stage:", exp.queryPlanner.winningPlan.inputStage?.stage || exp.queryPlanner.winningPlan.stage);
print("Index Used:", exp.queryPlanner.winningPlan.inputStage?.indexName || "N/A");
print("Docs Examined:", exp.executionStats.totalDocsExamined, "Keys Examined:", exp.executionStats.totalKeysExamined);
