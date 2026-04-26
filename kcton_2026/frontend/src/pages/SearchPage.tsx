import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { getRegions, getMunicipalities } from '../hooks/api';

interface SearchResult {
  id: number | string;
  name: string;
  type: string;
  population?: number;
  objectType: 'region' | 'municipality';
}

const SearchPage = () => {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<SearchResult[]>([]);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  // History from localStorage
  const [history, setHistory] = useState<string[]>(() => {
    try {
      return JSON.parse(localStorage.getItem('searchHistory') || '[]');
    } catch {
      return [];
    }
  });

  useEffect(() => {
    const timer = setTimeout(() => {
      if (query.trim().length >= 2) {
        performSearch(query);
      } else {
        setResults([]);
      }
    }, 300);

    return () => clearTimeout(timer);
  }, [query]);

  const performSearch = async (searchQuery: string) => {
    setLoading(true);
    try {
      const [regionsRes, munRes] = await Promise.all([
        getRegions(searchQuery, 10),
        getMunicipalities({ search: searchQuery, limit: 10 }),
      ]);

      const combined: SearchResult[] = [
        ...regionsRes.data.map((r: any) => ({
          id: r.region_code,
          name: r.region_name,
          type: 'Субъект РФ',
          population: r.population_2024,
          objectType: 'region' as const,
        })),
        ...munRes.data.map((m: any) => ({
          id: m.id,
          name: m.name,
          type: m.mun_type || 'Муниципалитет',
          population: m.population_2024,
          objectType: 'municipality' as const,
        })),
      ];

      setResults(combined.slice(0, 10));
    } catch (error) {
      console.error('Search error:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSelect = (result: SearchResult) => {
    // Save to history
    const newHistory = [query, ...history.filter(h => h !== query)].slice(0, 5);
    localStorage.setItem('searchHistory', JSON.stringify(newHistory));
    setHistory(newHistory);

    // Navigate based on type
    if (result.objectType === 'region') {
      navigate(`/object/region/${result.id}`);
    } else {
      navigate(`/object/municipality/${result.id}`);
    }
  };

  const quickLinks = [
    { label: 'Топ-10 растущих', path: '/top/growing' },
    { label: 'Топ-10 спадающих', path: '/top/declining' },
    { label: 'Столицы субъектов', path: '/capitals' },
  ];

  return (
    <div className="min-h-screen pt-24 px-4">
      <div className="max-w-3xl mx-auto">
        {/* Search Input */}
        <div className="liquid-glass p-8 mb-6">
          <h1 className="text-2xl font-bold text-dark mb-6 text-center">Поиск регионов и муниципалитетов</h1>
          
          <div className="relative">
            <input
              type="text"
              placeholder="Введите название региона или муниципалитета..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              className="w-full px-6 py-4 text-lg rounded-xl border border-gray-300 focus:ring-2 focus:ring-primary focus:border-transparent"
            />
            {loading && (
              <div className="absolute right-4 top-1/2 -translate-y-1/2">
                <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-primary"></div>
              </div>
            )}
          </div>
        </div>

        {/* Search Results */}
        {results.length > 0 && (
          <div className="liquid-glass liquid-glass-small overflow-hidden mb-6">
            {results.map((result) => (
              <button
                key={`${result.objectType}-${result.id}`}
                onClick={() => handleSelect(result)}
                className="w-full px-6 py-4 text-left hover:bg-primary/10 transition-colors border-b border-gray-100 last:border-0"
              >
                <div className="flex justify-between items-center">
                  <div>
                    <p className="font-medium text-dark">{result.name}</p>
                    <p className="text-sm text-text-secondary">{result.type}</p>
                  </div>
                  {result.population && (
                    <p className="text-primary font-medium">
                      {new Intl.NumberFormat('ru-RU').format(Math.round(result.population))} чел.
                    </p>
                  )}
                </div>
              </button>
            ))}
          </div>
        )}

        {/* Search History */}
        {history.length > 0 && !query && (
          <div className="liquid-glass liquid-glass-small p-6 mb-6">
            <h3 className="font-semibold text-dark mb-4">История поиска</h3>
            <div className="flex flex-wrap gap-2">
              {history.map((item, idx) => (
                <button
                  key={idx}
                  onClick={() => setQuery(item)}
                  className="px-4 py-2 bg-white/50 rounded-lg hover:bg-primary/20 transition-colors"
                >
                  {item}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Quick Links */}
        {!query && (
          <div className="liquid-glass liquid-glass-small p-6">
            <h3 className="font-semibold text-dark mb-4">Быстрые ссылки</h3>
            <div className="grid sm:grid-cols-3 gap-4">
              {quickLinks.map((link) => (
                <button
                  key={link.path}
                  onClick={() => navigate(link.path)}
                  className="p-4 bg-white/50 rounded-xl hover:bg-primary/20 transition-colors text-center"
                >
                  <p className="font-medium text-dark">{link.label}</p>
                </button>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default SearchPage;
