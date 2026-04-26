import { useState, useEffect } from 'react';
import { getStatisticsSummary, getRegions } from '../hooks/api';

const MapPage = () => {
  const [stats, setStats] = useState({
    total_regions: 0,
    regions_with_growth: 0,
    regions_with_decline: 0,
  });
  const [hoveredRegion, setHoveredRegion] = useState<string | null>(null);
  const [selectedRegion, setSelectedRegion] = useState<string | null>(null);

  useEffect(() => {
    getStatisticsSummary().then(res => setStats(res.data));
  }, []);

  return (
    <div className="min-h-screen pt-24 px-4">
      <div className="max-w-7xl mx-auto">
        <h1 className="text-3xl font-bold text-dark mb-6">Карта Российской Федерации</h1>

        <div className="grid lg:grid-cols-4 gap-6">
          {/* Map Area */}
          <div className="lg:col-span-3 liquid-glass p-6 min-h-[600px]">
            <div className="bg-white/50 rounded-xl h-full flex items-center justify-center">
              <div className="text-center text-text-secondary">
                <svg className="w-24 h-24 mx-auto mb-4 opacity-50" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7" />
                </svg>
                <p className="text-lg">Интерактивная карта будет загружена здесь</p>
                <p className="text-sm mt-2">Наведите на регион для просмотра данных</p>
              </div>
            </div>
          </div>

          {/* Right Panel */}
          <div className="space-y-6">
            {/* Info Card */}
            <div className="liquid-glass liquid-glass-small p-6">
              <h3 className="font-semibold text-dark mb-4">Информация</h3>
              {hoveredRegion ? (
                <div>
                  <p className="text-lg font-medium text-primary">{hoveredRegion}</p>
                  <p className="text-sm text-text-secondary mt-2">Данные по региону...</p>
                </div>
              ) : (
                <p className="text-text-secondary">Наведите на регион для деталей</p>
              )}
            </div>

            {/* Legend */}
            <div className="liquid-glass liquid-glass-small p-6">
              <h3 className="font-semibold text-dark mb-4">Легенда</h3>
              <div className="space-y-3">
                <div className="flex items-center space-x-3">
                  <div className="w-4 h-4 rounded bg-green"></div>
                  <span className="text-sm">Рост населения</span>
                </div>
                <div className="flex items-center space-x-3">
                  <div className="w-4 h-4 rounded bg-red"></div>
                  <span className="text-sm">Снижение населения</span>
                </div>
                <div className="flex items-center space-x-3">
                  <div className="w-4 h-4 rounded bg-primary"></div>
                  <span className="text-sm">Стабильная динамика</span>
                </div>
                <div className="flex items-center space-x-3">
                  <div className="w-4 h-4 rounded-full border-2 border-dark"></div>
                  <span className="text-sm">Размер = население</span>
                </div>
              </div>
            </div>

            {/* Statistics */}
            <div className="liquid-glass liquid-glass-small p-6">
              <h3 className="font-semibold text-dark mb-4">Статистика</h3>
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-sm text-text-secondary">Всего объектов:</span>
                  <span className="font-medium">{stats.total_regions}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-text-secondary">С ростом:</span>
                  <span className="font-medium text-green">{stats.regions_with_growth}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-text-secondary">Со снижением:</span>
                  <span className="font-medium text-red">{stats.regions_with_decline}</span>
                </div>
              </div>
            </div>

            {/* Filters */}
            <div className="liquid-glass liquid-glass-small p-6">
              <h3 className="font-semibold text-dark mb-4">Фильтры</h3>
              <select className="w-full px-4 py-2 rounded-lg border border-gray-300 mb-3 focus:ring-2 focus:ring-primary">
                <option>Выберите регион...</option>
              </select>
              <select className="w-full px-4 py-2 rounded-lg border border-gray-300 focus:ring-2 focus:ring-primary">
                <option>Численность</option>
                <option>Прирост</option>
                <option>Миграция</option>
              </select>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MapPage;
