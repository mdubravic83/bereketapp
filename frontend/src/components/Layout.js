import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { Home, BookMarked, Heart, HandCoins, Sparkles, User, LogOut, Globe, Gem, Book } from 'lucide-react';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export default function Layout({ children, user }) {
  const location = useLocation();
  const navigate = useNavigate();
  const { t, i18n } = useTranslation();

  const handleLogout = async () => {
    try {
      await axios.post(`${API}/auth/logout`, {}, { withCredentials: true });
      navigate('/login', { replace: true });
    } catch (error) {
      console.error('Logout error:', error);
    }
  };

  const toggleLanguage = () => {
    const newLang = i18n.language === 'en' ? 'hr' : 'en';
    i18n.changeLanguage(newLang);
    localStorage.setItem('language', newLang);
  };

  const navItems = [
    { path: '/dashboard', icon: Home, label: t('dashboard') },
    { path: '/quran', icon: BookMarked, label: i18n.language === 'hr' ? 'Kur\'an' : 'Quran' },
    { path: '/bereket', icon: Gem, label: i18n.language === 'hr' ? 'Bereket' : 'Barakah' },
    { path: '/prayers', icon: BookMarked, label: t('prayers') },
    { path: '/sadaqah', icon: HandCoins, label: t('sadaqah') },
    { path: '/good-deeds', icon: Heart, label: t('good_deeds') },
    { path: '/dhikr', icon: Sparkles, label: t('dhikr') },
  ];

  return (
    <div className="min-h-screen bg-[#F5F5F4] grain-texture">
      {/* Desktop Header */}
      <header className="hidden md:block bg-white/80 backdrop-blur-sm border-b border-stone-200/60 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-primary rounded-full flex items-center justify-center">
                <Sparkles className="w-5 h-5 text-white" />
              </div>
              <h1 className="text-2xl font-heading font-semibold text-[#292524] tracking-tight">
                {t('app_name')}
              </h1>
            </div>

            <nav className="flex items-center gap-6">
              {navItems.map((item) => (
                <Link
                  key={item.path}
                  to={item.path}
                  data-testid={`nav-${item.path.slice(1)}`}
                  className={`flex items-center gap-2 px-4 py-2 rounded-full font-medium transition-all ${
                    location.pathname === item.path
                      ? 'bg-primary text-white'
                      : 'text-[#57534E] hover:bg-[#E6E2DE]'
                  }`}
                >
                  <item.icon className="w-4 h-4" />
                  {item.label}
                </Link>
              ))}
            </nav>

            <div className="flex items-center gap-3">
              <button
                onClick={toggleLanguage}
                data-testid="language-toggle"
                className="p-2 rounded-full hover:bg-[#E6E2DE] transition-colors"
                title={t('language')}
              >
                <Globe className="w-5 h-5 text-[#57534E]" />
                <span className="ml-1 text-sm font-medium text-[#57534E]">
                  {i18n.language.toUpperCase()}
                </span>
              </button>
              <button
                onClick={handleLogout}
                data-testid="logout-button"
                className="flex items-center gap-2 px-4 py-2 rounded-full bg-[#E6E2DE] text-[#292524] hover:bg-[#D6D2CE] transition-all font-medium"
              >
                <LogOut className="w-4 h-4" />
                {t('logout')}
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="pb-20 md:pb-6">{children}</main>

      {/* Mobile Bottom Navigation */}
      <nav className="md:hidden fixed bottom-0 left-0 right-0 bg-white border-t border-stone-200/60 pb-safe z-50">
        <div className="grid grid-cols-5 gap-1">
          {navItems.map((item) => (
            <Link
              key={item.path}
              to={item.path}
              data-testid={`mobile-nav-${item.path.slice(1)}`}
              className={`flex flex-col items-center gap-1 py-3 transition-colors ${
                location.pathname === item.path
                  ? 'text-primary'
                  : 'text-[#A8A29E]'
              }`}
            >
              <item.icon className="w-5 h-5" />
              <span className="text-xs font-medium">{item.label}</span>
            </Link>
          ))}
        </div>
      </nav>
    </div>
  );
}