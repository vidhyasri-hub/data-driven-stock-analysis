

from sqlalchemy import create_engine

engine = create_engine(
    "postgresql+psycopg2://your_username@localhost:5432/stock_analysis_database"
)
def get_engine():
    return create_engine(
        "postgresql+psycopg2://vidhyasri@localhost:5432/stock_analysis_database"
    )