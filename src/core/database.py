import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Define the absolute path for the SQLite database within the data directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

DATABASE_URL = f"sqlite:///{os.path.join(DATA_DIR, 'chords.db')}"

# Create the SQLAlchemy engine and declarative base
engine = create_engine(DATABASE_URL, echo=False)
Base = declarative_base()

# Configure the sessionmaker
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_session():
    """Returns a new SQLAlchemy session."""
    return SessionLocal()
    
# --- Models ---
from sqlalchemy import Column, Integer, String, JSON

class DBChordShape(Base):
    __tablename__ = "chord_shapes"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    root_string = Column(Integer, nullable=False)
    # Stored as {"6": 0, "5": 2...} internally due to JSON key restrictions
    string_offsets = Column(JSON, nullable=False)
    intervals = Column(JSON, nullable=True)

