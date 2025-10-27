"""
数据库模型和初始化
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, Date, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime, timedelta
import random

from config import settings

Base = declarative_base()


class Customer(Base):
    """客户表"""
    __tablename__ = "customers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True)
    phone = Column(String)
    region = Column(String)  # 地区
    
    # 关系
    orders = relationship("Order", back_populates="customer")


class Product(Base):
    """产品表"""
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    category = Column(String)  # 产品类别
    price = Column(Float, nullable=False)
    cost = Column(Float)  # 成本
    
    # 关系
    order_items = relationship("OrderItem", back_populates="product")


class Order(Base):
    """订单表"""
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    order_date = Column(Date, nullable=False)
    status = Column(String)  # 订单状态: completed, pending, cancelled
    total_amount = Column(Float)
    
    # 关系
    customer = relationship("Customer", back_populates="orders")
    items = relationship("OrderItem", back_populates="order")


class OrderItem(Base):
    """订单项表"""
    __tablename__ = "order_items"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Float, nullable=False)
    subtotal = Column(Float)
    
    # 关系
    order = relationship("Order", back_populates="items")
    product = relationship("Product", back_populates="order_items")


# 创建数据库引擎
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {}
)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """初始化数据库并填充示例数据"""
    # 创建所有表
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    # 检查是否已有数据
    if db.query(Customer).count() > 0:
        print("数据库已包含数据，跳过初始化")
        db.close()
        return
    
    print("开始初始化数据库...")
    
    # 创建示例客户
    customers = [
        Customer(name="张三", email="zhangsan@example.com", phone="13800138000", region="华东"),
        Customer(name="李四", email="lisi@example.com", phone="13800138001", region="华北"),
        Customer(name="王五", email="wangwu@example.com", phone="13800138002", region="华南"),
        Customer(name="赵六", email="zhaoliu@example.com", phone="13800138003", region="华东"),
        Customer(name="孙七", email="sunqi@example.com", phone="13800138004", region="西南"),
        Customer(name="周八", email="zhouba@example.com", phone="13800138005", region="华北"),
        Customer(name="吴九", email="wujiu@example.com", phone="13800138006", region="华南"),
        Customer(name="郑十", email="zhengshi@example.com", phone="13800138007", region="华东"),
    ]
    db.add_all(customers)
    db.commit()
    
    # 创建示例产品
    products = [
        Product(name="笔记本电脑", category="电子产品", price=5999.00, cost=4500.00),
        Product(name="无线鼠标", category="电子产品", price=99.00, cost=50.00),
        Product(name="机械键盘", category="电子产品", price=399.00, cost=200.00),
        Product(name="显示器", category="电子产品", price=1999.00, cost=1200.00),
        Product(name="智能手机", category="电子产品", price=3999.00, cost=3000.00),
        Product(name="平板电脑", category="电子产品", price=2999.00, cost=2200.00),
        Product(name="耳机", category="电子产品", price=299.00, cost=150.00),
        Product(name="充电宝", category="电子产品", price=149.00, cost=80.00),
    ]
    db.add_all(products)
    db.commit()
    
    # 创建示例订单（过去一年的数据）
    today = datetime.now().date()
    statuses = ["completed", "completed", "completed", "completed", "pending", "cancelled"]
    
    for i in range(200):  # 创建200个订单
        # 随机日期（过去365天内）
        days_ago = random.randint(0, 365)
        order_date = today - timedelta(days=days_ago)
        
        # 随机客户
        customer = random.choice(customers)
        
        # 创建订单
        order = Order(
            customer_id=customer.id,
            order_date=order_date,
            status=random.choice(statuses),
            total_amount=0  # 稍后计算
        )
        db.add(order)
        db.commit()
        
        # 添加订单项（1-5个产品）
        num_items = random.randint(1, 5)
        total_amount = 0
        
        for _ in range(num_items):
            product = random.choice(products)
            quantity = random.randint(1, 3)
            unit_price = product.price
            subtotal = quantity * unit_price
            
            order_item = OrderItem(
                order_id=order.id,
                product_id=product.id,
                quantity=quantity,
                unit_price=unit_price,
                subtotal=subtotal
            )
            db.add(order_item)
            total_amount += subtotal
        
        # 更新订单总额
        order.total_amount = total_amount
        db.commit()
    
    print("数据库初始化完成！")
    print(f"创建了 {len(customers)} 个客户")
    print(f"创建了 {len(products)} 个产品")
    print(f"创建了 200 个订单")
    
    db.close()


if __name__ == "__main__":
    init_db()

