# 🛒 Ecomm — Full-Stack E-Commerce Application

A multi-database e-commerce platform built with **Flask**, featuring product catalogues, cart management, order tracking, a Neo4j-powered recommendation engine, Kafka event streaming, and Azure Active Directory authentication.

---

## 📁 Project Structure

```
.
├── Ecomm/                        # Flask application
│   ├── app.py                    # Main application & all routes
│   ├── config.py                 # PostgreSQL connection config
│   ├── azure_config.py           # Azure AD / MSAL config
│   ├── build_graph.py            # Neo4j graph population script
│   ├── migrate.py                # Data migration utility
│   ├── generate_structured_orders.py
│   ├── product_img.py
│   ├── redis_check.py
│   ├── static/
│   │   ├── css/style.css
│   │   └── js/                   # Frontend JS (cart, checkout, orders, etc.)
│   └── templates/                # Jinja2 HTML templates
│       ├── index.html
│       ├── home.html
│       ├── product.html
│       ├── cart.html
│       ├── checkout.html
│       ├── orders.html
│       ├── profile.html
│       ├── update_profile.html
│       └── admin/
│           ├── admin_home.html
│           ├── admin_orders.html
│           ├── add_product.html
│           ├── update_product.html
│           └── delete_product.html
├── DB_Setup/                     # PostgreSQL schema & stored procedures
│   ├── orders.sql
│   ├── order_items.sql
│   ├── cart.sql
│   └── kafka_consumer.sql
├── Dockerfile                    # Multi-stage Docker build for Flask app
├── docker-compose.yml            # Full stack orchestration
├── requirements.txt              # Python dependencies
└── .env.example                  # Environment variable template
```

---

## 🧰 Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11, Flask |
| Relational DB | PostgreSQL 16 (orders, cart, order items) |
| Document DB | MongoDB 7 (products, reviews, users) |
| Graph DB | Neo4j 5 (product recommendations) |
| Cache / Session | Redis 7 |
| Event Streaming | Apache Kafka 3 (Confluent) |
| Auth | Azure Active Directory (MSAL / OAuth2) |
| Containerisation | Docker, Docker Compose |

---

## ⚡ Quick Start

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and Docker Compose installed
- An Azure App Registration (for login — see [Azure AD Setup](#-azure-ad-setup))

### 1. Clone and configure

```bash
git clone <your-repo-url>
cd <repo-root>

cp .env.example .env
# Open .env and fill in your secrets (see Environment Variables section)
```

### 2. Build and run

```bash
docker compose up --build -d
```

### 3. Verify everything is running

```bash
docker compose ps          # all services should be "Up"
curl http://localhost:5000/test   # should return "ok"
```

### 4. Open the app

```
http://localhost:5000
```

---

## 🌍 Environment Variables

Copy `.env.example` to `.env` and fill in the values before running.

| Variable | Description | Default |
|---|---|---|
| `POSTGRES_PASSWORD` | PostgreSQL root password | `changeme` |
| `NEO4J_PASSWORD` | Neo4j password | `Admin@123` |
| `AZURE_CLIENT_ID` | Azure App Registration client ID | _(required)_ |
| `AZURE_CLIENT_SECRET` | Azure App Registration client secret | _(required)_ |
| `AZURE_TENANT_ID` | Azure AD tenant ID | _(required)_ |
| `FLASK_SECRET_KEY` | Flask session signing key | `HeLlO@123` |
| `KAFKA_BOOTSTRAP_SERVERS` | Kafka broker address | `kafka:9092` |
| `MONGO_URI` | MongoDB connection URI | `mongodb://mongo:27017/` |
| `NEO4J_URI` | Neo4j bolt URI | `bolt://neo4j:7687` |

> **Security note:** Never commit `.env` to version control. It is already in `.gitignore` by convention.

---

## 🔵 Azure AD Setup

1. Go to [Azure Portal](https://portal.azure.com) → **Azure Active Directory** → **App Registrations** → **New Registration**
2. Set the Redirect URI to:
   ```
   http://localhost:5000/auth/callback
   ```
3. Under **Certificates & Secrets**, create a new client secret and copy the value.
4. Copy the **Application (client) ID** and **Directory (tenant) ID** from the Overview page.
5. Add these three values to your `.env` file.

---

## 🗄️ Database Overview

### PostgreSQL — Relational data

Stores transactional data. SQL scripts in `DB_Setup/` are automatically executed on first container startup.

| Table / Object | Purpose |
|---|---|
| `orders` | Order records with status (`cart` → `placed` → `delivered` / `cancelled`) |
| `order_items` | Line items per order with individual item status |
| `place_order()` | Stored procedure — converts cart to a placed order |
| `cancel_order()` | Stored procedure — cancels one item, updates order status |
| `add_to_cart()` | Stored procedure — adds/updates item in cart |
| `view_cart()` | Function — returns cart items for a user |
| `get_user_orders()` | Function — returns all non-cart orders for a user |
| `get_order_items()` | Function — returns line items for a given order |

### MongoDB — Document data

Stores flexible/schema-less data.

| Collection | Purpose |
|---|---|
| `products` | Product catalogue (name, price, stock, category, attributes, images, ratings) |
| `reviews` | Product reviews with verified purchase flag |
| `users` | User profiles synced from Azure AD |

### Neo4j — Graph data

Stores `User → PURCHASED → Product` relationships used for collaborative-filtering recommendations.

### Redis

Used for Flask session storage and caching.

### Kafka

Order events are published to the `orders-topic` topic when an order is placed. The `DB_Setup/kafka_consumer.sql` file contains supporting schema for a downstream consumer.

---

## 🔌 API Routes

### Auth
| Method | Route | Description |
|---|---|---|
| GET | `/login` | Redirects to Azure AD login |
| GET | `/auth/callback` | OAuth2 callback, creates session |
| GET | `/logout` | Clears session, redirects to Azure logout |

### Pages (HTML)
| Method | Route | Description |
|---|---|---|
| GET | `/` | Landing page |
| GET | `/home` | User home with recommendations |
| GET | `/product-page/<id>` | Product detail page |
| GET | `/cart-page` | Cart page |
| GET | `/checkout-page` | Checkout page |
| GET | `/orders-page` | Order history page |
| GET | `/profile-page` | User profile page |
| GET | `/update-profile-page` | Edit profile page |

### Products API
| Method | Route | Description |
|---|---|---|
| GET | `/products` | List products (supports `?search=` and `?page=` / `?limit=`) |
| GET | `/product/<id>` | Get single product |

### Cart API
| Method | Route | Description |
|---|---|---|
| POST | `/cart/add` | Add item to cart |
| GET | `/cart` | View cart with totals |
| DELETE | `/cart/remove/<product_id>` | Remove item from cart |

### Orders API
| Method | Route | Description |
|---|---|---|
| GET | `/checkout` | Preview cart before placing order |
| POST | `/place-order` | Place order (requires `shipping_address` in body) |
| GET | `/orders` | Get all orders for logged-in user |
| POST | `/cancel-order/<order_id>/<product_id>` | Cancel an order item |

### Reviews API
| Method | Route | Description |
|---|---|---|
| GET | `/review/verify/<product_id>` | Check if user can review a product |
| POST | `/review/<product_id>` | Submit a review (verified purchase required) |

### Recommendations API
| Method | Route | Description |
|---|---|---|
| GET | `/recommend/home` | Personalised recommendations for logged-in user |
| GET | `/recommend/product/<id>` | Similar products for a given product |

### Profile API
| Method | Route | Description |
|---|---|---|
| POST | `/update-profile` | Update user profile details |

### Admin API
| Method | Route | Description |
|---|---|---|
| GET | `/admin` | Admin dashboard |
| GET | `/admin/orders-page` | Admin orders view |
| GET | `/admin/orders` | List all placed orders |
| POST | `/admin/mark-delivered/<order_id>` | Mark order as delivered, update Neo4j graph |
| GET | `/admin/add-product-page` | Add product page |
| POST | `/admin/product/add` | Create a new product |
| GET | `/admin/update-product-page` | Update product page |
| PUT | `/admin/product/update/<id>` | Update product fields |
| GET | `/admin/delete-product-page` | Delete product page |
| GET | `/admin/products/delete-list` | List active products |
| DELETE | `/admin/product/delete/<id>` | Soft-delete a product |

---

## 🐳 Docker Services

| Service | Image | Port(s) | Purpose |
|---|---|---|---|
| `app` | local build | `5000` | Flask application |
| `postgres` | postgres:16-alpine | `5432` | Relational data |
| `mongo` | mongo:7 | `27017` | Product & user data |
| `redis` | redis:7-alpine | `6379` | Session / cache |
| `neo4j` | neo4j:5 | `7474`, `7687` | Recommendation graph |
| `zookeeper` | cp-zookeeper:7.6.0 | — | Kafka dependency |
| `kafka` | cp-kafka:7.6.0 | `9092` | Order event streaming |

### Useful commands

```bash
# View logs for a specific service
docker compose logs -f app

# Restart only the Flask app (after code changes)
docker compose up --build -d app

# Open a psql shell
docker compose exec postgres psql -U postgres -d ecommerce_database

# Open a mongo shell
docker compose exec mongo mongosh

# Open Neo4j browser
open http://localhost:7474

# Stop everything
docker compose down

# Stop and delete all data volumes
docker compose down -v
```

---

## 👤 User Roles

| Role | Access |
|---|---|
| `user` | Browse products, manage cart, place/cancel orders, write reviews, view recommendations |
| `admin` | All user access + add/update/delete products, view all orders, mark orders as delivered |

Role is assigned during first login and stored in MongoDB. To make a user an admin, update their document in the `users` collection:

```javascript
// In mongosh
db.users.updateOne({ email: "admin@example.com" }, { $set: { user_role: "admin" } })
```

---

## 📦 Python Dependencies

```
flask>=3.0.0
psycopg2-binary>=2.9.9
pymongo>=4.6.1
redis>=5.0.1
msal>=1.26.0
neo4j>=5.17.0
kafka-python>=2.0.2
requests>=2.31.0
```

Install locally (without Docker):

```bash
pip install -r requirements.txt
```

---

## 🛠️ Local Development (without Docker)

If you want to run just the Flask app locally while services run in Docker:

```bash
# Start only the infrastructure services
docker compose up -d postgres mongo redis neo4j kafka zookeeper

# Export env vars
export DB_HOST=localhost
export DB_PASSWORD=changeme
export MONGO_URI=mongodb://localhost:27017/
export NEO4J_URI=bolt://localhost:7687
export NEO4J_PASSWORD=Admin@123
export KAFKA_BOOTSTRAP_SERVERS=localhost:9092
export AZURE_CLIENT_ID=your_id
export AZURE_CLIENT_SECRET=your_secret
export AZURE_TENANT_ID=your_tenant

# Run Flask
cd Ecomm
flask run --host=0.0.0.0 --port=5000
```

---

## 🔒 Security Notes

- Change all default passwords in `.env` before any deployment
- Set a strong `FLASK_SECRET_KEY` in production
- The Neo4j browser UI (`localhost:7474`) should not be exposed publicly
- Kafka and MongoDB ports should be firewalled in production environments
