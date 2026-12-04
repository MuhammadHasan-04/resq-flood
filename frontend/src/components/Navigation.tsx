import { navItems } from '../data/prototypeData';
import type { PageId } from '../data/prototypeData';

type NavigationProps = {
  activePage: PageId;
  setActivePage: (page: PageId) => void;
};

export function Navigation({ activePage, setActivePage }: NavigationProps) {
  return (
    <nav className="app-nav" aria-label="Primary navigation">
      {navItems.map((item) => (
        <button
          key={item.id}
          className={activePage === item.id ? 'nav-button active' : 'nav-button'}
          onClick={() => setActivePage(item.id)}
        >
          {item.label}
        </button>
      ))}
    </nav>
  );
}
