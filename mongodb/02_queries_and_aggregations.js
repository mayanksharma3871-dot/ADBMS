// ============================================================================
// CartNova: Online Shopping Management System (ADBMS Capstone Project)
// File: 02_queries_and_aggregations.js
// Purpose: Demonstrate MongoDB CRUD, nested subdocument queries, array queries,
//          full-text search, and aggregation pipelines on `product_specs`.
// ============================================================================

const shoppingDb = db.getSiblingDB("online_shopping_db");

print("=== 1. Nested Subdocument Query: Laptops with >= 16GB RAM ===");
printjson(
  shoppingDb.product_specs
    .find(
      { category_name: "Laptops & Tablets", "specs.ram_gb": { $gte: 16 } },
      { product_id: 1, product_name: 1, price_inr: 1, "specs.processor": 1, "specs.ram_gb": 1 }
    )
    .toArray()
);

print("=== 2. Array Query: Products tagged 'wireless' with avg_rating >= 4.7 ===");
printjson(
  shoppingDb.product_specs
    .find(
      { tags: "wireless", "rating_summary.avg_rating": { $gte: 4.7 } },
      { product_id: 1, product_name: 1, category_name: 1, price_inr: 1, "rating_summary.avg_rating": 1 }
    )
    .sort({ price_inr: 1 })
    .toArray()
);

print("=== 3. Category-Wise Spec & Rating Aggregation Pipeline ===");
printjson(
  shoppingDb.product_specs.aggregate([
    {
      $group: {
        _id: "$category_name",
        product_count: { $sum: 1 },
        avg_price_inr: { $avg: "$price_inr" },
        avg_rating: { $avg: "$rating_summary.avg_rating" },
        total_reviews: { $sum: "$rating_summary.total_reviews" }
      }
    },
    {
      $project: {
        _id: 0,
        category_name: "$_id",
        product_count: 1,
        avg_price_inr: { $round: ["$avg_price_inr", 2] },
        avg_rating: { $round: ["$avg_rating", 2] },
        total_reviews: 1
      }
    },
    { $sort: { total_reviews: -1 } }
  ]).toArray()
);

print("=== 4. $unwind Pipeline: Most Frequent Product Feature Tags ===");
printjson(
  shoppingDb.product_specs.aggregate([
    { $unwind: "$tags" },
    { $group: { _id: "$tags", count: { $sum: 1 }, products: { $push: "$sku" } } },
    { $sort: { count: -1, _id: 1 } },
    { $limit: 10 }
  ]).toArray()
);

print("=== 5. Atomic Update: Push Verified Customer Review & Increment Counts ===");
const updateRes = shoppingDb.product_specs.updateOne(
  { _id: "spec_005" },
  {
    $push: {
      recent_reviews: {
        reviewer: "Pooja K.",
        rating: 5,
        comment: "Multipoint switch between laptop and phone is seamless.",
        verified: true,
        date: "2026-11-28"
      }
    },
    $inc: {
      "rating_summary.total_reviews": 1,
      "rating_summary.verified_buyers": 1
    }
  }
);
printjson(updateRes);
printjson(shoppingDb.product_specs.findOne({ _id: "spec_005" }, { product_name: 1, rating_summary: 1, recent_reviews: 1 }));
