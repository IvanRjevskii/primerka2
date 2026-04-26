from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey, Text, DateTime
from sqlalchemy.orm import sessionmaker, declarative_base, relationship
from datetime import datetime

from app.core.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False}  # SQLite only
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class Region(Base):
    __tablename__ = "regions"
    
    id = Column(Integer, primary_key=True, index=True)
    region_name = Column(String, nullable=False, index=True)
    region_code = Column(String, unique=True, nullable=False, index=True)
    
    # Population data 2018-2024
    population_2018 = Column(Float)
    population_2019 = Column(Float)
    population_2020 = Column(Float)
    population_2021 = Column(Float)
    population_2022 = Column(Float)
    population_2023 = Column(Float)
    population_2024 = Column(Float)
    
    # Growth rates
    growth_rate_2018_2024 = Column(Float)
    
    # Demographics
    birth_rate = Column(Float)  # per 1000
    death_rate = Column(Float)  # per 1000
    natural_growth = Column(Float)  # per 1000
    migration_growth = Column(Float)  # per 1000
    
    # Relationships
    municipalities = relationship("Municipality", back_populates="region", cascade="all, delete-orphan")
    
    def get_population_dict(self):
        return {
            str(year): getattr(self, f"population_{year}")
            for year in range(2018, 2025)
            if getattr(self, f"population_{year}") is not None
        }
    
    def to_dict(self):
        return {
            "id": self.id,
            "region_name": self.region_name,
            "region_code": self.region_code,
            "population": self.get_population_dict(),
            "growth_rate_2018_2024": self.growth_rate_2018_2024,
            "birth_rate": self.birth_rate,
            "death_rate": self.death_rate,
            "natural_growth": self.natural_growth,
            "migration_growth": self.migration_growth,
        }


class Municipality(Base):
    __tablename__ = "municipalities"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    mun_type = Column(String)  # городской округ / муниципальный район
    region_code = Column(String, ForeignKey("regions.region_code"), nullable=False, index=True)
    
    # Population data
    population_2018 = Column(Float)
    population_2019 = Column(Float)
    population_2020 = Column(Float)
    population_2021 = Column(Float)
    population_2022 = Column(Float)
    population_2023 = Column(Float)
    population_2024 = Column(Float)
    
    growth_rate_2018_2024 = Column(Float)
    
    # Relationships
    region = relationship("Region", back_populates="municipalities")
    
    def get_population_dict(self):
        return {
            str(year): getattr(self, f"population_{year}")
            for year in range(2018, 2025)
            if getattr(self, f"population_{year}") is not None
        }
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "mun_type": self.mun_type,
            "region_code": self.region_code,
            "population": self.get_population_dict(),
            "growth_rate_2018_2024": self.growth_rate_2018_2024,
        }
