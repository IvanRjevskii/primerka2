import logging
from pathlib import Path
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_
import pandas as pd

from app.models.database import Region, Municipality
from app.utils.etl_loader import load_csv_auto, normalize_column_names, clean_population_value

logger = logging.getLogger(__name__)


def load_regions_from_detailed_csv(db: Session, data_dir: str) -> int:
    """
    Загрузка данных из CSV файлов формата: название_области.csv
    Структура: grup_2,vozr,region_name,mun_level,municipality,year,indicator_value
    """
    data_path = Path(data_dir)
    csv_files = list(data_path.glob("*.csv"))
    
    if not csv_files:
        logger.warning(f"No CSV files found in {data_dir}")
        return 0
    
    regions_loaded = set()
    municipalities_loaded = set()
    population_records = 0
    
    for csv_file in csv_files:
        logger.info(f"Processing file: {csv_file.name}")
        
        try:
            df = load_csv_auto(str(csv_file))
            if df is None or len(df) == 0:
                continue
            
            # Нормализация имен колонок
            df.columns = df.columns.str.strip().str.lower()
            
            # Фильтруем только общие данные (Всего по полу и возрасту не нужны для агрегации)
            # Берем строки где grup_2 = 'Всего' и vozr содержит диапазоны или конкретные годы
            total_rows = df[df['grup_2'] == 'Всего'].copy()
            
            if len(total_rows) == 0:
                logger.warning(f"No 'Всего' rows in {csv_file.name}")
                continue
            
            # Извлекаем уникальные регионы и муниципалитеты
            region_name = total_rows['region_name'].iloc[0] if 'region_name' in total_rows.columns else csv_file.stem
            region_code = _generate_region_code(region_name)
            
            # Создаем или обновляем регион
            region = _get_or_create_region(db, region_code, region_name)
            regions_loaded.add(region_code)
            
            # Агрегируем данные по годам для региона и муниципалитетов
            _process_population_data(db, total_rows, region, data_dir)
            
        except Exception as e:
            logger.error(f"Error processing file {csv_file.name}: {e}")
            continue
    
    db.commit()
    logger.info(f"ETL completed: {len(regions_loaded)} regions, {len(municipalities_loaded)} municipalities")
    return len(regions_loaded)


def _generate_region_code(region_name: str) -> str:
    """Генерация кода региона из названия"""
    # Простая маппинг функция - в продакшене нужна полная таблица кодов
    region_codes = {
        'Свердловская область': '66',
        'Московская область': '50',
        'Ленинградская область': '47',
        'Новосибирская область': '54',
        'Краснодарский край': '23',
        'Республика Татарстан': '16',
        'Челябинская область': '74',
        'Пермский край': '59',
        'Самарская область': '63',
        'Омская область': '55',
        'Ростовская область': '61',
        'Уфимская область': '02',
        'Красноярский край': '24',
        'Воронежская область': '36',
        'Волгоградская область': '34',
        'Нижегородская область': '52',
        'Кемеровская область': '42',
        'Алтайский край': '22',
        'Иркутская область': '38',
        'Приморский край': '25',
        'Хабаровский край': '27',
        'Ярославская область': '76',
        'Тюменская область': '72',
        'Оренбургская область': '56',
        'Башкортостан': '02',
        'Дагестан': '05',
        'Чувашия': '21',
        'Удмуртия': '18',
        'Кировская область': '43',
        'Архангельская область': '29',
        'Вологодская область': '35',
        'Калининградская область': '39',
        'Томская область': '70',
        'Тульская область': '71',
        'Рязанская область': '62',
        'Пензенская область': '58',
        'Липецкая область': '48',
        'Курская область': '46',
        'Белгородская область': '31',
        'Тверская область': '69',
        'Ивановская область': '37',
        'Брянская область': '32',
        'Орловская область': '57',
        'Костромская область': '44',
        'Курганская область': '45',
        'Сахалинская область': '65',
        'Камчатский край': '41',
        'Магаданская область': '49',
        'Амурская область': '28',
        'Забайкальский край': '75',
        'Бурятия': '03',
        'Якутия': '14',
        'Хакасия': '19',
        'Тыва': '17',
        'Адыгея': '01',
        'Калмыкия': '08',
        'Карелия': '10',
        'Коми': '11',
        'Марий Эл': '12',
        'Мордовия': '13',
        'Северная Осетия': '15',
        'Ингушетия': '06',
        'Чечня': '20',
        'Кабардино-Балкария': '07',
        'Карачаево-Черкесия': '09',
        'Алтай': '04',
        'Еврейская АО': '79',
        'Ханты-Мансийский АО': '86',
        'Ямало-Ненецкий АО': '89',
        'Чукотский АО': '87',
        'Ненецкий АО': '83',
        'Москва': '77',
        'Санкт-Петербург': '78',
        'Севастополь': '92',
        'Крым': '91',
    }
    return region_codes.get(region_name, region_name[:2].upper())


def _get_or_create_region(db: Session, region_code: str, region_name: str) -> Region:
    """Получить или создать регион"""
    region = db.query(Region).filter(Region.region_code == region_code).first()
    
    if not region:
        region = Region(
            region_name=region_name,
            region_code=region_code,
        )
        db.add(region)
        db.flush()
    
    return region


def _get_or_create_municipality(db: Session, name: str, mun_type: str, region_code: str) -> Municipality:
    """Получить или создать муниципалитет"""
    municipality = db.query(Municipality).filter(
        and_(
            Municipality.name == name,
            Municipality.region_code == region_code
        )
    ).first()
    
    if not municipality:
        municipality = Municipality(
            name=name,
            mun_type=mun_type,
            region_code=region_code,
        )
        db.add(municipality)
        db.flush()
    
    return municipality


def _process_population_data(db: Session, df: pd.DataFrame, region: Region, data_dir: str):
    """Обработка данных о населении по годам"""
    
    # Группируем по годам и муниципалитетам
    for year in df['year'].unique():
        year_data = df[df['year'] == year]
        year_int = int(year)
        
        # Агрегируем по региону (сумма по всем муниципалитетам)
        region_total = year_data['indicator_value'].sum()
        
        # Обновляем данные региона
        pop_col = f'population_{year_int}'
        setattr(region, pop_col, region_total)
        
        # Обрабатываем каждый муниципалитет
        for mun_name in year_data['municipality'].unique():
            mun_data = year_data[year_data['municipality'] == mun_name]
            mun_total = mun_data['indicator_value'].sum()
            
            mun_type = mun_data['mun_level'].iloc[0] if 'mun_level' in mun_data.columns else 'Муниципальное образование'
            
            municipality = _get_or_create_municipality(
                db, 
                mun_name, 
                mun_type, 
                region.region_code
            )
            
            # Обновляем данные муниципалитета
            setattr(municipality, pop_col, mun_total)
    
    # Вычисляем темпы роста после загрузки всех лет
    _calculate_growth_rates(region)
    
    for municipality in region.municipalities:
        _calculate_growth_rates(municipality)


def _calculate_growth_rates(obj):
    """Вычисление темпов роста для региона или муниципалитета"""
    try:
        pop_2018 = getattr(obj, 'population_2018', None)
        pop_2024 = getattr(obj, 'population_2024', None)
        
        if pop_2018 and pop_2024 and pop_2018 > 0:
            growth_rate = ((pop_2024 - pop_2018) / pop_2018) * 100
            obj.growth_rate_2018_2024 = round(growth_rate, 2)
    except Exception as e:
        logger.warning(f"Error calculating growth rate: {e}")


def run_etl_detailed(data_dir: str = "./data"):
    """
    Полный ETL процесс для детальных CSV файлов
    Формат: название_области.csv с колонками grup_2,vozr,region_name,mun_level,municipality,year,indicator_value
    """
    from app.models.database import engine, Base
    
    # Создаём таблицы
    Base.metadata.create_all(bind=engine)
    
    db = Session()
    try:
        regions_count = load_regions_from_detailed_csv(db, data_dir)
        logger.info(f"ETL completed: {regions_count} regions loaded")
        return {"regions": regions_count}
    finally:
        db.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    result = run_etl_detailed()
    print(f"ETL Result: {result}")
