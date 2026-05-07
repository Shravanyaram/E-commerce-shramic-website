import os
from flask import Flask, session, request, redirect, jsonify, render_template
import psycopg2
from config import DATABASE_CONFIG
from pymongo import MongoClient
import redis
import json
import msal
from datetime import datetime, timedelta
from azure_config import CLIENT_ID, CLIENT_SECRET, AUTHORITY, REDIRECT_PATH, SCOPE, TENANT_ID
from neo4j import GraphDatabase
from kafka import KafkaProducer

# ── Kafka ──────────────────────────────────────────────────────────────────────
_kafka_servers = os.environ.get("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
producer = KafkaProducer(
    bootstrap_servers=_kafka_servers,
    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
)

# ── MongoDB ────────────────────────────────────────────────────────────────────
_mongo_uri = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")
mongo_client = MongoClient(_mongo_uri)
db       = mongo_client["ecommerce_db"]
products = db["products"]
reviews  = db["reviews"]
m_users  = db["users"]

# ── Neo4j ──────────────────────────────────────────────────────────────────────
_neo4j_uri  = os.environ.get("NEO4J_URI",      "bolt://localhost:7687")
_neo4j_user = os.environ.get("NEO4J_USER",     "neo4j")
_neo4j_pass = os.environ.get("NEO4J_PASSWORD", "Admin@123")
neo_driver  = GraphDatabase.driver(_neo4j_uri, auth=(_neo4j_user, _neo4j_pass))

# ── Flask ──────────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "HeLlO@123")

app.permanent_session_lifetime=timedelta(hours=1)

def get_db_conn():
    return psycopg2.connect(**DATABASE_CONFIG)

@app.route("/test")
def test_db():
    try:
        conn=get_db_conn()
        cur=conn.cursor()
        cur.execute("select 1;")
        cur.close()
        conn.close()
        return "ok"
    except Exception as e:
        return str(e)


@app.route('/login')
def login():
    session.clear()

    msal_app=msal.ConfidentialClientApplication(
        CLIENT_ID,
        authority=AUTHORITY,
        client_credential=CLIENT_SECRET
    )

    auth_url=msal_app.get_authorization_request_url(
        SCOPE,
        redirect_uri=request.url_root.strip("/")+REDIRECT_PATH
    )
    return redirect(auth_url)

@app.route(REDIRECT_PATH)
def auth_callback():

    code=request.args.get("code")

    if not code:
        return "auth failed",400
    
    msal_app=msal.ConfidentialClientApplication(
        CLIENT_ID,  
        authority=AUTHORITY,
        client_credential=CLIENT_SECRET,    
    )

    result = msal_app.acquire_token_by_authorization_code(
    code,
    scopes=SCOPE,
    redirect_uri=request.url_root.strip("/") + REDIRECT_PATH
    )

    if "id_token_claims" not in result:
        return "login failed", 400
    
    # claims=result["id_token_claims"]
    # email=(claims.get("preffered_username")or claims.get("email") or claims.get("upn"))
    # if not email:
    #     return jsonify({"error":"Email not provided"}),400
    # name=claims.get("name") 
    # azure_oid=claims.get("oid")


    access_token=result.get("access_token")
    if not access_token:
        return jsonify({"error":"No acces token"}),400
    import requests
    graph_response = requests.get(
    "https://graph.microsoft.com/v1.0/me",
    headers={"Authorization": f"Bearer {access_token}"}
    )
    user_info=graph_response.json()

    email= user_info.get("userPrincipalName")
    name=( user_info.get("displayName") or user_info.get("givenName") or "User")
    azure_oid=user_info.get("id")
    if not email:
        return jsonify({"error":"Email not provided"}),400


    user=m_users.find_one({"azure_oid":azure_oid})

    if user:
        user_id=user['user_id']
        user_role=user['user_role']
    else:
        last_user=m_users.find_one({},sort=[("user_id",-1)])
        if not last_user:
            user_id=1
        else:
            user_id=last_user['user_id']+1

        m_users.insert_one({
            "user_id":user_id,
            "azure_oid":azure_oid,
            "email":email,
            "user_name":name,
            "user_role":"user",
            "created_at":datetime.now(),
            "address":{
            "address_line1":None,
            "address_line2":None,
            "city":None,
            "state":None,
            "country":None,
            "postal_code":None,
            "landmark":None
        },
        })
        user_role="user"
    

    session["user_id"]=user_id

    session["user_id"]=user_id
    session["email"]=email
    session["name"]=name
    session["role"]=user_role
    session.permanent=True

    if user_role=="admin":
        return redirect('/admin')
    else:
        return redirect('/home')
    

@app.route('/logout')
def logout():
    session.clear()
    return redirect(f"https://login.microsoftonline.com/{TENANT_ID}/oauth2/v2.0/logout?post_logout_redirect_uri={request.url_root}")

@app.route('/admin/logout')
def admin_logout():
    session.clear()
    return redirect(f"https://login.microsoftonline.com/{TENANT_ID}/oauth2/v2.0/logout?post_logout_redirect_uri={request.url_root}")
    #return redirect('/')



def serialize_user(user):
    if "_id" in user:
        user["_id"]=str(user["_id"])
         
    for k, v in user.items():
        if isinstance(v,datetime):
            user[k]=v.isoformat()             

    return user




def get_login_user():
    user_id=session.get("user_id")
    if not user_id:
        return None
    return {
        "user_id":session.get("user_id"),
        "email":session.get("email"),
        "name":session.get("name"),
        "role":session.get("role")
    }
    


@app.route('/')
def starter():
    return render_template('index.html')

@app.route('/home')
def home():
    user = get_login_user()
    if not user:
        return redirect('/login')
    
    username=user.get('name')
    username=username.split(" ")[0]
    return render_template('home.html', username=username)





@app.route('/admin')
def admin():
    user=get_login_user()
    if not user:
        return redirect('/login')
    if user.get("role")!="admin" :
        return jsonify({"error":"Forbidden"}), 403
    username=user.get('name')
    username=username.split(" ")[0]
    return render_template('admin/admin_home.html', username=username)
   

@app.route('/admin/add-product-page')
def add_product_page():
    return render_template('admin/add_product.html')


@app.route('/admin/product/add',methods=['POST'])
def add_product():
    user=get_login_user()
    if not user:
        return jsonify({"error":"unauth"}),401
    if user.get("role")!="admin" :
        return jsonify({"error":"Forbidden"}), 403
    
    data=request.get_json()
    print("DATA:", data)
    name=data.get("name")
    price = data.get("price")
    category = data.get("category")
    stock = data.get("stock")
    description = data.get("description", "")
    attributes = data.get("attributes", {})

    if not name or not category:
        return jsonify({"error":"Name and categoris are required"})
    if not isinstance(name,str):
        return jsonify({"error": "Name must be string"}), 400
    if not isinstance(price,(int,float)):
        return jsonify({"error": "Price must be number"}), 400
    if not isinstance(stock,int):
        return jsonify({"error": "Stock must be integer"}), 400
    if not isinstance(attributes,dict):
        return jsonify({"error": "attributes must be object"}), 400
    if price<=0:
        return jsonify({"error": "Price should > 0"}), 400
    if stock<   0:
        return jsonify({"error": "stock cannot be be negative"}), 400
    
    images_link = data.get("images_link", [])
    if not isinstance(images_link, list):
        return jsonify({"error": "images_link must be list"}), 400


    last_product=products.find_one(
        sort=[("product_id",-1)]
    )
    if last_product:
        new_product=last_product['product_id']+1
    else:
        new_product=1
    product={
        "product_id":new_product,
        "name":name.strip(),
        "price": float(price),
        "category": category.strip(),
        "stock": stock,
        "description": description,
        "attributes": attributes,
        "images_link": images_link,
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": None
    }
    products.insert_one(product)
    return jsonify({"message":"product added","product_id":new_product})



@app.route('/admin/update-product-page')
def update_product_page():
    return render_template('admin/update_product.html')

@app.route('/admin/product/update/<int:product_id>',methods=['PUT'])
def update_product(product_id):
    user=get_login_user()
    if not user:
        return jsonify({"error":"unauth"}),401
    if user.get("role")!="admin" :
        return jsonify({"error":"Forbidden"}), 403
    
    data=request.get_json()
    
    product=products.find_one({"product_id":product_id})

    if not product:
        return jsonify({"error": "Product not found"}), 404
    update_fields={}

    if "name" in data:
        if not isinstance(data["name"], str) or not data["name"].strip():
            return jsonify({"error": "Invalid name"}), 400
        update_fields["name"] = data["name"].strip()
    if "price" in data:
        if not isinstance(data["price"], (int, float)) or data["price"] <= 0:
            return jsonify({"error": "Invalid price"}), 400
        update_fields["price"] = float(data["price"])
    if "stock" in data:
        if not isinstance(data["stock"], int) or data["stock"] < 0:
            return jsonify({"error": "Invalid stock"}), 400
        update_fields["stock"] = data["stock"]

    if "category" in data:
        update_fields["category"] = data["category"]

    if "description" in data:
        update_fields["description"] = data["description"]

    if "attributes" in data:
        if not isinstance(data["attributes"], dict):
            return jsonify({"error": "Attributes must be object"}), 400
        update_fields["attributes"] = data["attributes"]


    if not update_fields:
        return jsonify({"error": "No valid fields provided"}), 400
    
    update_fields["updated_at"]=datetime.utcnow()

    result =products.update_one({"product_id":product_id},{"$set":update_fields})
    if result.modified_count==0:
        return jsonify({"message": "No changes applied"}), 200

    return jsonify({"message": "Product updated successfully"})


@app.route('/admin/delete-product-page')
def delete_product_page():
    return render_template('admin/delete_product.html')


@app.route('/admin/products/delete-list', methods=['GET'])
def admin_delete_products_list():
    user=get_login_user()
    if not user:
        return jsonify({"error": "unauth"}), 401
    if user.get("role")!="admin":
        return jsonify({"error": "forbidden"}), 403

    product_list=list(
        products.find(
            {"is_active": True},
            {"_id":0}
        )
    )

    return jsonify(product_list)

@app.route("/admin/product/delete/<int:product_id>", methods=['DELETE'])
def delete_product(product_id):
    user=get_login_user()
    if not user:
        return jsonify({"error":"unauth"}),401
    if user.get("role")!="admin" :
        return jsonify({"error":"Forbidden"}), 403
    
    product=products.find_one({"product_id":product_id})

    if not product:
        return jsonify({"error":"No product found"}),404
    
    if not product.get("is_active",True):
        return jsonify({"error":"product already deleted"}),400
    
    products.update_one({"product_id":product_id},
                        {"$set":{
                            "is_active":False,
                            "updated_at":datetime.utcnow()
                        }})
    
    return jsonify({"message":"Prodyct delete success"})


@app.route('/admin/mark-delivered/<int:order_id>', methods=['POST'])
def mark_order_delivered(order_id):
    user=get_login_user()
    if not user:
        return jsonify({"error":"unauth"}),401
    if user.get("role")!="admin" :
        return jsonify({"error":"Forbidden"}), 403
    
    conn=get_db_conn()
    cur=conn.cursor()

    try:
        cur.execute("select user_id, status from orders where order_id=%s",(order_id,))
        order=cur.fetchone()

        if not order:
            return jsonify({"error":"order not found"}),404
        
        user_id, status=order

        if status!='placed':
            return jsonify({"error":"order is not placed"}),400
        
        cur.execute("update orders set status='delivered' where order_id=%s",(order_id,))

        cur.execute("select product_id from order_items where order_id=%s and item_status='active'",(order_id,))
        items=cur.fetchall()

        conn.commit()
    except Exception as e:
        conn.rollback()
        return jsonify({"error":str(e)}),400
    finally:
        cur.close()
        conn.close()
    print("items:", items)
    print("type of items:", type(items))
    print("first row:", items[0] if items else None)

    for row in items:
        print("row:", row, "type:", type(row))
        product_id=row[0]
        product=products.find_one({"product_id":product_id, "is_active":True},{"_id":0})
        if product and isinstance(product, dict):
            product_name=product["name"]
            neo_graph_update(user_id, product_id, product_name)
    return jsonify({"message":"order marked, graph update don"})






@app.route('/profile-page')
def profile_page():
    user_id = session.get("user_id")

    if not user_id:
        return redirect('/login')

    db_user = m_users.find_one({"user_id": user_id})

    if not db_user:
        return "User not found", 404

    dob = db_user.get("date_of_birth")

    if isinstance(dob, datetime):
        dob = dob.strftime("%Y-%m-%d")

    return render_template(
        "profile.html",
        user_name=db_user.get("user_name"),
        email=db_user.get("email"),
        phone_number=db_user.get("phone_number"),
        gender=db_user.get("gender"),
        date_of_birth=dob,
        address=db_user.get("address") or {}
    )



@app.route('/update-profile-page')
def update_profile_page():
    user=get_login_user()
    if not user:
        return redirect('/login')
    user_id=user.get("user_id")

    user_data=m_users.find_one({"user_id":user_id},{"_id":0})

    if not user_data:
        return redirect('/login')
    
    return render_template("update_profile.html",user_name=user_data.get("user_name"), email=user_data.get("email"), phone_number=user_data.get('phone_number'), gender=user_data.get("gender"), date_of_birth=user_data.get("date_of_birth"),address=user_data.get("address",{}))



@app.route('/update-profile', methods=['POST'])
def update_profile():
    user=get_login_user()
    if not user:
        return redirect('/login')
    data=request.json
    user_id=user.get("user_id")

    update_profile={
        "user_name":data.get("user_name"),
        "email":data.get("email"),
        "phone_number":data.get("phone_number"),
        "gender":data.get("gender"),
        "date_of_birth":data.get("date_of_birth"),
        "address":{
            "address_line1":data.get("address_line1"),
            "address_line2":data.get("address_line2"),
            "city":data.get('city'),
            "state":data.get('state'),
            "country":data.get("country"),
            "postal_code":data.get("postal_code"),
            "landmark":data.get("landmark")
        }
    }

    m_users.update_one({"user_id":user_id},{"$set":update_profile})

    if user.get("name")!=data.get("user_name"):
        session["name"]=data.get("user_name")
    return jsonify({"message":"profile updated"})

       



@app.route('/recommend/home', methods=['GET'])
def recommend_home():
    user_id = session.get("user_id")

    if not user_id:
        return redirect('/login')
    
    query="""match (u:User{user_id:$user_id})-[:PURCHASED]->(p)<-[:PURCHASED]-(other:User)
             match (other)-[r:PURCHASED]->(rec:Product)
             where not (u)-[:PURCHASED]->(rec)
             return rec.product_id as product_id,   sum(r.times) as score
             order by score desc
             limit 10
        """
    
    with neo_driver.session() as neo_session:
        result=neo_session.run(query, user_id=user_id)
        recommend_ids=[record["product_id"] for record in result]

    if not recommend_ids:
        return jsonify([])
    
    recommended_products=list(products.find( {"product_id":{"$in":recommend_ids}, "is_active":True},{"_id":0}))
    product_map={p["product_id"]: p for p in recommended_products}
    ordered_products=[product_map[pid] for pid in recommend_ids if pid in product_map]

    return jsonify(ordered_products)



@app.route('/recommend/product/<int:product_id>', methods=['GET'])
def recommend_product(product_id):

    query="""match(p:Product{product_id:$product_id})<-[:PURCHASED]-(u:User)
             match(u)-[r:PURCHASED]->(rec:Product)
             where rec.product_id<>$product_id
             return rec.product_id as product_id, sum(r.times) as score
             order by score desc limit 8
        """
    with neo_driver.session() as neo_session:
        result=neo_session.run(query, product_id=product_id)
        recommen_ids=[record["product_id"] for record in result]

    if not recommen_ids:
        current_product=products.find_one({"product_id":product_id})

        similar_products=list(products.find({"category":current_product["category"],"product_id":{"$ne":product_id}},{"_id":0}).limit(4))
        return jsonify(similar_products)
    
    recommend_products=list(products.find({"product_id":{"$in":recommen_ids},"is_active":True},{"_id":0}))

    product_map={p["product_id"]:p for p in recommend_products}
    ordered_products=[product_map[p_id] for p_id in recommen_ids if p_id in product_map ]

    return jsonify(ordered_products)



def neo_graph_update(user_id, product_id, product_name):
    query="""merge (u:User{user_id:$user_id})
            merge (p:Product{product_id:$product_id})
            on create set p.name=$product_name
            on match set p.name=$product_name
            merge (u)-[r:PURCHASED]->(p)
            on create set r.times=1
            on match set r.times=r.times+1
    """
    with neo_driver.session() as neo_session:
        neo_session.run(query, user_id=user_id, product_id=product_id, product_name=product_name)









@app.route('/products',methods=['GET'])
def list_products():
    if 'user_id' not in session:
        return jsonify({"error":"unauthorized"}), 401
    
    page=request.args.get("page",default=1, type=int)
    limit=request.args.get("limit",default=24,type=int)
    skip=(page-1)*limit

    search=request.args.get("search")
    filter_query={"is_active":True}
    if search:
        filter_query["$text"]={"$search":search}

    if search:
        cursor=products.find(filter_query, {"_id":0, "score":{"$meta":"textScore"}}).sort([("score",{"$meta":"textScore"})])
    else:
        cursor=products.find(filter_query,{"_id":0})
   

    total_products=products.count_documents(filter_query)

    product_list=list(cursor.skip(skip).limit(limit))

    # product_list=list(products.find(
    #     {"is_active":True},
    #     {"_id":0}
    # ))


    return jsonify({
        "page":page,
        "limit":limit,
        "total_products":total_products,
        "total_pages":(total_products+limit-1)//limit,
        "products":product_list
    })

@app.route('/product-page/<int:product_id>')
def product_page(product_id):
    if "user_id" not in session:
        return redirect('/login')
    return render_template('product.html', product_id=product_id)

@app.route('/product/<int:product_id>')
def get_product(product_id):
    if "user_id" not in session:
        return "unauth", 401
    product=products.find_one(
        {"product_id":product_id,"is_active":True},
        {"_id":0}
    )
    return jsonify(product)





@app.route('/review/verify/<int:product_id>',methods=['GET'])
def verify_review(product_id):
    if 'user_id' not in session:
        return jsonify({"error":"unauth"}),401
    
    user_id=session['user_id']

    conn=get_db_conn()
    cur=conn.cursor()

    try:
        cur.execute("select 1 from orders o join order_items oi on o.order_id=oi.order_id where o.user_id=%s and oi.product_id=%s and o.status='delivered' and oi.item_status<>'cancelled' limit 1", (user_id,product_id))
        purchased=cur.fetchone()
    finally:
        cur.close()
        conn.close()
    
    exist=reviews.find_one({"product_id":product_id,"user_id":user_id})

    if exist:
        return jsonify({"eligible":False, "message":"already reviewed product"})
    
    if not purchased:
        return jsonify({"eligible":False, "message":"you have to purchase oder brefore reviewing it"})
    
    return jsonify({"eligible":True, "message":"you can review product"})

@app.route("/review/<int:product_id>",methods=['POST'])
def add_review(product_id):
    if "user_id" not in session:
        return jsonify({"error":"unauth"}),401
    user_id=session["user_id"]
    data=request.get_json()

    rating=data.get("rating")
    comment=data.get("comment","").strip()

    if not rating or not (1<=int(rating)<=5):
        return jsonify({"error":"rating should be between 1 and 5"}),400
    
    rating=int(rating)

    conn=get_db_conn()
    cur=conn.cursor()

    try:
        cur.execute("select 1 from  orders o join order_items oi on oi.order_id=o.order_id where o.user_id=%s and oi.product_id=%s and o.status='delivered' and oi.item_status<>'cancelled' limit 1",(user_id, product_id))
        if not cur.fetchone():
            return jsonify({"error":"you must buy order befor review it"}),403
    finally:
        cur.close()
        conn.close()

    if reviews.find_one({"product_id":product_id,"user_id":user_id}):
        return jsonify({"error":"you already reviewed"}),403
    
    last=reviews.find_one(sort=[("review_id",-1)])
    new_review_id=1 if not last else last["review_id"]+1
    
    reviews.insert_one({
        "review_id":new_review_id,
        "product_id":product_id,
        "user_id":user_id,
        "rating":rating,
        "comment":comment,
        "created_at":datetime.utcnow(),
        "verified":True
    })

    products.update_one({"product_id":product_id},{'$inc':{"rating_sum":rating, "total_reviews":1}})

    product=products.find_one({"product_id":product_id})
    avg=round(product['rating_sum']/product['total_reviews'],2)

    products.update_one({"product_id":product_id}, {'$set':{"avg_rating":avg}})

    return jsonify({"message":"review added"})        



    

@app.route('/cart/add', methods=["POST"])
def add_to_cart():
    if "user_id" not in session:
        return 'unauth', 401
    data = request.get_json()

    user_id=session['user_id']
    product_id = int(data.get("product_id"))
    quantity = int(data.get("quantity", 1))
    product=products.find_one({"product_id":product_id, "is_active":True})
    if not product:
        return "product not found", 404
    price=float(product['price'])
    
    conn=get_db_conn()
    cur=conn.cursor()
    cur.execute("call add_to_cart(%s,%s,%s,%s)",(user_id,product_id,quantity, price))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"message":"item added to cart"})


@app.route('/cart-page')
def cart_page():
    if "user_id" not in session:
        return redirect('/login')
    return render_template('cart.html')


@app.route('/cart', methods=['GET'])
def view_cart():
    if 'user_id' not in session:
        return "unauth", 401
    user_id=session['user_id']

    conn=get_db_conn()
    cur=conn.cursor()
    cur.execute('Select * from view_cart(%s)',(user_id,))
    cart_items=cur.fetchall()

    cur.close()
    conn.close()

    result=[]
    total_amount=0

    for product_id, quantity in cart_items:
        product=products.find_one({"product_id":product_id,"is_active":True},{"_id":0})
        if product:
            sub_tot=product["price"]*quantity
            total_amount+=sub_tot

            result.append({
                "product_id":product_id,
                "name":product["name"],
                "image_link":product.get('images_link',[]),
                "price":product["price"],
                "quantity":quantity,
                "sub_total":sub_tot

            })
    return jsonify({
        "items":result,
        "Total_amount":total_amount
    })
    

@app.route('/cart/remove/<int:product_id>', methods=['DELETE'])
def remove_from_cart(product_id):
    if 'user_id' not in session:
        return 'unauth', 401
    user_id=session['user_id']
    conn=get_db_conn()
    cur=conn.cursor()
    cur.execute('call remove_from_cart(%s,%s)',(user_id,product_id))
    
    conn.commit()
    cur.close()
    conn.close()
    return jsonify("Removed from the cart")
    



@app.route('/checkout-page')
def checkout_page():
    if "user_id" not in session:
        return redirect('/login')
    return render_template('checkout.html')

@app.route('/checkout',methods=['GET'])
def checkout_preview():
    if 'user_id' not in session:
        return "unauth",401
    user_id=session['user_id']

    conn=get_db_conn()
    cur=conn.cursor()

    cur.execute('select * from view_cart(%s)',(user_id,))

    cart_items=cur.fetchall()

    result=[]
    total_amount=0

    for product_id, quantity in cart_items:
        product=products.find_one({"product_id":product_id, "is_active":True},{"_id":0})

        if product:
            subtotal=product['price']*quantity
            total_amount+=subtotal

            result.append({
                "product_id":product_id,
                "name":product['name'],
                "price":product['price'],
                "quantity":quantity,
                "subtotal":subtotal
            })
    return jsonify({
        "items":result,
        "total_amount":total_amount
    })






##001
# @app.route('/place-order',methods=['post'])
# def place_order():
#     if 'user_id' not in session:
#         return "unauth", 401
    
#     user_id=session['user_id']
#     data=request.get_json(silent=True) or {}
#     shipping_address=data.get("shipping_address")
#     print(shipping_address)
#     if not shipping_address:
#         return jsonify("Error: adrres in not there"),400
    
#     conn=get_db_conn()
#     cur=conn.cursor()
#     deduct_items=[]
#     try:
        
#         # cur.execute("select product_id, quantity, price from order_items where order_id=%s",(order_id,))
#         cur.execute("select * from view_cart(%s)",(user_id,))
#         cart_items=cur.fetchall()


#         if not cart_items:
#             return jsonify({"error":"cart is empty"}),400
#         # print(cart_items)
        
        
#         for product_id, quantity in cart_items:
#             # print("product_id:", product_id)
#             # print("quantity:", quantity)

#             product=products.find_one({"product_id":product_id})

#             # print("product_id:", product_id)
#             # print("quantity:", quantity)

#             if not isinstance(product,dict):
#                 return jsonify({"error":f"invalid for {product_id}"}),400
            
#             if not product:
#                 return jsonify({"error":f"product {product_id} not found"}),400
            
#             if product["stock"]<quantity:
#                 return jsonify({"error":f"insufficient stock for {product['name']}"}),400
            
#             result=products.update_one({"product_id":int(product_id),"stock":{"$gte":quantity}},{"$inc":{"stock":-quantity}})
            
#             if result.modified_count==0:
#                 for p_id, qty in deduct_items:
#                     products.update_one({"product_id":int(p_id)},{"$inc":{"stock":qty}})
#                 return jsonify({"error":f"product deducted for {product_id}"}),400
#             deduct_items.append((product_id,quantity))

#         cur.execute("call place_order(%s,%s)",(user_id, json.dumps(shipping_address)))

#         conn.commit()
#         return jsonify({"message":"order placed success"}),200



#     except Exception as e:
#         conn.rollback()
#         for product_id, quantity in deduct_items:
#             products.update_one({"product_id":int(product_id)},{"$inc":{"stock":quantity}})

#         return jsonify({"error":str(e)}),400
#     finally:
#         cur.close()
#         conn.close()
    
#002
@app.route('/place-order',methods=['post'])
def place_order():
    if 'user_id' not in session:
        return "unauth", 401
    
    user_id=session['user_id']
    data=request.get_json(silent=True) or {}
    shipping_address=data.get("shipping_address")
    print(shipping_address)

    if not shipping_address:
        return jsonify("Error: adrres in not there"),400
    
    conn=get_db_conn()
    cur=conn.cursor()
    deduct_items=[]

    try:
        cur.execute("select * from view_cart(%s)",(user_id,))
        cart_items=cur.fetchall()

        if not cart_items:
            return jsonify({"error":"cart is empty"}),400
        
        for product_id, quantity in cart_items:

            product=products.find_one({"product_id":product_id})

            if not isinstance(product,dict):
                return jsonify({"error":f"invalid for {product_id}"}),400
            
            if not product:
                return jsonify({"error":f"product {product_id} not found"}),400
            
            if product["stock"]<quantity:
                return jsonify({"error":f"insufficient stock for {product['name']}"}),400
            
            result=products.update_one(
                {"product_id":int(product_id),"stock":{"$gte":quantity}},
                {"$inc":{"stock":-quantity}}
            )
            
            if result.modified_count==0:
                for p_id, qty in deduct_items:
                    products.update_one({"product_id":int(p_id)},{"$inc":{"stock":qty}})
                return jsonify({"error":f"product deducted for {product_id}"}),400

            deduct_items.append((product_id,quantity))

        # 🔹 Call procedure
        cur.execute("call place_order(%s,%s)",(user_id, json.dumps(shipping_address)))

        conn.commit()   

        cur.close()      

        cur = conn.cursor()

        cur.execute("""
            SELECT order_id, user_id, status, shipping_address, ordered_at
            FROM orders
            WHERE user_id=%s
            ORDER BY order_id DESC
            LIMIT 1
        """, (user_id,))

        order = cur.fetchone()

        if order:
            try:
                event = {
                    "order_id": order[0],
                    "user_id": order[1],
                    "status": order[2],
                    "shipping_address": order[3],
                    "ordered_at": str(order[4])
                }

                producer.send('orders-topic', value=event)
                producer.flush()

                print("Kafka Event Sent:", event)

            except Exception as kafka_error:
                print("⚠️ Kafka Error:", kafka_error)

        return jsonify({"message":"order placed success"}),200

    except Exception as e:
        conn.rollback()

        for product_id, quantity in deduct_items:
            products.update_one({"product_id":int(product_id)},{"$inc":{"stock":quantity}})

        return jsonify({"error":str(e)}),400

    finally:
        try:
            cur.close()
        except:
            pass
        conn.close()

@app.route('/orders-page')
def orders_page():
    if "user_id" not in session:
        return redirect('/login')
    return render_template('orders.html')

@app.route('/orders', methods=["GET"])
def get_orders():
    if 'user_id' not in session:
        return jsonify({"error":"unauth"}),401
    
    user_id=session["user_id"]

    conn=get_db_conn()
    cur=conn.cursor()

    try:
        cur.execute("select * from get_user_orders(%s)",(user_id,))
        orders=cur.fetchall()

        result=[]

        for order_id, status, ordered_at in orders:
             
            cur.execute("select * from get_order_items(%s)",(order_id,))
            items=cur.fetchall()
            total_amount=0
            items_list=[]

            for product_id, quantity, price in items:
                product=products.find_one({"product_id":product_id})
                product_name=product['name']
                items_list.append({"product_name":product_name,
                                   "product_id":product_id,
                                   "quantity":quantity,
                                   "price":float(price)
                                   })
                total_amount+=(float(price)*quantity)
                
            result.append({"order_id":order_id,
                           "total_amount":total_amount,
                           "status":status,
                           "ordered_at":ordered_at,
                           "items_list":items_list
                           })

    except Exception as e:
        return  jsonify({"error":str(e)}),400

    finally:
        cur.close()
        conn.close()
    return jsonify(result)


@app.route('/cancel-order/<int:order_id>/<int:product_id>', methods=['POST'])
def cancel_order(order_id, product_id):
    if "user_id" not in session:
        return jsonify({"error":"unauth"}),401
    
    user_id=session["user_id"]

    conn=get_db_conn()
    cur=conn.cursor()

    try:
        cur.execute('select  quantity from order_items where order_id=%s and product_id=%s',(order_id, product_id))

        row=cur.fetchone()
        if not row:
            return jsonify({"error":"item not found"}),404
        qty=row[0]

        cur.execute("call cancel_order(%s,%s,%s)",(user_id,order_id, product_id))
        conn.commit()

        
        products.update_one({"product_id":product_id},{"$inc":{"stock":qty}})


    except Exception as e:
        conn.rollback()
        return jsonify({"error":str(e)}),400
    
    finally:
        cur.close()
        conn.close()
    return jsonify({"message":"Order cancelled"})


@app.route('/admin/orders', methods=['GET'])
def admin_list_orders():
    user=get_login_user()
    if not user:
        return jsonify({"error": "unauth"}), 401
    if user.get("role")!="admin":
        return jsonify({"error": "forbidden"}), 403

    conn=get_db_conn()
    cur=conn.cursor()

    try:
        cur.execute("select order_id, user_id, status, ordered_at from orders where status<>'cart' order by ordered_at desc")
        rows=cur.fetchall()

        result=[]
        for order_id, user_id, status, ordered_at in rows:
            result.append({
                "order_id":order_id,
                "user_id":user_id,
                "status":status,
                "ordered_at":ordered_at
            })

    finally:
        cur.close()
        conn.close()

    return jsonify(result)


@app.route('/admin/orders-page')
def admin_orders_page():
    user=get_login_user()
    if not user:
        return redirect('/login')
    if user.get("role")!="admin":
        return jsonify({"error": "forbidden"}), 403

    return render_template('admin/admin_orders.html')

if __name__=="__main__":
    app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)