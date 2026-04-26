import pandas as pd
import chardet
from pathlib import Path
from typing import Optional, Tuple
import logging

logger = logging.getLogger(__name__)


def detect_encoding(file_path: str) -> str:
    """Автоопределение кодировки CSV файла"""
    with open(file_path, 'rb') as f:
        result = chardet.detect(f.read(10000))
    return result['encoding'] or 'utf-8-sig'


def detect_delimiter(file_path: str, encoding: str) -> str:
    """Автоопределение разделителя CSV"""
    delimiters = [',', ';', '\t']
    
    with open(file_path, 'r', encoding=encoding) as f:
        first_line = f.readline()
    
    counts = {d: first_line.count(d) for d in delimiters}
    best_delim = max(counts, key=counts.get)
    
    logger.info(f"Detected delimiter: '{best_delim}' (counts: {counts})")
    return best_delim


def load_csv_auto(file_path: str) -> Optional[pd.DataFrame]:
    """Загрузка CSV с автоопределением кодировки и разделителя"""
    path = Path(file_path)
    
    if not path.exists():
        logger.error(f"File not found: {file_path}")
        return None
    
    try:
        # Пробуем utf-8-sig сначала (частый случай для русских CSV)
        encoding = 'utf-8-sig'
        delimiter = detect_delimiter(file_path, encoding)
        
        df = pd.read_csv(file_path, encoding=encoding, delimiter=delimiter)
        logger.info(f"Loaded {file_path} with {len(df)} rows")
        return df
        
    except Exception as e:
        logger.warning(f"Failed with utf-8-sig, trying auto-detect: {e}")
        
        # Автоопределение кодировки
        encoding = detect_encoding(file_path)
        delimiter = detect_delimiter(file_path, encoding)
        
        try:
            df = pd.read_csv(file_path, encoding=encoding, delimiter=delimiter)
            logger.info(f"Loaded {file_path} with encoding={encoding}, delimiter={delimiter}")
            return df
        except Exception as e2:
            logger.error(f"Failed to load {file_path}: {e2}")
            return None


def normalize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Нормализация имен колонок"""
    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
    return df


def clean_population_value(val) -> Optional[float]:
    """Очистка значений численности населения"""
    if pd.isna(val):
        return None
    
    if isinstance(val, (int, float)):
        return float(val)
    
    # Строковое значение
    val_str = str(val).strip()
    val_str = val_str.replace(' ', '').replace(',', '.')
    
    try:
        return float(val_str)
    except ValueError:
        return None
