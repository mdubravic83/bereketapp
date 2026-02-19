import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import Layout from '../components/Layout';
import axios from 'axios';
import { BookMarked, Check } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export default function Prayers({ user }) {
  const { t } = useTranslation();
  const [prayers, setPrayers] = useState(null);
  const [updating, setUpdating] = useState(null);

  useEffect(() => {
    fetchPrayers();
  }, []);

  const fetchPrayers = async () => {
    try {
      const response = await axios.get(`${API}/prayers/today`, {
        withCredentials: true,
      });
      setPrayers(response.data);
    } catch (error) {
      console.error('Error fetching prayers:', error);
    }
  };

  const togglePrayer = async (prayerName) => {
    if (!prayers) return;
    setUpdating(prayerName);

    try {
      const response = await axios.post(
        `${API}/prayers/update`,
        {
          prayer_name: prayerName,
          completed: !prayers[prayerName],
        },
        { withCredentials: true }
      );
      setPrayers(response.data);
    } catch (error) {
      console.error('Error updating prayer:', error);
    } finally {
      setUpdating(null);
    }
  };

  const prayersList = [
    { name: 'fajr', time: 'Before Sunrise' },
    { name: 'dhuhr', time: 'Midday' },
    { name: 'asr', time: 'Afternoon' },
    { name: 'maghrib', time: 'Sunset' },
    { name: 'isha', time: 'Night' },
  ];

  const completedCount = prayers
    ? ['fajr', 'dhuhr', 'asr', 'maghrib', 'isha'].filter(p => prayers[p] === true).length
    : 0;

  return (
    <Layout user={user}>
      <div className="max-w-4xl mx-auto px-6 py-8 md:py-12">
        <div
          className="mb-8 relative rounded-2xl overflow-hidden"
          style={{
            backgroundImage:
              'url(https://images.pexels.com/photos/12947246/pexels-photo-12947246.jpeg)',
            backgroundSize: 'cover',
            backgroundPosition: 'center',
            minHeight: '200px',
          }}
        >
          <div className="absolute inset-0 bg-gradient-to-r from-[#292524]/80 to-[#292524]/40 backdrop-blur-sm"></div>
          <div className="relative z-10 p-8">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-12 h-12 bg-white/20 backdrop-blur-sm rounded-full flex items-center justify-center">
                <BookMarked className="w-6 h-6 text-white" />
              </div>
              <h1 className="text-3xl md:text-4xl font-heading font-bold text-white">
                {t('prayer_tracker')}
              </h1>
            </div>
            <p className="text-white/90 font-body">
              Track your 5 daily prayers and build consistency
            </p>
            <div className="mt-4 inline-flex items-center gap-2 bg-white/20 backdrop-blur-sm px-4 py-2 rounded-full">
              <span className="text-white font-medium">Today:</span>
              <span className="text-white font-bold" data-testid="prayers-completed-count">
                {completedCount}/5
              </span>
            </div>
          </div>
        </div>

        <div className="space-y-4">
          {prayersList.map((prayer) => (
            <div
              key={prayer.name}
              className={`prayer-card bg-white border-l-4 ${
                prayers?.[prayer.name]
                  ? 'border-primary'
                  : 'border-stone-200'
              } rounded-xl p-6 shadow-card hover:shadow-md transition-all duration-300`}
              data-testid={`prayer-item-${prayer.name}`}
            >
              <div className="flex items-center justify-between">
                <div className="flex-1">
                  <h3 className="text-xl font-heading font-semibold text-[#292524] mb-1 capitalize">
                    {t(prayer.name)}
                  </h3>
                  <p className="text-sm text-[#57534E] font-body">
                    {prayer.time}
                  </p>
                </div>

                <button
                  onClick={() => togglePrayer(prayer.name)}
                  disabled={updating === prayer.name}
                  data-testid={`toggle-prayer-${prayer.name}`}
                  className={`w-16 h-16 rounded-full flex items-center justify-center transition-all active:scale-95 ${
                    prayers?.[prayer.name]
                      ? 'bg-primary text-white'
                      : 'bg-stone-100 text-[#A8A29E] hover:bg-stone-200'
                  } disabled:opacity-50 disabled:cursor-not-allowed`}
                >
                  {updating === prayer.name ? (
                    <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-current"></div>
                  ) : prayers?.[prayer.name] ? (
                    <Check className="w-8 h-8" />
                  ) : (
                    <div className="w-8 h-8 rounded-full border-2 border-current"></div>
                  )}
                </button>
              </div>

              {prayers?.[prayer.name] && (
                <div className="mt-4 pt-4 border-t border-stone-100">
                  <span className="text-sm text-primary font-medium flex items-center gap-2">
                    <svg
                      className="w-4 h-4"
                      fill="currentColor"
                      viewBox="0 0 20 20"
                    >
                      <path
                        fillRule="evenodd"
                        d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z"
                        clipRule="evenodd"
                      />
                    </svg>
                    Completed — May Allah accept it
                  </span>
                </div>
              )}
            </div>
          ))}
        </div>

        {completedCount === 5 && (
          <div className="mt-8 bg-accent/10 border border-accent/20 rounded-2xl p-6 text-center">
            <div className="text-4xl mb-2">✨</div>
            <h3 className="text-xl font-heading font-semibold text-[#292524] mb-2">
              Alhamdulillah!
            </h3>
            <p className="text-[#57534E] font-body">
              You have completed all 5 prayers today. May Allah bless you!
            </p>
          </div>
        )}
      </div>
    </Layout>
  );
}