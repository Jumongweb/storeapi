from fastapi import FastAPI, Depends
from models import Product
# from database import session, engine
from database import SessionLocal, engine
import database_models
from sqlalchemy.orm import Session


app = FastAPI()

products = [
    Product(id=1, name="Laptop", description="A high-performance laptop", price=999.99, quantity=10),
    Product(id=2, name="Smartphone", description="A latest model smartphone", price=699.99, quantity=25),
    Product(id=3, name="Headphones", description="Noise-cancelling headphones", price=199.99, quantity=15)
]

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    db = SessionLocal()

    count = db.query(database_models.Product).count()
    if count == 0:
        print("Initializing database with sample products...")
        for product in products:
            db.add(database_models.Product(**product.model_dump()))
        db.commit()
        db.close() 

init_db()

database_models.Base.metadata.create_all(bind=engine)

@app.get("/")
def greet():
    return "Hello, World!"

@app.get("/products")
def get_products(db: Session = Depends(get_db)):
    print("-------> Fetching products from database")
    db_product = db.query(database_models.Product).all()
    return db_product

@app.get("/products/{product_id}")
def get_product(product_id: int, db: Session = Depends(get_db)):
    print("-------> Fetching product with ID:", product_id)
    db_product = db.query(database_models.Product).filter(database_models.Product.id == product_id).first()
    if db_product:
        return db_product
    return {"error": "Product not found"}

@app.post("/products")
def add_product(product: Product, db: Session = Depends(get_db)):
    print("-------> Adding product:", product)
    db_product = db.add(database_models.Product(**product.model_dump()))
    db.commit()
    return db_product

@app.put("/products/{product_id}")
def update_product(product_id: int, updated_product: Product, db: Session = Depends(get_db)):
    print(f"--------> Updating product with ID: {product_id}")  # Added f-string
    db_product = db.query(database_models.Product).filter(database_models.Product.id == product_id).first()
    if db_product:
        db_product.name = updated_product.name
        db_product.price = updated_product.price
        db_product.description = updated_product.description
        db_product.quantity = updated_product.quantity
        db.commit()
        db.refresh(db_product)
        return db_product
    else:
        return {"error": "Product not found"}

# @app.put("/products/{product_id}")
# def update_product(product_id: int, updated_product: Product, db: Session = Depends(get_db)):
#     print("--------> Updating product with ID: {product_id}")
#     db_product = db.query(database_models.Product).filter(database_models.Product.id == product_id).first()
#     if db_product:
#         db_product.name = updated_product.name
#         db_product.price = updated_product.price
#         db_product.description = updated_product.description
#         db_product.quantity = updated_product.quantity
#         db.commit()
#         db.refresh(db_product)
#         return "Product updated"
#     else:
#         return {"error": "Product not found"}

@app.delete("/products/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == product_id).first()
    if db_product:
        db.delete(db_product)
        db.commit()
    else:
        return {"error": "Product not found"}


# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="127.0.0.1", port=8000)