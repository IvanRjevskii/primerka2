from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.database import get_db, Region, Municipality
from app.services.forecasting import PopulationForecaster, generate_analysis_summary

router = APIRouter()


@router.get("/regions")
def get_regions(
    db: Session = Depends(get_db),
    search: Optional[str] = Query(None),
    limit: int = Query(100, le=1000)
):
    """Получить список регионов с опциональным поиском"""
    query = db.query(Region)
    
    if search:
        search_lower = f"%{search.lower()}%"
        query = query.filter(Region.region_name.ilike(search_lower))
    
    regions = query.limit(limit).all()
    
    return [
        {
            "id": r.id,
            "region_name": r.region_name,
            "region_code": r.region_code,
            "population_2024": r.population_2024,
            "growth_rate_2018_2024": r.growth_rate_2018_2024
        }
        for r in regions
    ]


@router.get("/regions/{region_code}")
def get_region_detail(region_code: str, db: Session = Depends(get_db)):
    """Детальная информация о регионе"""
    region = db.query(Region).filter(Region.region_code == region_code).first()
    
    if not region:
        raise HTTPException(status_code=404, detail="Регион не найден")
    
    return {
        "id": region.id,
        "region_name": region.region_name,
        "region_code": region.region_code,
        "type": "subject",
        "population": region.get_population_dict(),
        "growth": region.get_growth_dict(),
        "population_2024": region.population_2024,
        "growth_rate_2018_2024": region.growth_rate_2018_2024,
        "birth_rate": region.birth_rate,
        "death_rate": region.death_rate,
        "natural_growth": region.natural_growth,
        "migration_growth": region.migration_growth
    }


@router.get("/municipalities")
def get_municipalities(
    db: Session = Depends(get_db),
    region_code: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    mun_type: Optional[str] = Query(None),
    limit: int = Query(500, le=2000)
):
    """Получить список муниципалитетов с фильтрами"""
    query = db.query(Municipality)
    
    if region_code:
        query = query.filter(Municipality.region_code == region_code)
    
    if search:
        search_lower = f"%{search.lower()}%"
        query = query.filter(Municipality.name.ilike(search_lower))
    
    if mun_type:
        query = query.filter(Municipality.mun_type == mun_type)
    
    municipalities = query.limit(limit).all()
    
    return [
        {
            "id": m.id,
            "name": m.name,
            "mun_type": m.mun_type,
            "region_code": m.region_code,
            "population_2024": m.population_2024,
            "growth_rate_2018_2024": m.growth_rate_2018_2024
        }
        for m in municipalities
    ]


@router.get("/municipalities/{mun_id}")
def get_municipality_detail(mun_id: int, db: Session = Depends(get_db)):
    """Детальная информация о муниципалитете"""
    municipality = db.query(Municipality).filter(Municipality.id == mun_id).first()
    
    if not municipality:
        raise HTTPException(status_code=404, detail="Муниципалитет не найден")
    
    return {
        "id": municipality.id,
        "name": municipality.name,
        "mun_type": municipality.mun_type,
        "region_code": municipality.region_code,
        "type": "municipality",
        "population": municipality.get_population_dict(),
        "population_2024": municipality.population_2024,
        "growth_rate_2018_2024": municipality.growth_rate_2018_2024
    }


@router.get("/forecast/{object_type}/{object_id}")
def get_forecast(
    object_type: str,
    object_id: str,
    periods: int = Query(6, ge=1, le=15),
    db: Session = Depends(get_db)
):
    """Прогноз численности населения"""
    forecaster = PopulationForecaster()
    
    if object_type == "region":
        obj = db.query(Region).filter(Region.region_code == object_id).first()
        if not obj:
            raise HTTPException(status_code=404, detail="Регион не найден")
        
        population_dict = obj.get_population_dict()
        birth_rate = obj.birth_rate
        death_rate = obj.death_rate
        migration_growth = obj.migration_growth
        
    elif object_type == "municipality":
        obj = db.query(Municipality).filter(Municipality.id == int(object_id)).first()
        if not obj:
            raise HTTPException(status_code=404, detail="Муниципалитет не найден")
        
        population_dict = obj.get_population_dict()
        birth_rate = death_rate = migration_growth = None
    else:
        raise HTTPException(status_code=400, detail="Неверный тип объекта")
    
    forecast_result = forecaster.forecast(population_dict, periods)
    
    if 'error' in forecast_result:
        return forecast_result
    
    # Генерация аналитической справки
    population_2024 = population_dict.get('2024', 0) or list(population_dict.values())[-1]
    growth_rate = obj.growth_rate_2018_2024 or 0
    
    forecast_value = None
    for item in forecast_result['forecast']:
        if item['year'] == 2030 and not item['is_historical']:
            forecast_value = item['value']
            break
    
    if not forecast_value and forecast_result['forecast']:
        forecast_value = forecast_result['forecast'][-1]['value']
    
    summary = generate_analysis_summary(
        name=obj.region_name if hasattr(obj, 'region_name') else obj.name,
        population_2024=population_2024,
        growth_rate=growth_rate,
        forecast_value=forecast_value,
        model_type=forecast_result['model_type'],
        birth_rate=birth_rate,
        death_rate=death_rate,
        migration_growth=migration_growth
    )
    
    return {
        **forecast_result,
        "summary": summary
    }


@router.get("/statistics/summary")
def get_statistics_summary(db: Session = Depends(get_db)):
    """Общая статистика по всем данным"""
    total_regions = db.query(Region).count()
    total_municipalities = db.query(Municipality).count()
    
    regions_with_growth = db.query(Region).filter(Region.growth_rate_2018_2024 > 0).count()
    regions_with_decline = db.query(Region).filter(Region.growth_rate_2018_2024 < 0).count()
    
    return {
        "total_regions": total_regions,
        "total_municipalities": total_municipalities,
        "regions_with_growth": regions_with_growth,
        "regions_with_decline": regions_with_decline
    }


@router.get("/top/growing")
def get_top_growing(
    limit: int = Query(10, le=100),
    db: Session = Depends(get_db)
):
    """Топ растущих регионов"""
    regions = db.query(Region)\
        .filter(Region.growth_rate_2018_2024 != None)\
        .order_by(Region.growth_rate_2018_2024.desc())\
        .limit(limit)\
        .all()
    
    return [
        {
            "region_name": r.region_name,
            "region_code": r.region_code,
            "population_2024": r.population_2024,
            "growth_rate_2018_2024": r.growth_rate_2018_2024
        }
        for r in regions
    ]


@router.get("/top/declining")
def get_top_declining(
    limit: int = Query(10, le=100),
    db: Session = Depends(get_db)
):
    """Топ спадающих регионов"""
    regions = db.query(Region)\
        .filter(Region.growth_rate_2018_2024 != None)\
        .order_by(Region.growth_rate_2018_2024.asc())\
        .limit(limit)\
        .all()
    
    return [
        {
            "region_name": r.region_name,
            "region_code": r.region_code,
            "population_2024": r.population_2024,
            "growth_rate_2018_2024": r.growth_rate_2018_2024
        }
        for r in regions
    ]
