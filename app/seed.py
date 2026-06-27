from sqlalchemy.orm import Session
from app.models import Product


PRODUCTS = [
    {
        "name": "Smartphone Pro 5G",
        "category": "Mobiles",
        "description": "5G smartphone with AMOLED display, 128GB storage and fast charging.",
        "price": 18999,
        "mrp": 24999,
        "stock": 50,
        "image_url": "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=500",
        "rating": 4.4,
    },
    {
        "name": "Laptop i5 12th Gen",
        "category": "Electronics",
        "description": "Lightweight laptop for coding, office work and daily use.",
        "price": 52999,
        "mrp": 68999,
        "stock": 20,
        "image_url": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=500",
        "rating": 4.5,
    },
    {
        "name": "Wireless Earbuds",
        "category": "Audio",
        "description": "Bluetooth earbuds with noise cancellation and long battery backup.",
        "price": 1499,
        "mrp": 2999,
        "stock": 100,
        "image_url": "https://images.unsplash.com/photo-1606220588913-b3aacb4d2f46?w=500",
        "rating": 4.2,
    },
    {
        "name": "Men Casual Shirt",
        "category": "Fashion",
        "description": "Comfortable cotton casual shirt for daily wear.",
        "price": 799,
        "mrp": 1499,
        "stock": 60,
        "image_url": "https://images.unsplash.com/photo-1596755094514-f87e34085b2c?w=500",
        "rating": 4.1,
    },
    {
        "name": "Sports Shoes",
        "category": "Fashion",
        "description": "Lightweight running shoes with comfortable sole.",
        "price": 1299,
        "mrp": 2499,
        "stock": 40,
        "image_url": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=500",
        "rating": 4.3,
    },
    {
        "name": "Smart Watch",
        "category": "Wearables",
        "description": "Fitness tracking smart watch with heart rate monitor.",
        "price": 1999,
        "mrp": 3999,
        "stock": 35,
        "image_url": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=500",
        "rating": 4.0,
    },
    {
        "name": "Backpack",
        "category": "Bags",
        "description": "Water resistant backpack for college, office and travel.",
        "price": 999,
        "mrp": 1899,
        "stock": 70,
        "image_url": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=500",
        "rating": 4.2,
    },
    {
        "name": "Mixer Grinder",
        "category": "Home Appliances",
        "description": "Powerful mixer grinder with 3 jars for kitchen use.",
        "price": 2399,
        "mrp": 3499,
        "stock": 25,
        "image_url": "https://images.unsplash.com/photo-1556911220-bff31c812dba?w=500",
        "rating": 4.1,
    },
    {
        "name": "Bluetooth Speaker",
        "category": "Audio",
        "description": "Portable speaker with deep bass and 12 hours battery life.",
        "price": 1799,
        "mrp": 3299,
        "stock": 45,
        "image_url": "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=500",
        "rating": 4.3,
    },
    {
        "name": "Gaming Keyboard",
        "category": "Electronics",
        "description": "RGB mechanical-style keyboard for gaming and coding.",
        "price": 2199,
        "mrp": 3999,
        "stock": 30,
        "image_url": "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=500",
        "rating": 4.4,
    },
]


def seed_products(db: Session):
    count = db.query(Product).count()
    if count > 0:
        return

    for item in PRODUCTS:
        db.add(Product(**item))

    db.commit()
