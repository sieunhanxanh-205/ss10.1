"""
STT 1
Hành vi lỗi code hiện tại: Thiếu lệnh xác thực dữ liệu 
Hậu quả đối với database mysql: Dữ liệu sẽ ko được ghi vĩnh viễn vào bảng product. Khi kết thúc mysql sẽ tự động hủy bỏ những dữ liệu đã lưu
Cách khắc phục: dùng lệnh commit khi thêm dữ liệu vào để lưu vĩnh viễn 
STT 2
Hành vi lỗi code hiện tại: Không đóng session
Hậu quả đối vs database: các kết nối sẽ bị treo 
Cách khắc phục: 
"""

from sqlalchemy import create_engine, Column, Integer, String, Float
from fastapi import FastAPI, Depends
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from pydantic import BaseModel

app = FastAPI()

DATABASE_URL = "mysql+pymysql://root:123456@localhost:3306/ecommerce_db"

engine = create_engine(DATABASE_URL)
sessionlocal = sessionmaker(bind=engine)
Base = declarative_base()

def get_db():
    db = sessionlocal()
    try: 
        yield db
    finally:
        db.close()
        
class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(50), unique=True, nullable=False)
    name = Column(String(50), nullable=False)
    price = Column(Float, nullable=False)
    
class ProductCreate(BaseModel):
    sku: str
    name: str
    price: float
    
@app.post("/products")
def create_product(product: ProductCreate, db: Session=Depends(get_db)):
    existing_product = db.query(Product).filter(Product.sku==product.sku).first()
    if existing_product:
        return {
            "status": "error",
            "message": "San pham va ma SKU nay da ton tai tren he thong",
            "data": {"sku": product.sku}
        }
    new_product = Product (
        sku = product.sku,
        name = product.name,
        price = product.price
    )
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return {
        "status": "success",
        "message": "Product prepared and saved successfully", 
        "data": {"id": new_product.id, "sku": new_product.sku, "name": new_product.name}
    }