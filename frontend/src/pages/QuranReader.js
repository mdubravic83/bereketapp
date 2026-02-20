import { useState, useEffect, useRef } from 'react';
import { useTranslation } from 'react-i18next';
import Layout from '../components/Layout';
import axios from 'axios';
import { 
  Book, ChevronLeft, ChevronRight, Play, Pause, 
  Settings, Eye, EyeOff, BookOpen, Check, BookMarked,
  Volume2, Headphones, Type
} from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const READING_MODES = {
  ayah: { label_en: 'Single Ayah', label_hr: 'Jedan ajet' },
  custom: { label_en: 'Multiple Ayahs', label_hr: 'Više ajeta' },
  surah: { label_en: 'Full Surah', label_hr: 'Cijela sura' },
};

const FONT_STYLES = {
  uthmani: { name: 'Uthmani (Medina)', className: 'font-uthmani' },
  indopak: { name: 'IndoPak', className: 'font-indopak' },
  simple: { name: 'Simple Arabic', className: 'font-arabic' },
};

export default function QuranReader({ user }) {
  const { i18n } = useTranslation();
  const lang = i18n.language;
  const audioRef = useRef(null);

  // Surah data
  const [surahs, setSurahs] = useState([]);
  const [selectedSura, setSelectedSura] = useState(1);
  const [selectedAya, setSelectedAya] = useState(1);
  
  // Content
  const [ayahData, setAyahData] = useState(null);
  const [multipleAyahs, setMultipleAyahs] = useState(null);
  const [loading, setLoading] = useState(false);
  
  // Preferences
  const [preferences, setPreferences] = useState({
    preferred_reciter: 'ar.alafasy',
    show_translation: true,
    show_arabic: true,
    reading_mode: 'ayah',
    ayahs_per_view: 5,
    arabic_font_style: 'uthmani',
  });
  const [showSettings, setShowSettings] = useState(false);
  
  // Reciters
  const [reciters, setReciters] = useState([]);
  
  // Audio
  const [audioUrl, setAudioUrl] = useState(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [audioLoading, setAudioLoading] = useState(false);
  
  // Progress tracking
  const [surahProgress, setSurahProgress] = useState({ read_ayahs: [], memorized_ayahs: [] });
  const [listenedToday, setListenedToday] = useState([]);
  const [markingProgress, setMarkingProgress] = useState(false);

  useEffect(() => {
    fetchSurahs();
    fetchReciters();
    fetchPreferences();
    fetchListenedToday();
  }, []);

  useEffect(() => {
    if (surahs.length > 0) {
      fetchContent();
      fetchSurahProgress();
    }
  }, [selectedSura, selectedAya, preferences.reading_mode, preferences.ayahs_per_view, surahs]);

  const fetchSurahs = async () => {
    try {
      const response = await axios.get(`${API}/quran/surahs-info`, { withCredentials: true });
      setSurahs(response.data);
    } catch (error) {
      console.error('Error fetching surahs:', error);
    }
  };

  const fetchReciters = async () => {
    try {
      const response = await axios.get(`${API}/quran/reciters`, { withCredentials: true });
      setReciters(response.data);
    } catch (error) {
      console.error('Error fetching reciters:', error);
    }
  };

  const fetchPreferences = async () => {
    try {
      const response = await axios.get(`${API}/quran/preferences`, { withCredentials: true });
      setPreferences(prev => ({ ...prev, ...response.data }));
      if (response.data.last_surah) setSelectedSura(response.data.last_surah);
      if (response.data.last_ayah) setSelectedAya(response.data.last_ayah);
    } catch (error) {
      console.error('Error fetching preferences:', error);
    }
  };

  const fetchListenedToday = async () => {
    try {
      const response = await axios.get(`${API}/quran/listened-today`, { withCredentials: true });
      setListenedToday(response.data.listened_ayahs || []);
    } catch (error) {
      console.error('Error fetching listened:', error);
    }
  };

  const savePreferences = async (updates) => {
    try {
      await axios.post(`${API}/quran/preferences`, updates, { withCredentials: true });
      setPreferences(prev => ({ ...prev, ...updates }));
    } catch (error) {
      console.error('Error saving preferences:', error);
    }
  };

  const fetchContent = async () => {
    setLoading(true);
    try {
      if (preferences.reading_mode === 'ayah') {
        const response = await axios.get(
          `${API}/quran/ayah-translation/${selectedSura}/${selectedAya}`,
          { params: { language: 'bosnian' }, withCredentials: true }
        );
        setAyahData(response.data);
        setMultipleAyahs(null);
      } else {
        const count = preferences.reading_mode === 'surah' ? 300 : preferences.ayahs_per_view;
        const response = await axios.get(
          `${API}/quran/ayahs/${selectedSura}`,
          { 
            params: { start_ayah: selectedAya, count, language: 'bosnian' },
            withCredentials: true 
          }
        );
        setMultipleAyahs(response.data);
        setAyahData(null);
      }
    } catch (error) {
      console.error('Error fetching content:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchSurahProgress = async () => {
    try {
      const response = await axios.get(
        `${API}/quran/reading-progress/surah/${selectedSura}`,
        { withCredentials: true }
      );
      setSurahProgress(response.data);
    } catch (error) {
      console.error('Error fetching progress:', error);
    }
  };

  const fetchAudio = async (surah, ayah) => {
    // Check if Aziz Alili selected - no audio API available
    if (preferences.preferred_reciter === 'aziz_alili') {
      return null;
    }
    
    setAudioLoading(true);
    try {
      const response = await axios.get(
        `${API}/quran/audio/${preferences.preferred_reciter}/${surah}/${ayah}`,
        { withCredentials: true }
      );
      setAudioUrl(response.data.audio_url);
      return response.data.audio_url;
    } catch (error) {
      console.error('Error fetching audio:', error);
      return null;
    } finally {
      setAudioLoading(false);
    }
  };

  const toggleAudio = async () => {
    if (isPlaying) {
      audioRef.current?.pause();
      setIsPlaying(false);
    } else {
      if (!audioUrl) {
        const url = await fetchAudio(selectedSura, selectedAya);
        if (!url) return;
      }
      audioRef.current?.play();
      setIsPlaying(true);
    }
  };

  const logListened = async () => {
    try {
      await axios.post(`${API}/quran/listened`, {
        surah_number: selectedSura,
        ayah_number: selectedAya,
        reciter_id: preferences.preferred_reciter
      }, { withCredentials: true });
      fetchListenedToday();
    } catch (error) {
      console.error('Error logging listened:', error);
    }
  };

  useEffect(() => {
    if (audioUrl && audioRef.current) {
      audioRef.current.src = audioUrl;
      if (isPlaying) {
        audioRef.current.play();
      }
    }
  }, [audioUrl]);

  const handleAudioEnded = () => {
    setIsPlaying(false);
    logListened();
    
    // Auto-advance to next ayah in single ayah mode
    if (preferences.reading_mode === 'ayah') {
      handleNext();
    }
  };

  const handleNext = () => {
    const currentSurah = surahs.find(s => s.number === selectedSura);
    if (!currentSurah) return;

    setAudioUrl(null);
    setIsPlaying(false);

    if (preferences.reading_mode === 'ayah') {
      if (selectedAya < currentSurah.total_ayahs) {
        setSelectedAya(selectedAya + 1);
      } else if (selectedSura < 114) {
        setSelectedSura(selectedSura + 1);
        setSelectedAya(1);
      }
    } else if (preferences.reading_mode === 'custom') {
      const nextStart = selectedAya + preferences.ayahs_per_view;
      if (nextStart <= currentSurah.total_ayahs) {
        setSelectedAya(nextStart);
      } else if (selectedSura < 114) {
        setSelectedSura(selectedSura + 1);
        setSelectedAya(1);
      }
    } else {
      if (selectedSura < 114) {
        setSelectedSura(selectedSura + 1);
        setSelectedAya(1);
      }
    }
  };

  const handlePrevious = () => {
    setAudioUrl(null);
    setIsPlaying(false);

    if (preferences.reading_mode === 'ayah') {
      if (selectedAya > 1) {
        setSelectedAya(selectedAya - 1);
      } else if (selectedSura > 1) {
        const prevSurah = surahs.find(s => s.number === selectedSura - 1);
        setSelectedSura(selectedSura - 1);
        setSelectedAya(prevSurah?.total_ayahs || 1);
      }
    } else if (preferences.reading_mode === 'custom') {
      const prevStart = selectedAya - preferences.ayahs_per_view;
      if (prevStart >= 1) {
        setSelectedAya(prevStart);
      } else if (selectedSura > 1) {
        setSelectedSura(selectedSura - 1);
        setSelectedAya(1);
      }
    } else {
      if (selectedSura > 1) {
        setSelectedSura(selectedSura - 1);
        setSelectedAya(1);
      }
    }
  };

  const markAsRead = async (startAyah, endAyah, isMemorized = false) => {
    setMarkingProgress(true);
    try {
      await axios.post(`${API}/quran/reading-progress`, {
        surah_number: selectedSura,
        ayah_start: startAyah,
        ayah_end: endAyah,
        is_memorized: isMemorized
      }, { withCredentials: true });
      
      await fetchSurahProgress();
    } catch (error) {
      console.error('Error marking progress:', error);
    } finally {
      setMarkingProgress(false);
    }
  };

  const isAyahListened = (surah, ayah) => {
    return listenedToday.some(l => l.surah === surah && l.ayah === ayah);
  };

  const currentSurah = surahs.find(s => s.number === selectedSura);
  const fontClass = FONT_STYLES[preferences.arabic_font_style]?.className || 'font-arabic';

  return (
    <Layout user={user}>
      <div className="max-w-4xl mx-auto px-6 py-8 md:py-12">
        {/* Header */}
        <div className="mb-8 flex items-center justify-between">
          <div>
            <h1 className="text-3xl md:text-4xl font-heading font-bold text-[#292524] mb-2">
              {lang === 'hr' ? 'Kuran' : 'Quran Reader'}
            </h1>
            <p className="text-[#57534E] font-body">
              {lang === 'hr' ? 'Čitaj i slušaj Kuran' : 'Read and listen to Quran'}
            </p>
          </div>
          <button
            onClick={() => setShowSettings(!showSettings)}
            data-testid="settings-toggle"
            className="p-3 bg-white border border-stone-200 rounded-xl hover:bg-stone-50 transition-all"
          >
            <Settings className="w-5 h-5 text-[#57534E]" />
          </button>
        </div>

        {/* Settings Panel */}
        {showSettings && (
          <div className="bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-2xl p-6 shadow-card mb-6">
            <h2 className="text-lg font-heading font-semibold text-[#292524] mb-4">
              {lang === 'hr' ? 'Postavke' : 'Settings'}
            </h2>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Reading Mode */}
              <div>
                <label className="block text-sm font-medium text-[#292524] mb-2">
                  {lang === 'hr' ? 'Način čitanja' : 'Reading Mode'}
                </label>
                <div className="flex gap-2">
                  {Object.entries(READING_MODES).map(([mode, labels]) => (
                    <button
                      key={mode}
                      onClick={() => savePreferences({ reading_mode: mode })}
                      data-testid={`mode-${mode}`}
                      className={`px-3 py-2 rounded-lg text-sm font-medium transition-all ${
                        preferences.reading_mode === mode
                          ? 'bg-primary text-white'
                          : 'bg-stone-100 text-[#57534E] hover:bg-stone-200'
                      }`}
                    >
                      {lang === 'hr' ? labels.label_hr : labels.label_en}
                    </button>
                  ))}
                </div>
              </div>

              {/* Ayahs per view */}
              {preferences.reading_mode === 'custom' && (
                <div>
                  <label className="block text-sm font-medium text-[#292524] mb-2">
                    {lang === 'hr' ? 'Broj ajeta' : 'Ayahs per view'}
                  </label>
                  <select
                    value={preferences.ayahs_per_view}
                    onChange={(e) => savePreferences({ ayahs_per_view: parseInt(e.target.value) })}
                    data-testid="ayahs-per-view"
                    className="w-full px-4 py-2 bg-white border border-stone-200 rounded-lg"
                  >
                    {[3, 5, 10, 15, 20].map(n => (
                      <option key={n} value={n}>{n} {lang === 'hr' ? 'ajeta' : 'ayahs'}</option>
                    ))}
                  </select>
                </div>
              )}

              {/* Show/Hide toggles */}
              <div>
                <label className="block text-sm font-medium text-[#292524] mb-2">
                  {lang === 'hr' ? 'Prikaz' : 'Display'}
                </label>
                <div className="flex gap-3">
                  <button
                    onClick={() => savePreferences({ show_arabic: !preferences.show_arabic })}
                    data-testid="toggle-arabic"
                    className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-all ${
                      preferences.show_arabic
                        ? 'bg-primary/10 text-primary'
                        : 'bg-stone-100 text-[#57534E]'
                    }`}
                  >
                    {preferences.show_arabic ? <Eye className="w-4 h-4" /> : <EyeOff className="w-4 h-4" />}
                    {lang === 'hr' ? 'Arapski' : 'Arabic'}
                  </button>
                  <button
                    onClick={() => savePreferences({ show_translation: !preferences.show_translation })}
                    data-testid="toggle-translation"
                    className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-all ${
                      preferences.show_translation
                        ? 'bg-primary/10 text-primary'
                        : 'bg-stone-100 text-[#57534E]'
                    }`}
                  >
                    {preferences.show_translation ? <Eye className="w-4 h-4" /> : <EyeOff className="w-4 h-4" />}
                    {lang === 'hr' ? 'Prijevod' : 'Translation'}
                  </button>
                </div>
              </div>

              {/* Arabic Font Style */}
              <div>
                <label className="block text-sm font-medium text-[#292524] mb-2 flex items-center gap-2">
                  <Type className="w-4 h-4" />
                  {lang === 'hr' ? 'Stil pisanja' : 'Arabic Font Style'}
                </label>
                <select
                  value={preferences.arabic_font_style}
                  onChange={(e) => savePreferences({ arabic_font_style: e.target.value })}
                  data-testid="font-style-select"
                  className="w-full px-4 py-2 bg-white border border-stone-200 rounded-lg"
                >
                  {Object.entries(FONT_STYLES).map(([id, style]) => (
                    <option key={id} value={id}>{style.name}</option>
                  ))}
                </select>
              </div>

              {/* Reciter Selection */}
              <div className="md:col-span-2">
                <label className="block text-sm font-medium text-[#292524] mb-2 flex items-center gap-2">
                  <Headphones className="w-4 h-4" />
                  {lang === 'hr' ? 'Učač (Kari)' : 'Reciter (Qari)'}
                </label>
                <select
                  value={preferences.preferred_reciter}
                  onChange={(e) => {
                    savePreferences({ preferred_reciter: e.target.value });
                    setAudioUrl(null);
                    setIsPlaying(false);
                  }}
                  data-testid="reciter-select"
                  className="w-full px-4 py-2 bg-white border border-stone-200 rounded-lg"
                >
                  {reciters.map(reciter => (
                    <option key={reciter.id} value={reciter.id}>
                      {reciter.name} - {reciter.name_ar} {reciter.is_bosnian ? '(Bošnjački)' : ''}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </div>
        )}

        {/* Surah/Ayah Selector */}
        <div className="bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-2xl p-6 shadow-card mb-6">
          <div className="flex flex-col md:flex-row gap-4">
            <select
              value={selectedSura}
              onChange={(e) => {
                setSelectedSura(parseInt(e.target.value));
                setSelectedAya(1);
                setAudioUrl(null);
                setIsPlaying(false);
              }}
              data-testid="surah-selector"
              className="flex-1 px-4 py-3 bg-white border border-stone-200 rounded-lg"
            >
              {surahs.map(surah => (
                <option key={surah.number} value={surah.number}>
                  {surah.number}. {surah.name} - {surah.name_arabic} ({surah.total_ayahs} {lang === 'hr' ? 'ajeta' : 'ayahs'})
                </option>
              ))}
            </select>

            {preferences.reading_mode !== 'surah' && currentSurah && (
              <input
                type="number"
                min="1"
                max={currentSurah.total_ayahs}
                value={selectedAya}
                onChange={(e) => {
                  setSelectedAya(parseInt(e.target.value) || 1);
                  setAudioUrl(null);
                  setIsPlaying(false);
                }}
                data-testid="ayah-input"
                className="w-32 px-4 py-3 bg-white border border-stone-200 rounded-lg"
                placeholder={lang === 'hr' ? 'Ajet' : 'Ayah'}
              />
            )}

            {/* Audio Controls */}
            {preferences.preferred_reciter !== 'aziz_alili' && (
              <div className="flex gap-2">
                <button
                  onClick={toggleAudio}
                  disabled={audioLoading}
                  data-testid="audio-toggle"
                  className={`p-3 rounded-lg transition-all ${
                    isPlaying
                      ? 'bg-primary text-white'
                      : 'bg-stone-100 text-[#57534E] hover:bg-stone-200'
                  }`}
                >
                  {audioLoading ? (
                    <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-current" />
                  ) : isPlaying ? (
                    <Pause className="w-5 h-5" />
                  ) : (
                    <Play className="w-5 h-5" />
                  )}
                </button>
              </div>
            )}
          </div>

          {/* Progress indicator */}
          <div className="mt-4 flex flex-wrap items-center gap-4 text-sm text-[#57534E]">
            <span className="flex items-center gap-1">
              <BookOpen className="w-4 h-4 text-primary" />
              {lang === 'hr' ? 'Pročitano:' : 'Read:'} {surahProgress.total_read || 0}
            </span>
            <span className="flex items-center gap-1">
              <BookMarked className="w-4 h-4 text-accent" />
              {lang === 'hr' ? 'Napamet:' : 'Memorized:'} {surahProgress.total_memorized || 0}
            </span>
            <span className="flex items-center gap-1">
              <Headphones className="w-4 h-4 text-blue-500" />
              {lang === 'hr' ? 'Preslušano danas:' : 'Listened today:'} {listenedToday.length}
            </span>
          </div>
        </div>

        {/* Content Display */}
        {loading ? (
          <div className="flex items-center justify-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary" />
          </div>
        ) : preferences.reading_mode === 'ayah' && ayahData ? (
          /* Single Ayah View */
          <div className="bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-2xl p-6 shadow-card">
            <div className="text-center mb-6">
              <h2 className="text-2xl font-heading font-bold text-[#292524] mb-1">
                {currentSurah?.name} - {currentSurah?.name_arabic}
              </h2>
              <p className="text-sm text-[#57534E]">
                {lang === 'hr' ? 'Ajet' : 'Ayah'} {ayahData.aya}
                {surahProgress.read_ayahs?.includes(ayahData.aya) && (
                  <span className="ml-2 text-primary">✓ {lang === 'hr' ? 'pročitano' : 'read'}</span>
                )}
                {surahProgress.memorized_ayahs?.includes(ayahData.aya) && (
                  <span className="ml-2 text-accent">★ {lang === 'hr' ? 'napamet' : 'memorized'}</span>
                )}
                {isAyahListened(selectedSura, ayahData.aya) && (
                  <span className="ml-2 text-blue-500">🎧 {lang === 'hr' ? 'preslušano' : 'listened'}</span>
                )}
              </p>
            </div>

            {preferences.show_arabic && ayahData.arabic_text && (
              <div className="bg-primary/5 rounded-xl p-6 text-center mb-6">
                <p className={`text-3xl ${fontClass} leading-loose text-[#292524]`} dir="rtl">
                  {ayahData.arabic_text}
                </p>
              </div>
            )}

            {preferences.show_translation && (
              <div className="bg-white rounded-xl p-6 border-l-4 border-primary mb-6">
                <p className="text-lg text-[#292524] leading-relaxed">
                  {ayahData.translation}
                </p>
                {ayahData.translator_name && (
                  <p className="text-sm text-[#57534E] mt-4">— {ayahData.translator_name}</p>
                )}
              </div>
            )}

            {/* Mark Progress Buttons */}
            <div className="flex flex-wrap gap-3 mb-6">
              <button
                onClick={() => markAsRead(ayahData.aya, ayahData.aya, false)}
                disabled={markingProgress}
                data-testid="mark-read"
                className="flex items-center gap-2 px-4 py-2 bg-primary/10 text-primary rounded-lg font-medium hover:bg-primary/20 transition-all disabled:opacity-50"
              >
                <Check className="w-4 h-4" />
                {lang === 'hr' ? 'Pročitano' : 'Mark Read'}
              </button>
              <button
                onClick={() => markAsRead(ayahData.aya, ayahData.aya, true)}
                disabled={markingProgress}
                data-testid="mark-memorized"
                className="flex items-center gap-2 px-4 py-2 bg-accent/10 text-accent rounded-lg font-medium hover:bg-accent/20 transition-all disabled:opacity-50"
              >
                <BookMarked className="w-4 h-4" />
                {lang === 'hr' ? 'Napamet' : 'Memorized'}
              </button>
              {isAyahListened(selectedSura, ayahData.aya) && (
                <span className="flex items-center gap-2 px-4 py-2 bg-blue-50 text-blue-600 rounded-lg font-medium">
                  <Headphones className="w-4 h-4" />
                  {lang === 'hr' ? 'Proučeno' : 'Listened'}
                </span>
              )}
            </div>

            {/* Navigation */}
            <div className="flex items-center justify-between pt-6 border-t">
              <button
                onClick={handlePrevious}
                disabled={selectedSura === 1 && selectedAya === 1}
                data-testid="prev-btn"
                className="flex items-center gap-2 px-6 py-3 bg-stone-100 text-[#292524] rounded-full font-medium hover:bg-stone-200 transition-all disabled:opacity-50"
              >
                <ChevronLeft className="w-5 h-5" />
                {lang === 'hr' ? 'Prethodni' : 'Previous'}
              </button>
              <button
                onClick={handleNext}
                disabled={selectedSura === 114 && selectedAya === currentSurah?.total_ayahs}
                data-testid="next-btn"
                className="flex items-center gap-2 px-6 py-3 bg-primary text-white rounded-full font-medium hover:bg-primary/90 transition-all disabled:opacity-50"
              >
                {lang === 'hr' ? 'Sljedeći' : 'Next'}
                <ChevronRight className="w-5 h-5" />
              </button>
            </div>
          </div>
        ) : multipleAyahs ? (
          /* Multiple Ayahs View */
          <div className="bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-2xl p-6 shadow-card">
            <div className="text-center mb-6">
              <h2 className="text-2xl font-heading font-bold text-[#292524] mb-1">
                {multipleAyahs.sura_info?.name} - {multipleAyahs.sura_info?.name_arabic}
              </h2>
              <p className="text-sm text-[#57534E]">
                {lang === 'hr' ? 'Ajeti' : 'Ayahs'} {multipleAyahs.start_ayah} - {multipleAyahs.end_ayah}
              </p>
            </div>

            <div className="space-y-4 max-h-[600px] overflow-y-auto">
              {multipleAyahs.ayahs.map((ayah, index) => {
                const ayahNumber = multipleAyahs.start_ayah + index;
                const isRead = surahProgress.read_ayahs?.includes(ayahNumber);
                const isMemorized = surahProgress.memorized_ayahs?.includes(ayahNumber);
                const isListened = isAyahListened(selectedSura, ayahNumber);
                
                return (
                  <div
                    key={index}
                    className={`rounded-xl p-4 border-l-4 transition-all ${
                      isMemorized ? 'border-accent bg-accent/5' :
                      isRead ? 'border-primary bg-primary/5' :
                      isListened ? 'border-blue-400 bg-blue-50' :
                      'border-stone-200 bg-white hover:border-primary/50'
                    }`}
                  >
                    <div className="flex items-start gap-4">
                      <div className="flex-shrink-0 w-8 h-8 bg-primary rounded-full flex items-center justify-center text-white font-semibold text-sm">
                        {ayahNumber}
                      </div>
                      <div className="flex-1">
                        {preferences.show_arabic && ayah.arabic_text && (
                          <p className={`text-xl ${fontClass} leading-loose text-[#292524] mb-2`} dir="rtl">
                            {ayah.arabic_text}
                          </p>
                        )}
                        {preferences.show_translation && (
                          <p className="text-[#292524] leading-relaxed">
                            {ayah.translation}
                          </p>
                        )}
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Bulk Mark Progress */}
            <div className="flex flex-wrap gap-3 mt-6 pt-6 border-t">
              <button
                onClick={() => markAsRead(multipleAyahs.start_ayah, multipleAyahs.end_ayah, false)}
                disabled={markingProgress}
                data-testid="mark-all-read"
                className="flex items-center gap-2 px-4 py-2 bg-primary/10 text-primary rounded-lg font-medium hover:bg-primary/20 transition-all disabled:opacity-50"
              >
                <Check className="w-4 h-4" />
                {lang === 'hr' ? 'Označi sve pročitano' : 'Mark All Read'}
              </button>
              <button
                onClick={() => markAsRead(multipleAyahs.start_ayah, multipleAyahs.end_ayah, true)}
                disabled={markingProgress}
                data-testid="mark-all-memorized"
                className="flex items-center gap-2 px-4 py-2 bg-accent/10 text-accent rounded-lg font-medium hover:bg-accent/20 transition-all disabled:opacity-50"
              >
                <BookMarked className="w-4 h-4" />
                {lang === 'hr' ? 'Označi sve napamet' : 'Mark All Memorized'}
              </button>
            </div>

            {/* Navigation */}
            <div className="flex items-center justify-between mt-6 pt-6 border-t">
              <button
                onClick={handlePrevious}
                disabled={selectedSura === 1 && selectedAya === 1}
                data-testid="prev-btn"
                className="flex items-center gap-2 px-6 py-3 bg-stone-100 text-[#292524] rounded-full font-medium hover:bg-stone-200 transition-all disabled:opacity-50"
              >
                <ChevronLeft className="w-5 h-5" />
                {lang === 'hr' ? 'Prethodni' : 'Previous'}
              </button>
              <button
                onClick={handleNext}
                disabled={selectedSura === 114 && multipleAyahs.end_ayah >= currentSurah?.total_ayahs}
                data-testid="next-btn"
                className="flex items-center gap-2 px-6 py-3 bg-primary text-white rounded-full font-medium hover:bg-primary/90 transition-all disabled:opacity-50"
              >
                {lang === 'hr' ? 'Sljedeći' : 'Next'}
                <ChevronRight className="w-5 h-5" />
              </button>
            </div>
          </div>
        ) : null}

        {/* Hidden Audio Element */}
        <audio
          ref={audioRef}
          onEnded={handleAudioEnded}
        />
      </div>
    </Layout>
  );
}
