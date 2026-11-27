from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# 1. 数据库连接 URL（MySQL）
# 格式：mysql+pymysql://用户名:密码@主机:端口/数据库名?字符集
SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:123456@mysql:3306/class_archive_system?charset=utf8mb4"


# 2. 创建引擎（Engine）
# engine 负责管理数据库连接池
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_pre_ping=True,          # 连接前检查连接是否有效
    pool_recycle=3600,           # 连接回收时间（秒），防止 MySQL 8小时超时
    echo=False                   # 设置为 True 可查看执行的 SQL 语句（调试用）
)

# 3. 创建 SessionLocal 类
# 每次调用 SessionLocal() 会得到一个数据库会话对象
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. 创建 Base 类
# 所有数据模型类都将继承 Base
Base = declarative_base()

# 5. 依赖函数：用于获取数据库会话
# 使用 yield 确保请求结束后自动关闭会话
def get_db():
    db = SessionLocal()
    try:
        yield db          # 将 db 对象交给路径函数使用
    #     db.commit()
    # except Exception as e:
    #     db.rollback()
    #     raise e
    finally:
        db.close()        # 请求结束后关闭会话，释放资源