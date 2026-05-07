import psycopg2
from pymongo import MongoClient
from neo4j import GraphDatabase
from config import DATABASE_CONFIG

pg_conn=psycopg2.connect(**DATABASE_CONFIG)
pg_cur=pg_conn.cursor()

mongo_client=MongoClient("mongodb://localhost:27017/")
products_col=mongo_client['ecommerce_db']['products']

driver=GraphDatabase.driver(
    "bolt://localhost:7687", 
    auth=("neo4j","Admin@123")
    )

def create_user(tx, user_id, ):
    tx.run("merge (u:User {user_id:$user_id}) ",  user_id=user_id)

def create_product(tx, product_id, name):

    tx.run("merge (p:Product {product_id:$product_id}) set p.name=$name", product_id=product_id, name=name)

def create_purchase(tx, user_id, product_id, times):
    tx.run("""match(u:User{user_id:$user_id})
              match(p:Product{product_id:$product_id})
              merge(u)-[r:PURCHASED]->(p)
              set r.times=$times
           """, user_id=user_id, product_id=product_id, times=times)

pg_cur.execute("select distinct user_id from orders where status='delivered'")

users=pg_cur.fetchall()

with driver.session() as session:
    for (user_id,) in users:
        session.execute_write(create_user,user_id)

print("users inserted")

products=products_col.find({},{"_id":0})

with driver.session() as session:
    for product in products:
        session.execute_write(create_product, product['product_id'], product['name'])

print("product added")

pg_cur.execute("select o.user_id, oi.product_id, count(*) as pruchase_count from orders o join order_items oi on o.order_id=oi.order_id where o.status='delivered' and oi.item_status='active' group by o.user_id, oi.product_id")
purchases=pg_cur.fetchall()

with driver.session() as session:
    for user_id, product_id , times in purchases:
        session.execute_write(create_purchase, user_id, product_id, times)
print("relation created")

pg_cur.close()
pg_conn.close()
driver.close()