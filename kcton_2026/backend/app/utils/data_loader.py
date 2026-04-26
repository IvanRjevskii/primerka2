import logging
from pathlib import Path
from typing import List, Dict
from sqlalchemy.orm import Session

from app.models.database import Region, Municipality
from app.utils.etl_loader import load_csv_auto, normalize_column_names, clean_population_value

logger = logging.getLogger(__name__)


def load_regions(db: Session, data_dir: str) -> int:
    """Загрузка данных по регионам из CSV"""
    csv_path = Path(data_dir) / "population_regions_clean.csv"
    
    if not csv_path.exists():
        logger.warning(f"Regions CSV not found: {csv_path}")
        return 0
    
    df = load_csv_auto(str(csv_path))
    if df is None or len(df) == 0:
        return 0
    
    df = normalize_column_names(df)
    count = 0
    
    for _, row in df.iterrows():
        try:
            region_code = str(row.get('region_code', '')).strip()
            if not region_code:
                continue
            
            # Проверяем существующий регион
            existing = db.query(Region).filter(Region.region_code == region_code).first()
            
            if existing:
                # Обновляем существующий
                for col in row.index:
                    if col.startswith('population_') or col.startswith('growth_'):
                        val = clean_population_value(row[col])
                        if val is not None:
                            setattr(existing, col, val)
            else:
                # Создаём новый
                region_data = {
                    'region_name': str(row.get('region_name', '')),
                    'region_code': region_code,
                }
                
                # Добавляем данные о населении
                for year in range(2018, 2025):
                    pop_col = f'population_{year}'
                    growth_col = f'growth_{year}'
                    
                    if pop_col in row:
                        region_data[pop_col] = clean_population_value(row[pop_col])
                    if growth_col in row:
                        region_data[growth_col] = clean_population_value(row[growth_col])
                
                # Общий темп роста
                if 'growth_rate_2018_2024' in row:
                    region_data['growth_rate_2018_2024'] = clean_population_value(row['growth_rate_2018_2024'])
                
                # Демография
                for demo_col in ['birth_rate', 'death_rate', 'natural_growth', 'migration_growth']:
                    if demo_col in row:
                        region_data[demo_col] = clean_population_value(row[demo_col])
                
                region = Region(**region_data)
                db.add(region)
                count += 1
                
        except Exception as e:
            logger.error(f"Error processing region row: {e}")
            continue
    
    db.commit()
    logger.info(f"Loaded {count} regions")
    return count


def load_municipalities(db: Session, data_dir: str) -> int:
    """Загрузка данных по муниципалитетам из CSV"""
    csv_path = Path(data_dir) / "population_master.csv"
    
    if not csv_path.exists():
        logger.warning(f"Municipalities CSV not found: {csv_path}")
        return 0
    
    df = load_csv_auto(str(csv_path))
    if df is None or len(df) == 0:
        return 0
    
    df = normalize_column_names(df)
    count = 0
    
    for _, row in df.iterrows():
        try:
            region_code = str(row.get('region_code', '')).strip()
            if not region_code:
                continue
            
            mun_data = {
                'name': str(row.get('name', row.get('municipality_name', ''))),
                'mun_type': str(row.get('mun_type', row.get('type', ''))),
                'region_code': region_code,
            }
            
            # Данные о населении
            for year in range(2018, 2025):
                pop_col = f'population_{year}'
                if pop_col in row:
                    mun_data[pop_col] = clean_population_value(row[pop_col])
            
            # Темп роста
            if 'growth_rate_2018_2024' in row:
                mun_data['growth_rate_2018_2024'] = clean_population_value(row['growth_rate_2018_2024'])
            
            municipality = Municipality(**mun_data)
            db.add(municipality)
            count += 1
            
        except Exception as e:
            logger.error(f"Error processing municipality row: {e}")
            continue
    
    db.commit()
    logger.info(f"Loaded {count} municipalities")
    return count


def run_etl(data_dir: str = "./data"):
    """Полный ETL процесс"""
    from app.models.database import engine, Base
    
    # Создаём таблицы
    Base.metadata.create_all(bind=engine)
    
    db = Session()
    try:
        regions_count = load_regions(db, data_dir)
        municipalities_count = load_municipalities(db, data_dir)
        
        logger.info(f"ETL completed: {regions_count} regions, {municipalities_count} municipalities")
        return {"regions": regions_count, "municipalities": municipalities_count}
    finally:
        db.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    result = run_etl()
    print(f"ETL Result: {result}")
