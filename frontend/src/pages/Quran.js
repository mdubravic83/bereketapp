import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import Layout from '../components/Layout';
import axios from 'axios';
import { Book, CheckCircle, Circle, TrendingUp, Clock, Flame } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export default function Quran({ user }) {
  const { t, i18n } = useTranslation();
  const [juzProgress, setJuzProgress] = useState([]);
  const [stats, setStats] = useState(null);
  const [activeTab, setActiveTab] = useState('juz');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [juzRes, statsRes] = await Promise.all([
        axios.get(`${API}/quran/juz/progress`, { withCredentials: true }),
        axios.get(`${API}/quran/stats`, { withCredentials: true }),
      ]);
      setJuzProgress(juzRes.data);
      setStats(statsRes.data);
    } catch (error) {
      console.error('Error fetching quran data:', error);
    }
  };

  const toggleJuz = async (juzNumber, currentStatus) => {
    setLoading(true);
    try {
      await axios.post(
        `${API}/quran/juz/update`,
        {
          juz_number: juzNumber,
          completed: !currentStatus,
        },
        { withCredentials: true }
      );
      fetchData();
    } catch (error) {
      console.error('Error updating juz:', error);
    } finally {
      setLoading(false);
    }
  };

  const lang = i18n.language;

  return (
    <Layout user={user}>
      <div className=\"max-w-6xl mx-auto px-6 py-8 md:py-12\">
        <div className=\"mb-8\">
          <h1 className=\"text-3xl md:text-4xl font-heading font-bold text-[#292524] mb-2\">
            {lang === 'hr' ? 'Praćenje Kur\\'ana' : 'Quran Tracker'}
          </h1>
          <p className=\"text-[#57534E] font-body\">
            {lang === 'hr'
              ? 'Prati svoje čitanje i učenje Kur\\'ana'
              : 'Track your Quran reading and memorization'}
          </p>
        </div>

        {stats && (
          <div className=\"grid grid-cols-1 md:grid-cols-4 gap-6 mb-8\">
            <div className=\"bg-gradient-to-br from-primary to-primary/80 text-white rounded-2xl p-6 shadow-lg\">
              <div className=\"flex items-center gap-3 mb-3\">
                <div className=\"w-12 h-12 bg-white/20 rounded-full flex items-center justify-center\">
                  <Book className=\"w-6 h-6\" />
                </div>
                <p className=\"text-sm opacity-90\">
                  {lang === 'hr' ? 'Juzovi' : 'Juz'}
                </p>
              </div>
              <p className=\"text-4xl font-heading font-bold mb-1\" data-testid=\"juz-completed\">
                {stats.juz_completed}/30
              </p>
              <p className=\"text-sm opacity-90\">
                {stats.completion_percentage}%
              </p>
            </div>

            <div className=\"bg-gradient-to-br from-accent to-accent/80 text-white rounded-2xl p-6 shadow-lg\">
              <div className=\"flex items-center gap-3 mb-3\">
                <div className=\"w-12 h-12 bg-white/20 rounded-full flex items-center justify-center\">
                  <CheckCircle className=\"w-6 h-6\" />
                </div>
                <p className=\"text-sm opacity-90\">
                  {lang === 'hr' ? 'Sure pročitane' : 'Surahs Read'}
                </p>
              </div>
              <p className=\"text-4xl font-heading font-bold mb-1\" data-testid=\"surahs-read\">
                {stats.surahs_read}/114
              </p>
            </div>

            <div className=\"bg-gradient-to-br from-purple-500 to-purple-600 text-white rounded-2xl p-6 shadow-lg\">
              <div className=\"flex items-center gap-3 mb-3\">
                <div className=\"w-12 h-12 bg-white/20 rounded-full flex items-center justify-center\">
                  <TrendingUp className=\"w-6 h-6\" />
                </div>
                <p className=\"text-sm opacity-90\">
                  {lang === 'hr' ? 'Nauči (Hifz)' : 'Memorized'}
                </p>
              </div>
              <p className=\"text-4xl font-heading font-bold mb-1\" data-testid=\"surahs-memorized\">
                {stats.surahs_memorized}
              </p>
              <p className=\"text-sm opacity-90\">
                {lang === 'hr'
                  ? `${stats.surahs_memorizing} u tijeku`
                  : `${stats.surahs_memorizing} in progress`}
              </p>
            </div>

            <div className=\"bg-gradient-to-br from-orange-400 to-orange-500 text-white rounded-2xl p-6 shadow-lg\">
              <div className=\"flex items-center gap-3 mb-3\">
                <div className=\"w-12 h-12 bg-white/20 rounded-full flex items-center justify-center\">
                  <Flame className=\"w-6 h-6\" />
                </div>
                <p className=\"text-sm opacity-90\">
                  {lang === 'hr' ? 'Niz čitanja' : 'Reading Streak'}
                </p>
              </div>
              <p className=\"text-4xl font-heading font-bold mb-1\" data-testid=\"reading-streak\">
                {stats.reading_streak}
              </p>
              <p className=\"text-sm opacity-90\">
                {lang === 'hr' ? 'dana' : 'days'}
              </p>
            </div>
          </div>
        )}

        <div className=\"bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-2xl p-6 shadow-card\">
          <h2 className=\"text-2xl font-heading font-semibold text-[#292524] mb-6\">
            {lang === 'hr' ? 'Juz po Juz (30 Juzova)' : 'Juz by Juz (30 Parts)'}
          </h2>

          <div className=\"grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 lg:grid-cols-6 gap-4\">
            {juzProgress.map((juz) => (
              <button
                key={juz.juz_number}
                onClick={() => toggleJuz(juz.juz_number, juz.completed)}
                disabled={loading}
                data-testid={`juz-${juz.juz_number}`}
                className={`p-6 rounded-xl border-2 transition-all hover:shadow-md active:scale-95 disabled:opacity-50 ${
                  juz.completed
                    ? 'bg-primary/10 border-primary'
                    : 'bg-white border-stone-200 hover:border-primary/50'
                }`}
              >
                <div className=\"flex flex-col items-center gap-2\">
                  {juz.completed ? (
                    <CheckCircle className=\"w-8 h-8 text-primary\" />
                  ) : (
                    <Circle className=\"w-8 h-8 text-stone-300\" />
                  )}
                  <span className=\"font-heading font-semibold text-lg text-[#292524]\">
                    {lang === 'hr' ? `Juz ${juz.juz_number}` : `Juz ${juz.juz_number}`}
                  </span>
                  {juz.completion_date && (
                    <span className=\"text-xs text-[#57534E]\">
                      {new Date(juz.completion_date).toLocaleDateString()}
                    </span>
                  )}
                </div>
              </button>
            ))}
          </div>
        </div>

        {stats && stats.juz_completed === 30 && (
          <div className=\"mt-8 bg-gradient-to-r from-primary/10 to-accent/10 border-2 border-primary rounded-2xl p-8 text-center\">
            <div className=\"text-6xl mb-4\">🎉</div>
            <h3 className=\"text-2xl font-heading font-bold text-[#292524] mb-2\">
              {lang === 'hr' ? 'Mubarak! Hatmul Kur\\'an!' : 'Congratulations! Khatmul Quran!'}
            </h3>
            <p className=\"text-[#57534E] font-body\">
              {lang === 'hr'
                ? 'Završio si čitanje cijelog Kur\\'ana! Neka Allah prihvati tvoj trud.'
                : 'You have completed reading the entire Quran! May Allah accept your efforts.'}
            </p>
          </div>
        )}
      </div>
    </Layout>
  );
}
