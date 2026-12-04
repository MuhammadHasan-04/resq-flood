import type { Copy, Language } from '../data/prototypeData';

type AppHeaderProps = {
  language: Language;
  setLanguage: (language: Language) => void;
  t: Copy;
};

export function AppHeader({ language, setLanguage, t }: AppHeaderProps) {
  return (
    <header className="sticky top-0 z-20 border-b border-[#0b2f18] bg-white">
      <div className="gov-alert-strip">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-2 px-4 py-2 sm:px-6">
          <span>Prototype operations desk</span>
          <span>NDMA helpline: 051-111-157-157 | Sindh flood helpline: 1080</span>
        </div>
      </div>
      <div className="gov-header-main">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 py-3 sm:px-6">
          <div className="flex items-center gap-3">
            <div className="grid h-11 w-11 place-items-center rounded-md border border-[#d7c46a] bg-[#01411c] text-sm font-bold text-white">
              RF
            </div>
            <div>
              <h1 className="text-lg font-semibold leading-tight text-white">{t.title}</h1>
              <p className="text-xs text-[#d9eadf]">{t.subtitle}</p>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded-md border border-[#d7c46a] bg-[#fff8d7] px-3 py-2 text-xs font-bold text-[#5f4700]">
              {t.prototype}: {t.demo}
            </span>
            <button
              className="rounded-md border border-[#d7c46a] bg-white px-3 py-2 text-sm font-semibold text-[#01411c]"
              onClick={() => setLanguage(language === 'en' ? 'ur' : 'en')}
            >
              {language === 'en' ? 'Urdu' : 'English'}
            </button>
          </div>
        </div>
      </div>
    </header>
  );
}
