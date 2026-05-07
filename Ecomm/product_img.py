from pymongo import MongoClient

client=MongoClient('mongodb://localhost:27017/')
db=client["ecommerce_db"]
products=db["products"]

images={1:"https://images.unsplash.com/photo-1603302576837-37561b2e2302?w=800&h=800&fit=crop",
        2:"https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=800&h=800&fit=crop",
        8:"https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=800&h=800&fit=crop",
        10:"https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=800&h=800&fit=crop",
        14:"https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=800&h=800&fit=crop",
        15:"https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=800&h=800&fit=crop",
        17:"https://images.unsplash.com/photo-1589903308904-1010c2294adc?w=800&h=800&fit=crop",
        20:"https://images.unsplash.com/photo-1507473885765-e6ed057f782c?w=800&h=800&fit=crop",
        24:"https://images.unsplash.com/photo-1593508512255-86ab42a8e620?w=800&h=800&fit=crop"}

for p_id , link in images.items():
    products.update_one({"product_id":p_id},{"$set":{"images_link":[link]}})
print("don")