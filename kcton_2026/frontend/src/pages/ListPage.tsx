import { useState, useEffect } from 'react';
import { getMunicipalities, getRegions } from '../hooks/api';

interface Municipality {
  id: number;
  name: string;
  mun_type: string;
  region_code: string;
  population_2024: number | null;
  growth_rate_2018_2024: number | null;
}

const ListPage = () => {
  const [municipalities, setMunicipalities] = useState<Municipality[]>([]);
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState('all');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    getMunicipalities({ limit: 500 })
      .then(res => setMunicipalities(res.data))
      .finally(() => setLoading(false));
  }, []);

  const filteredData = municipalities.filter(mun => {
    if (search && !mun.name.toLowerCase().includes(search.toLowerCase())) {
      return false;
    }
    if (filter === 'region') return mun.mun_type?.includes('район');
    if (filter === 'municipality') return mun.mun_type?.includes('округ');
    return true;
  });

  const formatNumber = (num: number | null) => {
    if (num === null) return '—';
    return new Intl.NumberFormat('ru-RU').format(Math.round(num));
  };

  const formatPercent = (val: number | null) => {
    if (val === null) return '—';
    const color = val >= 0 ? 'text-green' : 'text-red';
    const sign = val >= 0 ? '+' : '';
    return <span className={color}>{sign}{val.toFixed(1)}%</span>;
  };

  return (
    <div className="min-h-screen pt-24 px-4">
      <div className="max-w-7xl mx-auto">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-3xl font-bold text-dark">Реестр муниципальных образований</h1>
          <span className="text-text-secondary">Всего: {municipalities.length}</span>
        </div>

        {/* Filters */}
        <div className="liquid-glass p-4 mb-6 flex gap-4">
          <input
            type="text"
            placeholder="Поиск по названию или региону..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="flex-1 px-4 py-2 rounded-lg border border-gray-300 focus:ring-2 focus:ring-primary"
          />
          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
            className="px-4 py-2 rounded-lg border border-gray-300 focus:ring-2 focus:ring-primary"
          >
            <option value="all">Все типы</option>
            <option value="region">Муниципальные районы</option>
            <option value="municipality">Городские округа</option>
          </select>
        </div>

        {/* Table */}
        <div className="liquid-glass overflow-hidden">
          {loading ? (
            <div className="p-8 text-center text-text-secondary">Загрузка...</div>
          ) : filteredData.length === 0 ? (
            <div className="p-8 text-center text-text-secondary">Ничего не найдено</div>
          ) : (
            <div className="overflow-x-auto">
              <table className="table-auto">
                <thead>
                  <tr>
                    <th>МУНИЦИПАЛИТЕТ</th>
                    <th>РЕГИОН</th>
                    <th>ТИП</th>
                    <th>НАСЕЛЕНИЕ</th>
                    <th>ДИНАМИКА</th>
                    <th>ТРЕНД</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredData.slice(0, 100).map((mun) => (
                    <tr key={mun.id} className="hover:bg-primary/5 cursor-pointer">
                      <td className="font-medium">{mun.name}</td>
                      <td className="text-text-secondary">{mun.region_code}</td>
                      <td className="text-sm">{mun.mun_type || '—'}</td>
                      <td>{formatNumber(mun.population_2024)}</td>
                      <td>{formatPercent(mun.growth_rate_2018_2024)}</td>
                      <td>
                        {mun.growth_rate_2018_2024 !== null && (
                          <span className={mun.growth_rate_2018_2024 >= 0 ? 'text-green' : 'text-red'}>
                            {mun.growth_rate_2018_2024 >= 0 ? '↑' : '↓'}
                          </span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ListPage;
