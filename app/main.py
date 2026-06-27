from fastapi import FastAPI, Depends, HTTPException, Query, Request, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy.exc import OperationalError
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from pathlib import Path
from typing import Optional
import os
import uuid
import time

from app.database import Base, engine, get_db
from app.models import User, Product, CartItem, Order, OrderItem
from app.schemas import RegisterRequest, LoginRequest, AddCartRequest, UpdateCartRequest
from app.auth import hash_password, verify_password, create_token, get_current_user
from app.seed import seed_products

app = FastAPI(
    title="ShopKart E-commerce API",
    description="Flipkart-style learning project with FastAPI, database, Docker and Kubernetes.",
    version="1.0.0",
)

static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")

REQUEST_COUNT = Counter(
    "shopkart_http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status_code"],
)

REQUEST_LATENCY = Histogram(
    "shopkart_http_request_duration_seconds",
    "HTTP request latency",
    ["method", "endpoint"],
)


@app.on_event("startup")
def startup_event():
    last_error = None
    for _ in range(30):
        try:
            Base.metadata.create_all(bind=engine)
            db = next(get_db())
            try:
                seed_products(db)
            finally:
                db.close()
            return
        except OperationalError as exc:
            last_error = exc
            time.sleep(2)
    raise RuntimeError(f"Database not ready: {last_error}")


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start

    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=request.url.path,
        status_code=response.status_code,
    ).inc()

    REQUEST_LATENCY.labels(
        method=request.method,
        endpoint=request.url.path,
    ).observe(duration)

    return response


@app.get("/")
def frontend():
    return FileResponse(static_dir / "index.html")


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "shopkart-api",
        "environment": os.getenv("APP_ENV", "local"),
    }


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/api/register")
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        name=payload.name,
        email=payload.email.lower(),
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_token(user.id)

    return {
        "message": "Registration successful",
        "token": token,
        "user": {"id": user.id, "name": user.name, "email": user.email},
    }


@app.post("/api/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()

    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_token(user.id)

    return {
        "message": "Login successful",
        "token": token,
        "user": {"id": user.id, "name": user.name, "email": user.email},
    }


@app.get("/api/products")
def list_products(
    q: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(Product)

    if q:
        search = f"%{q.lower()}%"
        query = query.filter(Product.name.ilike(search))

    if category and category != "All":
        query = query.filter(Product.category == category)

    products = query.order_by(Product.id.desc()).all()

    return {
        "count": len(products),
        "products": [
            {
                "id": p.id,
                "name": p.name,
                "category": p.category,
                "description": p.description,
                "price": p.price,
                "mrp": p.mrp,
                "stock": p.stock,
                "image_url": p.image_url,
                "rating": p.rating,
                "discount_percent": round(((p.mrp - p.price) / p.mrp) * 100),
            }
            for p in products
        ],
    }


@app.get("/api/categories")
def list_categories(db: Session = Depends(get_db)):
    rows = db.query(Product.category).distinct().all()
    categories = ["All"] + [row[0] for row in rows]
    return {"categories": categories}


@app.get("/api/products/{product_id}")
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return {
        "id": product.id,
        "name": product.name,
        "category": product.category,
        "description": product.description,
        "price": product.price,
        "mrp": product.mrp,
        "stock": product.stock,
        "image_url": product.image_url,
        "rating": product.rating,
    }


@app.get("/api/cart")
def get_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    items = db.query(CartItem).filter(CartItem.user_id == current_user.id).all()
    cart_items = []
    total = 0

    for item in items:
        item_total = item.quantity * item.product.price
        total += item_total
        cart_items.append({
            "id": item.id,
            "quantity": item.quantity,
            "item_total": item_total,
            "product": {
                "id": item.product.id,
                "name": item.product.name,
                "category": item.product.category,
                "price": item.product.price,
                "mrp": item.product.mrp,
                "image_url": item.product.image_url,
            },
        })

    return {
        "items": cart_items,
        "total_amount": total,
        "item_count": len(cart_items),
    }


@app.post("/api/cart")
def add_to_cart(
    payload: AddCartRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    product = db.query(Product).filter(Product.id == payload.product_id).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    if payload.quantity > product.stock:
        raise HTTPException(status_code=400, detail="Not enough stock")

    cart_item = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.product_id == product.id,
    ).first()

    if cart_item:
        cart_item.quantity += payload.quantity
    else:
        cart_item = CartItem(
            user_id=current_user.id,
            product_id=product.id,
            quantity=payload.quantity,
        )
        db.add(cart_item)

    db.commit()

    return {"message": "Item added to cart"}


@app.put("/api/cart/{cart_item_id}")
def update_cart_item(
    cart_item_id: int,
    payload: UpdateCartRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = db.query(CartItem).filter(
        CartItem.id == cart_item_id,
        CartItem.user_id == current_user.id,
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")

    if payload.quantity > item.product.stock:
        raise HTTPException(status_code=400, detail="Not enough stock")

    item.quantity = payload.quantity
    db.commit()

    return {"message": "Cart updated"}


@app.delete("/api/cart/{cart_item_id}")
def remove_cart_item(
    cart_item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = db.query(CartItem).filter(
        CartItem.id == cart_item_id,
        CartItem.user_id == current_user.id,
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")

    db.delete(item)
    db.commit()

    return {"message": "Item removed from cart"}


@app.post("/api/checkout")
def checkout(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cart_items = db.query(CartItem).filter(CartItem.user_id == current_user.id).all()

    if not cart_items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    total = 0
    for item in cart_items:
        if item.quantity > item.product.stock:
            raise HTTPException(
                status_code=400,
                detail=f"Not enough stock for {item.product.name}",
            )
        total += item.quantity * item.product.price

    order = Order(
        order_number="ORD-" + uuid.uuid4().hex[:10].upper(),
        user_id=current_user.id,
        total_amount=total,
        status="PLACED",
    )
    db.add(order)
    db.flush()

    for item in cart_items:
        order_item = OrderItem(
            order_id=order.id,
            product_id=item.product.id,
            product_name=item.product.name,
            quantity=item.quantity,
            price=item.product.price,
        )
        item.product.stock -= item.quantity
        db.add(order_item)
        db.delete(item)

    db.commit()
    db.refresh(order)

    return {
        "message": "Order placed successfully",
        "order_number": order.order_number,
        "total_amount": order.total_amount,
    }


@app.get("/api/orders")
def list_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    orders = db.query(Order).filter(Order.user_id == current_user.id).order_by(Order.id.desc()).all()

    return {
        "orders": [
            {
                "id": o.id,
                "order_number": o.order_number,
                "total_amount": o.total_amount,
                "status": o.status,
                "created_at": o.created_at.isoformat(),
                "items": [
                    {
                        "product_id": item.product_id,
                        "product_name": item.product_name,
                        "quantity": item.quantity,
                        "price": item.price,
                    }
                    for item in o.items
                ],
            }
            for o in orders
        ]
    }
