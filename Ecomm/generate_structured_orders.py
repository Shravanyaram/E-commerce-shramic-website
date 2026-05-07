import psycopg2
from config import DATABASE_CONFIG
import random
import json

conn = psycopg2.connect(**DATABASE_CONFIG)
cur = conn.cursor()


users = []
for i in range(10):
    email = f"user{i}@demo.com"
    name = f"User{i}"

    cur.execute("""
        INSERT INTO users (azure_oid, user_name, email)
        VALUES (%s, %s, %s)
        RETURNING user_id
    """, (email, name, email))

    users.append(cur.fetchone()[0])

conn.commit()



gaming_bundle = [1, 11, 12, 22, 15]        
office_bundle = [2, 4, 13, 14]            
mobile_bundle = [6, 9, 16, 8]             
audio_bundle = [15, 17, 18]                
home_bundle = [19, 20, 21]                 
bundles = [gaming_bundle, office_bundle, mobile_bundle, audio_bundle, home_bundle]



for _ in range(50):
    user_id = random.choice(users)
    selected_bundle = random.choice(bundles)

    cur.execute("""
        INSERT INTO orders (user_id, total_amount, shipping_address)
        VALUES (%s, %s, %s)
        RETURNING order_id
    """, (user_id, 0, json.dumps({"city":"Bangalore","state":"KA"})))

    order_id = cur.fetchone()[0]

    total = 0

    for product_id in selected_bundle:
        quantity = random.randint(1, 2)
        price = random.randint(3000, 100000)
        total += price * quantity

        cur.execute("""
            INSERT INTO order_items (order_id, product_id, price, quantity)
            VALUES (%s, %s, %s, %s)
        """, (order_id, product_id, price, quantity))

    cur.execute("""
        UPDATE orders SET total_amount = %s WHERE order_id = %s
    """, (total, order_id))

conn.commit()
cur.close()
conn.close()

print("Structured intelligent dummy orders created successfully.")