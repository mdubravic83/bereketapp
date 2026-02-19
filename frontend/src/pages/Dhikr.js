import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import Layout from '../components/Layout';
import axios from 'axios';
import { Sparkles as SparklesIcon, RotateCcw } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export default function Dhikr({ user }) {
  const { t } = useTranslation();
  const [dhikrCount, setDhikrCount] = useState(null);
  const [incrementing, setIncrementing] = useState(false);

  useEffect(() => {
    fetchDhikr();
  }, []);

  const fetchDhikr = async () => {
    try {
      const response = await axios.get(`${API}/dhikr/today`, {
        withCredentials: true,
      });
      setDhikrCount(response.data);
    } catch (error) {
      console.error('Error fetching dhikr:', error);
    }
  };

  const incrementDhikr = async (amount = 1) => {
    setIncrementing(true);
    try {
      const response = await axios.post(
        `${API}/dhikr/increment`,
        { increment: amount },
        { withCredentials: true }
      );
      setDhikrCount(response.data);
    } catch (error) {
      console.error('Error incrementing dhikr:', error);
    } finally {
      setIncrementing(false);
    }
  };

  return (
    <Layout user={user}>
      <div className="max-w-4xl mx-auto px-6 py-8 md:py-12">
        <div
          className="mb-8 relative rounded-2xl overflow-hidden"
          style={{
            backgroundImage:
              'url(https://images.pexels.com/photos/36160369/pexels-photo-36160369.jpeg)',
            backgroundSize: 'cover',
            backgroundPosition: 'center',
            minHeight: '200px',
          }}
        >
          <div className="absolute inset-0 bg-gradient-to-r from-[#292524]/80 to-[#292524]/40 backdrop-blur-sm"></div>
          <div className="relative z-10 p-8">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-12 h-12 bg-white/20 backdrop-blur-sm rounded-full flex items-center justify-center">
                <SparklesIcon className="w-6 h-6 text-white" />
              </div>
              <h1 className="text-3xl md:text-4xl font-heading font-bold text-white">
                {t('dhikr_counter')}
              </h1>
            </div>
            <p className="text-white/90 font-body">
              Count your remembrance of Allah
            </p>
          </div>
        </div>

        <div className="bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-2xl p-12 shadow-card text-center mb-8">
          <div
            className="text-8xl font-heading font-bold text-primary mb-6"
            data-testid="dhikr-count"
          >
            {dhikrCount?.count || 0}
          </div>
          <p className="text-lg text-[#57534E] font-body mb-8">
            {t('today')}'s Count
          </p>

          <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
            <button
              onClick={() => incrementDhikr(1)}
              disabled={incrementing}
              data-testid="increment-dhikr-1"
              className="counter-button w-full sm:w-auto px-12 py-6 bg-primary text-white rounded-full font-heading font-semibold text-xl hover:bg-primary/90 transition-all active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed shadow-lg"
            >
              +1
            </button>
            <button
              onClick={() => incrementDhikr(33)}
              disabled={incrementing}
              data-testid="increment-dhikr-33"
              className="counter-button w-full sm:w-auto px-12 py-6 bg-accent text-white rounded-full font-heading font-semibold text-xl hover:bg-accent/90 transition-all active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed shadow-lg"
            >
              +33
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-xl p-6 shadow-card">
            <h3 className="font-heading font-semibold text-lg text-[#292524] mb-3">
              Subhanallah
            </h3>
            <p className="text-sm text-[#57534E] font-body mb-2">
              Glory be to Allah
            </p>
            <p className="font-arabic text-2xl text-primary">
              سُبْحَانَ الله
            </p>
          </div>

          <div className="bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-xl p-6 shadow-card">
            <h3 className="font-heading font-semibold text-lg text-[#292524] mb-3">
              Alhamdulillah
            </h3>
            <p className="text-sm text-[#57534E] font-body mb-2">
              All praise is due to Allah
            </p>
            <p className="font-arabic text-2xl text-primary">
              الْحَمْدُ لِله
            </p>
          </div>

          <div className="bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-xl p-6 shadow-card">
            <h3 className="font-heading font-semibold text-lg text-[#292524] mb-3">
              Allahu Akbar
            </h3>
            <p className="text-sm text-[#57534E] font-body mb-2">
              Allah is the Greatest
            </p>
            <p className="font-arabic text-2xl text-primary">
              اللهُ أَكْبَر
            </p>
          </div>
        </div>

        <div className="mt-8 bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-2xl p-6 shadow-card">
          <h3 className="font-heading font-semibold text-lg text-[#292524] mb-4">
            Quick Tips
          </h3>
          <ul className="space-y-2 text-sm text-[#57534E] font-body">
            <li className="flex items-start gap-2">
              <span className="text-accent mt-1">•</span>
              <span>Say Subhanallah 33 times after each prayer</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="text-accent mt-1">•</span>
              <span>Say Alhamdulillah 33 times after each prayer</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="text-accent mt-1">•</span>
              <span>Say Allahu Akbar 34 times after each prayer</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="text-accent mt-1">•</span>
              <span>
                Dhikr is one of the easiest forms of worship to earn rewards
              </span>
            </li>
          </ul>
        </div>
      </div>
    </Layout>
  );
}