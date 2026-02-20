import { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import Layout from '../components/Layout';
import axios from 'axios';
import { Book, ChevronLeft, ChevronRight, Bookmark } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export default function QuranReader({ user }) {
  const { t, i18n } = useTranslation();
  const [surahs, setSurahs] = useState([]);
  const [selectedSura, setSelectedSura] = useState(1);
  const [selectedAya, setSelectedAya] = useState(1);
  const [ayahData, setAyahData] = useState(null);
  const [surahData, setSurahData] = useState(null);
  const [viewMode, setViewMode] = useState('ayah'); // 'ayah' or 'surah'
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchSurahs();
  }, []);

  const fetchSurahs = async () => {
    try {
      const response = await axios.get(`${API}/quran/surahs-info`, {
        withCredentials: true,
      });
      setSurahs(response.data);
    } catch (error) {
      console.error('Error fetching surahs:', error);
    }
  };

  const fetchAyah = async () => {
    setLoading(true);
    try {
      const response = await axios.get(
        `${API}/quran/ayah-translation/${selectedSura}/${selectedAya}`,
        {
          params: { language: i18n.language === 'hr' ? 'croatian' : 'bosnian' },
          withCredentials: true,
        }
      );
      setAyahData(response.data);
    } catch (error) {
      console.error('Error fetching ayah:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchSurah = async () => {
    setLoading(true);
    try {
      const response = await axios.get(
        `${API}/quran/surah-translation/${selectedSura}`,
        {
          params: { language: i18n.language === 'hr' ? 'croatian' : 'bosnian' },
          withCredentials: true,
        }
      );
      setSurahData(response.data);
    } catch (error) {
      console.error('Error fetching surah:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleNext = () => {
    if (viewMode === 'ayah') {
      const currentSurah = surahs.find((s) => s.number === selectedSura);
      if (currentSurah && selectedAya < currentSurah.total_ayahs) {
        setSelectedAya(selectedAya + 1);
      } else if (selectedSura < 114) {
        setSelectedSura(selectedSura + 1);
        setSelectedAya(1);
      }
    } else {
      if (selectedSura < 114) {
        setSelectedSura(selectedSura + 1);
      }
    }
  };

  const handlePrevious = () => {
    if (viewMode === 'ayah') {
      if (selectedAya > 1) {
        setSelectedAya(selectedAya - 1);
      } else if (selectedSura > 1) {
        setSelectedSura(selectedSura - 1);
        const prevSurah = surahs.find((s) => s.number === selectedSura - 1);
        setSelectedAya(prevSurah ? prevSurah.total_ayahs : 1);
      }
    } else {
      if (selectedSura > 1) {
        setSelectedSura(selectedSura - 1);
      }
    }
  };

  useEffect(() => {
    if (viewMode === 'ayah') {
      fetchAyah();
    } else {
      fetchSurah();
    }
  }, [selectedSura, selectedAya, viewMode, i18n.language]);

  const lang = i18n.language;
  const currentSurah = surahs.find((s) => s.number === selectedSura);

  return (
    <Layout user={user}>
      <div className="max-w-4xl mx-auto px-6 py-8 md:py-12">
        <div className="mb-8">
          <h1 className="text-3xl md:text-4xl font-heading font-bold text-[#292524] mb-2">
            {lang === 'hr' ? 'Čitanje Kurana' : 'Quran Reader'}
          </h1>
          <p className="text-[#57534E] font-body">
            {lang === 'hr'
              ? 'Čitaj Kuran s prijevodom'
              : 'Read Quran with translation'}
          </p>
        </div>

        <div className="bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-2xl p-6 shadow-card mb-6">
          <div className="flex flex-col md:flex-row gap-4 mb-6">
            <select
              value={selectedSura}
              onChange={(e) => {
                setSelectedSura(parseInt(e.target.value));
                setSelectedAya(1);
              }}
              data-testid="surah-selector"
              className="flex-1 px-4 py-3 bg-white border border-stone-200 rounded-lg outline-none focus:border-primary focus:ring-2 focus:ring-primary/20 transition-all"
            >
              {surahs.map((surah) => (
                <option key={surah.number} value={surah.number}>
                  {surah.number}. {surah.name} - {surah.name_arabic} ({surah.total_ayahs}{' '}
                  {lang === 'hr' ? 'ajeta' : 'ayahs'})
                </option>
              ))}
            </select>

            {viewMode === 'ayah' && currentSurah && (
              <input
                type="number"
                min="1"
                max={currentSurah.total_ayahs}
                value={selectedAya}
                onChange={(e) => setSelectedAya(parseInt(e.target.value) || 1)}
                data-testid="aya-selector"
                className="w-32 px-4 py-3 bg-white border border-stone-200 rounded-lg outline-none focus:border-primary focus:ring-2 focus:ring-primary/20 transition-all"
                placeholder={lang === 'hr' ? 'Ajet' : 'Ayah'}
              />
            )}

            <div className="flex gap-2">
              <button
                onClick={() => setViewMode('ayah')}
                data-testid="view-ayah-mode"
                className={`px-4 py-3 rounded-lg font-medium transition-all ${
                  viewMode === 'ayah'
                    ? 'bg-primary text-white'
                    : 'bg-stone-100 text-[#292524] hover:bg-stone-200'
                }`}
              >
                {lang === 'hr' ? 'Ajet' : 'Ayah'}
              </button>
              <button
                onClick={() => setViewMode('surah')}
                data-testid="view-surah-mode"
                className={`px-4 py-3 rounded-lg font-medium transition-all ${
                  viewMode === 'surah'
                    ? 'bg-primary text-white'
                    : 'bg-stone-100 text-[#292524] hover:bg-stone-200'
                }`}
              >
                {lang === 'hr' ? 'Sura' : 'Surah'}
              </button>
            </div>
          </div>

          {loading ? (
            <div className="flex items-center justify-center py-12">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
            </div>
          ) : viewMode === 'ayah' && ayahData ? (
            <div className="space-y-6">
              <div className="text-center">
                <h2 className="text-2xl font-heading font-bold text-[#292524] mb-2">
                  {currentSurah?.name} - {currentSurah?.name_arabic}
                </h2>
                <p className="text-sm text-[#57534E]">
                  {lang === 'hr' ? 'Ajet' : 'Ayah'} {ayahData.aya}
                </p>
              </div>

              {ayahData.arabic_text && (
                <div className="bg-primary/5 rounded-xl p-6 text-center">
                  <p className="text-3xl font-arabic leading-loose text-[#292524]">
                    {ayahData.arabic_text}
                  </p>
                </div>
              )}

              <div className="bg-white rounded-xl p-6 border-l-4 border-primary">
                <p className="text-lg text-[#292524] leading-relaxed">
                  {ayahData.translation}
                </p>
                {ayahData.translator_name && (
                  <p className="text-sm text-[#57534E] mt-4">
                    — {ayahData.translator_name}
                  </p>
                )}
              </div>

              {ayahData.footnotes && (
                <div className="bg-accent/5 rounded-xl p-4">
                  <p className="text-sm text-[#57534E]">
                    <strong>{lang === 'hr' ? 'Bilješke:' : 'Footnotes:'}</strong>{' '}
                    {ayahData.footnotes}
                  </p>
                </div>
              )}

              <div className="flex items-center justify-between pt-6 border-t">
                <button
                  onClick={handlePrevious}
                  disabled={selectedSura === 1 && selectedAya === 1}
                  data-testid="previous-ayah"
                  className="flex items-center gap-2 px-6 py-3 bg-stone-100 text-[#292524] rounded-full font-medium hover:bg-stone-200 transition-all active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <ChevronLeft className="w-5 h-5" />
                  {lang === 'hr' ? 'Prethodni' : 'Previous'}
                </button>

                <button
                  onClick={handleNext}
                  disabled={selectedSura === 114 && selectedAya === currentSurah?.total_ayahs}
                  data-testid="next-ayah"
                  className="flex items-center gap-2 px-6 py-3 bg-primary text-white rounded-full font-medium hover:bg-primary/90 transition-all active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {lang === 'hr' ? 'Sljedeći' : 'Next'}
                  <ChevronRight className="w-5 h-5" />
                </button>
              </div>
            </div>
          ) : viewMode === 'surah' && surahData ? (
            <div className="space-y-6">
              <div className="text-center mb-6">
                <h2 className="text-2xl font-heading font-bold text-[#292524] mb-2">
                  {surahData.sura_info?.name} - {surahData.sura_info?.name_arabic}
                </h2>
                <p className="text-sm text-[#57534E]">
                  {surahData.sura_info?.total_ayahs} {lang === 'hr' ? 'ajeta' : 'ayahs'} •{' '}
                  {surahData.sura_info?.revelation_place}
                </p>
              </div>

              <div className="space-y-4 max-h-[600px] overflow-y-auto">
                {surahData.ayahs.map((ayah, index) => (
                  <div
                    key={index}
                    className="bg-white rounded-xl p-4 border-l-4 border-primary/30 hover:border-primary transition-all"
                  >
                    <div className="flex items-start gap-4">
                      <div className="flex-shrink-0 w-8 h-8 bg-primary rounded-full flex items-center justify-center text-white font-semibold text-sm">
                        {index + 1}
                      </div>
                      <div className="flex-1">
                        <p className="text-[#292524] leading-relaxed">{ayah.translation || ayah.text}</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              <div className="flex items-center justify-between pt-6 border-t">
                <button
                  onClick={handlePrevious}
                  disabled={selectedSura === 1}
                  data-testid="previous-surah"
                  className="flex items-center gap-2 px-6 py-3 bg-stone-100 text-[#292524] rounded-full font-medium hover:bg-stone-200 transition-all active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <ChevronLeft className="w-5 h-5" />
                  {lang === 'hr' ? 'Prethodna sura' : 'Previous Surah'}
                </button>

                <button
                  onClick={handleNext}
                  disabled={selectedSura === 114}
                  data-testid="next-surah"
                  className="flex items-center gap-2 px-6 py-3 bg-primary text-white rounded-full font-medium hover:bg-primary/90 transition-all active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {lang === 'hr' ? 'Sljedeća sura' : 'Next Surah'}
                  <ChevronRight className="w-5 h-5" />
                </button>
              </div>
            </div>
          ) : null}
        </div>
      </div>
    </Layout>
  );
}
