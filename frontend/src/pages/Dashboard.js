import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import Layout from '../components/Layout';
import axios from 'axios';
import { BookMarked, HandCoins, Heart, Sparkles as SparklesIcon, Calendar, BookOpen, Headphones, Gem, TrendingUp } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export default function Dashboard({ user }) {
  const { t, i18n } = useTranslation();
  const lang = i18n.language;
  const [prayers, setPrayers] = useState(null);
  const [dailyContent, setDailyContent] = useState(null);
  const [dhikrCount, setDhikrCount] = useState(null);
  const [dailySummary, setDailySummary] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [prayersRes, contentRes, dhikrRes, summaryRes] = await Promise.all([
          axios.get(`${API}/prayers/today`, { withCredentials: true }),
          axios.get(`${API}/daily-content`, { withCredentials: true }),
          axios.get(`${API}/dhikr/today`, { withCredentials: true }),
          axios.get(`${API}/bereket/daily-summary`, { withCredentials: true }).catch(() => ({ data: null })),
        ]);
        setPrayers(prayersRes.data);
        setDailyContent(contentRes.data);
        setDhikrCount(dhikrRes.data);
        setDailySummary(summaryRes.data);
      } catch (error) {
        console.error('Error fetching data:', error);
      }
    };
    fetchData();
  }, []);

  const completedPrayers = prayers
    ? ['fajr', 'dhuhr', 'asr', 'maghrib', 'isha'].filter(p => prayers[p] === true).length
    : 0;

  return (
    <Layout user={user}>
      <div className="max-w-7xl mx-auto px-6 py-8 md:py-12">
        <div className="mb-8">
          <h1 className="text-3xl md:text-4xl font-heading font-bold text-[#292524] mb-2">
            {t('welcome_back')}, {user.name}!
          </h1>
          <p className="text-[#57534E] font-body">
            {new Date().toLocaleDateString(undefined, {
              weekday: 'long',
              year: 'numeric',
              month: 'long',
              day: 'numeric',
            })}
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-12 gap-6 mb-8">
          <div className="md:col-span-8">
            <div className="bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-2xl p-6 shadow-card">
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 bg-primary/10 rounded-full flex items-center justify-center">
                    <BookMarked className="w-5 h-5 text-primary" />
                  </div>
                  <h2 className="text-xl font-heading font-semibold text-[#292524]">
                    {t('prayer_tracker')}
                  </h2>
                </div>
                <span
                  className="text-sm font-medium text-primary bg-primary/10 px-3 py-1 rounded-full"
                  data-testid="prayer-count"
                >
                  {completedPrayers}/5
                </span>
              </div>

              {prayers && (
                <div className="space-y-3">
                  {['fajr', 'dhuhr', 'asr', 'maghrib', 'isha'].map((prayer) => (
                    <div
                      key={prayer}
                      className={`prayer-card border-l-4 ${
                        prayers[prayer]
                          ? 'border-primary bg-primary/5'
                          : 'border-stone-200 bg-white'
                      } rounded-lg p-4 flex justify-between items-center`}
                      data-testid={`prayer-card-${prayer}`}
                    >
                      <span className="font-medium text-[#292524] capitalize">
                        {t(prayer)}
                      </span>
                      {prayers[prayer] ? (
                        <span className="text-sm text-primary font-medium flex items-center gap-1">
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
                          {t('prayed')}
                        </span>
                      ) : (
                        <span className="text-sm text-[#A8A29E]">
                          {t('not_prayed')}
                        </span>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          <div className="md:col-span-4 space-y-6">
            {/* Bereket Daily Summary Card */}
            <div className="bg-gradient-to-br from-accent/10 to-primary/10 backdrop-blur-sm border border-accent/20 rounded-2xl p-6 shadow-card">
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-3">
                  <div className="w-12 h-12 bg-accent/20 rounded-xl flex items-center justify-center">
                    <Gem className="w-6 h-6 text-accent" />
                  </div>
                  <div>
                    <h3 className="text-lg font-heading font-semibold text-[#292524]">
                      {lang === 'hr' ? 'Bereket Danas' : "Today's Barakah"}
                    </h3>
                    <p className="text-sm text-[#57534E]">
                      {dailySummary?.level ? (
                        lang === 'hr' 
                          ? dailySummary.level
                              .replace('Day of Spiritual Breakthrough', 'Dan duhovnog proboja')
                              .replace('Day of Barakah', 'Dan bereketa')
                              .replace('Day of Growth', 'Dan rasta')
                              .replace('Day of Awareness', 'Dan svjesnosti')
                              .replace('Starting the Journey', 'Početak puta')
                          : dailySummary.level
                      ) : (lang === 'hr' ? 'Početak puta' : 'Starting the Journey')}
                    </p>
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-4xl mb-1">{dailySummary?.level_emoji || '🌾'}</div>
                </div>
              </div>
              
              <div className="flex items-center justify-center">
                <div className="text-center">
                  <div className="text-5xl font-heading font-bold text-accent">
                    {dailySummary?.total_points || 0}
                  </div>
                  <p className="text-sm text-[#57534E] mt-1">
                    {lang === 'hr' ? 'ukupno bodova' : 'total points'}
                  </p>
                </div>
              </div>
              
              <div className="mt-4 pt-4 border-t border-accent/20">
                <p className="text-sm text-[#57534E] text-center">
                  {dailySummary?.activities_logged || 0} {lang === 'hr' ? 'aktivnosti zabilježeno' : 'activities logged'}
                </p>
              </div>
            </div>

            {/* Today's Quran Progress Card */}
            <div className="bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-2xl p-6 shadow-card">
              <div className="flex items-center gap-3 mb-4">
                <div className="w-10 h-10 bg-primary/10 rounded-full flex items-center justify-center">
                  <BookOpen className="w-5 h-5 text-primary" />
                </div>
                <h3 className="text-lg font-heading font-semibold text-[#292524]">
                  {lang === 'hr' ? 'Kuran Danas' : "Today's Quran"}
                </h3>
              </div>
              
              <div className="space-y-3">
                <div className="flex items-center justify-between p-3 bg-stone-50 rounded-xl">
                  <div className="flex items-center gap-2">
                    <BookMarked className="w-4 h-4 text-primary" />
                    <span className="text-sm text-[#57534E]">
                      {lang === 'hr' ? 'Pročitano' : 'Read'}
                    </span>
                  </div>
                  <span className="font-bold text-primary">
                    {dailySummary?.quran?.total_read || 0} {lang === 'hr' ? 'ajeta' : 'ayahs'}
                  </span>
                </div>
                
                <div className="flex items-center justify-between p-3 bg-stone-50 rounded-xl">
                  <div className="flex items-center gap-2">
                    <Headphones className="w-4 h-4 text-blue-500" />
                    <span className="text-sm text-[#57534E]">
                      {lang === 'hr' ? 'Preslušano' : 'Listened'}
                    </span>
                  </div>
                  <span className="font-bold text-blue-500">
                    {dailySummary?.quran?.listened_today || 0} {lang === 'hr' ? 'ajeta' : 'ayahs'}
                  </span>
                </div>
                
                <div className="flex items-center justify-between p-3 bg-stone-50 rounded-xl">
                  <div className="flex items-center gap-2">
                    <Heart className="w-4 h-4 text-accent" />
                    <span className="text-sm text-[#57534E]">
                      {lang === 'hr' ? 'Naučeno' : 'Memorized'}
                    </span>
                  </div>
                  <span className="font-bold text-accent">
                    {dailySummary?.quran?.total_memorized || 0} {lang === 'hr' ? 'ajeta' : 'ayahs'}
                  </span>
                </div>
              </div>
            </div>

            <div className="bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-2xl p-6 shadow-card">
              <div className="flex items-center gap-3 mb-4">
                <div className="w-10 h-10 bg-accent/10 rounded-full flex items-center justify-center">
                  <SparklesIcon className="w-5 h-5 text-accent" />
                </div>
                <h3 className="text-lg font-heading font-semibold text-[#292524]">
                  {t('dhikr')}
                </h3>
              </div>
              <div className="text-center">
                <div
                  className="text-4xl font-heading font-bold text-primary mb-2"
                  data-testid="dhikr-count-display"
                >
                  {dailySummary?.dhikr_count || dhikrCount?.count || 0}
                </div>
                <p className="text-sm text-[#57534E]">{t('today')}</p>
              </div>
            </div>

            <div className="bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-2xl p-6 shadow-card">
              <div className="flex items-center gap-3 mb-4">
                <div className="w-10 h-10 bg-accent/10 rounded-full flex items-center justify-center">
                  <TrendingUp className="w-5 h-5 text-accent" />
                </div>
                <h3 className="text-lg font-heading font-semibold text-[#292524]">
                  {lang === 'hr' ? 'Brzi pregled' : 'Quick Stats'}
                </h3>
              </div>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-[#57534E]">{t('prayers')}</span>
                  <span className="font-medium text-[#292524]">
                    {dailySummary?.prayers_completed || completedPrayers}/5
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-[#57534E]">{t('dhikr')}</span>
                  <span className="font-medium text-[#292524]">
                    {dailySummary?.dhikr_count || dhikrCount?.count || 0}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-[#57534E]">{lang === 'hr' ? 'Kuran' : 'Quran'}</span>
                  <span className="font-medium text-[#292524]">
                    {(dailySummary?.quran?.total_read || 0) + (dailySummary?.quran?.listened_today || 0)} {lang === 'hr' ? 'ajeta' : 'ayahs'}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-[#57534E]">{lang === 'hr' ? 'Bereket' : 'Barakah'}</span>
                  <span className="font-medium text-accent">
                    {dailySummary?.total_points || 0} {lang === 'hr' ? 'bodova' : 'pts'}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {dailyContent && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div
              className="bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-2xl p-6 shadow-card"
              style={{
                backgroundImage:
                  'url(https://images.pexels.com/photos/9325736/pexels-photo-9325736.jpeg)',
                backgroundSize: 'cover',
                backgroundPosition: 'center',
              }}
            >
              <div className="bg-white/95 backdrop-blur-sm rounded-xl p-6">
                <h3 className="text-lg font-heading font-semibold text-[#292524] mb-3">
                  {t('daily_verse')}
                </h3>
                <p className="text-[#292524] font-body mb-2">
                  {dailyContent.verse.text}
                </p>
                <p className="text-sm text-[#57534E] font-medium">
                  — {dailyContent.verse.reference}
                </p>
              </div>
            </div>

            <div className="bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-2xl p-6 shadow-card">
              <h3 className="text-lg font-heading font-semibold text-[#292524] mb-3">
                {t('daily_hadith')}
              </h3>
              <p className="text-[#292524] font-body mb-2">
                "{dailyContent.hadith.text}"
              </p>
              <p className="text-sm text-[#57534E] font-medium">
                — {dailyContent.hadith.reference}
              </p>
            </div>
          </div>
        )}
      </div>
    </Layout>
  );
}