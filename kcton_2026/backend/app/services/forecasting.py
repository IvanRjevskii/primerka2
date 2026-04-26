import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

try:
    from prophet import Prophet
    PROPHET_AVAILABLE = True
except ImportError:
    PROPHET_AVAILABLE = False
    logger.warning("Prophet not available, using fallback models")

from sklearn.linear_model import LinearRegression


class PopulationForecaster:
    """Прогнозирование численности населения"""
    
    def __init__(self):
        self.model = None
        self.model_type = None
        self.metrics = {}
    
    def prepare_data(self, population_dict: Dict[str, float]) -> pd.DataFrame:
        """Подготовка данных для прогнозирования"""
        df = pd.DataFrame([
            {'ds': f"{year}-01-01", 'y': pop}
            for year, pop in sorted(population_dict.items())
            if pop is not None and pop > 0
        ])
        df['ds'] = pd.to_datetime(df['ds'])
        return df
    
    def fit_prophet(self, df: pd.DataFrame, periods: int = 6) -> Tuple[pd.DataFrame, Dict]:
        """Прогноз с помощью Prophet"""
        if not PROPHET_AVAILABLE:
            raise RuntimeError("Prophet not available")
        
        model = Prophet(
            yearly_seasonality=False,
            weekly_seasonality=False,
            daily_seasonality=False,
            growth='linear',
            changepoint_prior_scale=0.05,
            interval_width=0.95
        )
        
        model.fit(df)
        
        future = model.make_future_dataframe(periods=periods, freq='Y')
        forecast = model.predict(future)
        
        # Метрики на исторических данных
        train_pred = model.predict(df)
        mape = np.mean(np.abs((df['y'] - train_pred['yhat']) / df['y'])) * 100
        rmse = np.sqrt(np.mean((df['y'] - train_pred['yhat']) ** 2))
        mae = np.mean(np.abs(df['y'] - train_pred['yhat']))
        
        metrics = {
            'MAPE': round(mape, 2),
            'RMSE': round(rmse, 2),
            'MAE': round(mae, 2)
        }
        
        return forecast, metrics
    
    def fit_linear(self, df: pd.DataFrame, periods: int = 6) -> Tuple[pd.DataFrame, Dict]:
        """Линейная регрессия (fallback)"""
        df_sorted = df.sort_values('ds').copy()
        df_sorted['X'] = (df_sorted['ds'] - df_sorted['ds'].min()).dt.days
        
        X = df_sorted[['X']].values
        y = df_sorted['y'].values
        
        model = LinearRegression()
        model.fit(X, y)
        
        # Предсказания
        pred = model.predict(X)
        mape = np.mean(np.abs((y - pred) / y)) * 100
        rmse = np.sqrt(np.mean((y - pred) ** 2))
        mae = np.mean(np.abs(y - pred))
        
        metrics = {
            'MAPE': round(mape, 2),
            'RMSE': round(rmse, 2),
            'MAE': round(mae, 2)
        }
        
        # Будущие даты
        last_date = df_sorted['ds'].max()
        future_dates = pd.date_range(start=last_date + pd.Timedelta(days=365), periods=periods, freq='Y')
        future_X = np.array([(d - df_sorted['ds'].min()).days for d in future_dates]).reshape(-1, 1)
        future_pred = model.predict(future_X)
        
        # Формируем результат в формате Prophet
        forecast = pd.DataFrame({
            'ds': list(df_sorted['ds']) + list(future_dates),
            'yhat': list(pred) + list(future_pred),
            'yhat_lower': list(pred - rmse) + list(future_pred - rmse),
            'yhat_upper': list(pred + rmse) + list(future_pred + rmse)
        })
        forecast['y'] = list(y) + [None] * periods
        
        return forecast, metrics
    
    def forecast(self, population_dict: Dict[str, float], periods: int = 6) -> Dict:
        """
        Прогноз численности населения
        
        Returns:
            Dict с полями:
            - forecast: DataFrame с прогнозом
            - metrics: метрики качества
            - model_type: использованная модель
        """
        df = self.prepare_data(population_dict)
        
        if len(df) < 3:
            return {
                'error': 'Недостаточно данных для прогнозирования',
                'model_type': 'none'
            }
        
        try:
            if PROPHET_AVAILABLE:
                forecast, metrics = self.fit_prophet(df, periods)
                self.model_type = 'Prophet'
            else:
                forecast, metrics = self.fit_linear(df, periods)
                self.model_type = 'Linear Regression'
        except Exception as e:
            logger.warning(f"Prophet failed, using linear regression: {e}")
            forecast, metrics = self.fit_linear(df, periods)
            self.model_type = 'Linear Regression'
        
        self.metrics = metrics
        
        # Преобразуем в JSON-сериализуемый формат
        result = {
            'forecast': [],
            'metrics': metrics,
            'model_type': self.model_type
        }
        
        for _, row in forecast.iterrows():
            year = row['ds'].year if hasattr(row['ds'], 'year') else int(str(row['ds'])[:4])
            is_historical = row.get('y') is not None and not pd.isna(row.get('y', np.nan))
            
            result['forecast'].append({
                'year': int(year),
                'value': round(float(row['yhat']), 0) if row['yhat'] else None,
                'lower': round(float(row['yhat_lower']), 0) if 'yhat_lower' in row and row['yhat_lower'] else None,
                'upper': round(float(row['yhat_upper']), 0) if 'yhat_upper' in row and row['yhat_upper'] else None,
                'is_historical': is_historical
            })
        
        return result


def generate_analysis_summary(
    name: str,
    population_2024: float,
    growth_rate: float,
    forecast_value: Optional[float],
    model_type: str,
    birth_rate: Optional[float] = None,
    death_rate: Optional[float] = None,
    migration_growth: Optional[float] = None
) -> str:
    """Генерация текстовой аналитической справки"""
    
    trend = "рост" if growth_rate > 0 else "спад" if growth_rate < 0 else "стабилизация"
    trend_abs = abs(growth_rate)
    
    summary = f"Численность населения {name} на 2024 год составила {int(population_2024):,} человек.\n\n"
    summary += f"За период 2018-2024 наблюдался {trend} на {trend_abs:.1f}%.\n\n"
    
    # Основной фактор
    factors = []
    if birth_rate and death_rate:
        natural = birth_rate - death_rate
        if natural > 0:
            factors.append("положительный естественный прирост")
        else:
            factors.append("отрицательный естественный прирост")
    
    if migration_growth:
        if migration_growth > 0:
            factors.append("миграционный приток")
        else:
            factors.append("миграционный отток")
    
    if factors:
        summary += f"Основной фактор динамики: {', '.join(factors[:2])}.\n\n"
    
    # Прогноз
    if forecast_value:
        forecast_change = ((forecast_value - population_2024) / population_2024) * 100
        forecast_trend = "увеличится" if forecast_change > 0 else "снизится"
        summary += f"Прогноз на 2030 год: {int(forecast_value):,} человек ({forecast_trend} на {abs(forecast_change):.1f}%, модель {model_type}).\n\n"
    
    # Рекомендации
    summary += "Рекомендации:\n"
    if growth_rate < -5:
        summary += "- Разработка программ привлечения населения\n"
        summary += "- Создание новых рабочих мест\n"
    elif growth_rate > 5:
        summary += "- Развитие социальной инфраструктуры\n"
        summary += "- Планирование жилищного строительства\n"
    else:
        summary += "- Мониторинг демографической ситуации\n"
        summary += "- Поддержка существующих социальных программ\n"
    
    return summary
