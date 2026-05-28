from datetime import datetime
from sqlalchemy import create_engine, Column, String, Float, Integer, DateTime, JSON, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

from config import DATABASE_URL

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Analysis(Base):
    __tablename__ = "analyses"
    id = Column(String, primary_key=True)
    student_name = Column(String, nullable=False, default="")
    student_id = Column(String, nullable=True)
    claimed_bank = Column(String, nullable=True)
    claimed_country = Column(String, nullable=True)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=True)
    file_hash_sha256 = Column(String, index=True)
    file_hash_perceptual = Column(String, nullable=True)
    risk_score = Column(Float, default=0.0)
    risk_level = Column(String, default="LOW")
    status = Column(String, default="in_progress")  # in_progress | complete | error
    check_results = Column(JSON, default=list)
    extracted_data = Column(JSON, default=dict)
    processing_time_seconds = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    page_count = Column(Integer, default=0)
    file_size_bytes = Column(Integer, default=0)

    fingerprints = relationship("DocumentFingerprint", back_populates="analysis",
                                cascade="all, delete-orphan")


class DocumentFingerprint(Base):
    __tablename__ = "document_fingerprints"
    id = Column(String, primary_key=True)
    analysis_id = Column(String, ForeignKey("analyses.id", ondelete="CASCADE"))
    fingerprint_type = Column(String, index=True)
    fingerprint_value = Column(String, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    analysis = relationship("Analysis", back_populates="fingerprints")


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
