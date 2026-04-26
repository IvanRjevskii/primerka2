import { Link, useLocation } from 'react-router-dom';

const Navbar = () => {
  const location = useLocation();

  const isActive = (path: string) => location.pathname === path;

  return (
    <nav className="liquid-glass fixed top-0 left-0 right-0 z-50 mx-4 mt-4 px-6 py-3">
      <div className="max-w-7xl mx-auto flex items-center justify-between">
        {/* Logo */}
        <Link to="/" className="flex items-center space-x-2 text-dark hover:text-primary transition-colors">
          <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
          </svg>
          <span className="font-bold text-xl">КЦтон_2026</span>
        </Link>

        {/* Navigation Tabs */}
        <div className="flex space-x-1">
          <Link
            to="/map"
            className={`px-4 py-2 rounded-lg font-medium transition-all ${
              isActive('/map')
                ? 'bg-primary text-white shadow-lg'
                : 'text-text-secondary hover:bg-primary/10'
            }`}
          >
            КАРТА
          </Link>
          <Link
            to="/list"
            className={`px-4 py-2 rounded-lg font-medium transition-all ${
              isActive('/list')
                ? 'bg-primary text-white shadow-lg'
                : 'text-text-secondary hover:bg-primary/10'
            }`}
          >
            СПИСОК
          </Link>
          <Link
            to="/search"
            className={`px-4 py-2 rounded-lg font-medium transition-all ${
              isActive('/search')
                ? 'bg-primary text-white shadow-lg'
                : 'text-text-secondary hover:bg-primary/10'
            }`}
          >
            ПОИСК
          </Link>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
