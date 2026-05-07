from pymongo import MongoClient

mongo_client = MongoClient("mongodb://localhost:27017/")
db = mongo_client["ecommerce_db"]
products = db["products"]

products.update_many(
    {},
    {
        "$set": {
            "total_reviews": 0,
            "rating_sum": 0,
            "avg_rating": 0
        }
    }
)

print("All products updated successfully.")