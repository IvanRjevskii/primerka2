const HomePage = () => {
  return (
    <div className="min-h-screen nephrite-pattern pt-24 px-4">
      <div className="max-w-4xl mx-auto animate-slide-up">
        {/* Hero Section */}
        <div className="liquid-glass p-8 mb-8 text-center">
          <h1 className="text-5xl font-bold text-dark mb-4">
            ПРОЕКТ КЦтон_2026
          </h1>
          <p className="text-xl text-text-secondary">
            Демографический аналитический портал муниципальных образований РФ
          </p>
        </div>

        {/* Team Section */}
        <div className="liquid-glass p-8">
          <h2 className="text-2xl font-bold text-dark mb-6">Состав команды</h2>
          
          <div className="grid md:grid-cols-2 gap-6">
            {/* Team Member Template */}
            <div className="bg-white/50 rounded-xl p-6 border border-white/40">
              <div className="mb-4">
                <label className="block text-sm font-medium text-text-secondary mb-2">
                  ФИО
                </label>
                <input
                  type="text"
                  placeholder="Иванов Иван Иванович"
                  className="w-full px-4 py-2 rounded-lg border border-gray-300 focus:ring-2 focus:ring-primary focus:border-transparent"
                />
              </div>
              
              <div className="mb-4">
                <label className="block text-sm font-medium text-text-secondary mb-2">
                  Роль в проекте
                </label>
                <input
                  type="text"
                  placeholder="Разработчик / Аналитик / Дизайнер"
                  className="w-full px-4 py-2 rounded-lg border border-gray-300 focus:ring-2 focus:ring-primary focus:border-transparent"
                />
              </div>
              
              <div>
                <label className="block text-sm font-medium text-text-secondary mb-2">
                  Вклад в проект
                </label>
                <textarea
                  placeholder="Описание вклада..."
                  rows={3}
                  className="w-full px-4 py-2 rounded-lg border border-gray-300 focus:ring-2 focus:ring-primary focus:border-transparent"
                />
              </div>
            </div>

            {/* Add more team members as needed */}
            <div className="bg-white/50 rounded-xl p-6 border border-white/40 flex items-center justify-center">
              <button className="text-primary hover:text-dark transition-colors">
                <svg className="w-12 h-12" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                </svg>
                <span className="block text-center mt-2">Добавить участника</span>
              </button>
            </div>
          </div>
        </div>

        {/* Features Preview */}
        <div className="grid md:grid-cols-3 gap-6 mt-8">
          <a href="/map" className="liquid-glass liquid-glass-small p-6 text-center hover:scale-105 transition-transform">
            <div className="text-4xl mb-3">🗺️</div>
            <h3 className="font-semibold text-dark mb-2">Интерактивная карта</h3>
            <p className="text-sm text-text-secondary">Визуализация данных по регионам и муниципалитетам</p>
          </a>
          
          <a href="/list" className="liquid-glass liquid-glass-small p-6 text-center hover:scale-105 transition-transform">
            <div className="text-4xl mb-3">📊</div>
            <h3 className="font-semibold text-dark mb-2">Реестр данных</h3>
            <p className="text-sm text-text-secondary">Полный список с фильтрацией и сортировкой</p>
          </a>
          
          <a href="/search" className="liquid-glass liquid-glass-small p-6 text-center hover:scale-105 transition-transform">
            <div className="text-4xl mb-3">🔍</div>
            <h3 className="font-semibold text-dark mb-2">Поиск и анализ</h3>
            <p className="text-sm text-text-secondary">Быстрый поиск и аналитические отчёты</p>
          </a>
        </div>
      </div>
    </div>
  );
};

export default HomePage;
