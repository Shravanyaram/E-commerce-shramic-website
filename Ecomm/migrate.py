from pymongo import MongoClient
import psycopg2
from config import DATABASE_CONFIG
from datetime import datetime

conn=psycopg2.connect(**DATABASE_CONFIG)
cur=conn.cursor()

m_client=MongoClient("mongodb://localhost:27017/")
db=m_client['ecommerce_db']
m_users=db['users']

# cur.execute('select * from users')
# users=cur.fetchall()

# for user_id, azure_oid, user_name, email, user_role, created_at in users:
#     m_users.insert_one({
#         "user_id":user_id,
#         "azure_oid":azure_oid,
#         "user_name":user_name,
#         "user_role":user_role,
#         "email":email,
#         "created_at":created_at,
#         "address":{
#             "address_line1":None,
#             "address_line2":None,
#             "city":None,
#             "state":None,
#             "country":None,
#             "postal_code":None,
#             "landmark":None
#         },
    

#     })

m_users.update_many(
    {},
    {
        "$set": {
            "phone_number": None,
            "gender": None,
            "date_of_birth": None
        }
    }
)

print("hello")
