from sqlmodel import SQLModel, create_engine, Session

# MySQL connection (XAMPP)
# Default XAMPP MySQL:
# username = root
# password = (empty)
# host = localhost
# port = 3306
# database = septal_deviation

DATABASE_URL = "mysql+pymysql://root:@localhost:3306/septal_deviation?charset=utf8mb4"

# Create SQLAlchemy engine
engine = create_engine(
    DATABASE_URL,
    echo=True,
    pool_pre_ping=True,   # Check connection before using
    pool_recycle=3600     # Recycle connections every hour
)

# Dependency for FastAPI
def get_session():
    with Session(engine) as session:
        yield session

# Create tables if not exists
def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


