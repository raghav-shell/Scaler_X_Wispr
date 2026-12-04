import { useState } from "react";
import { ChevronDown, ChevronRight, Menu, ShoppingCart } from "lucide-react";
import { brand } from "../../brand";

const LINKS = [
  { id: "home", label: "Home" },
  { id: "features", label: "How it works" },
  { id: "about", label: "Languages" },
  { id: "pages", label: "Desk" },
] as const;

function Logo() {
  const petals = Array.from({ length: 8 }, (_, i) => {
    const angle = (i * Math.PI) / 4;
    return {
      cx: 16 + 10 * Math.cos(angle),
      cy: 16 + 10 * Math.sin(angle),
    };
  });
  return (
    <svg viewBox="0 0 32 32" className="w-7 h-7 sm:w-8 sm:h-8" aria-hidden="true">
      {petals.map((petal, i) => (
        <circle key={i} cx={petal.cx} cy={petal.cy} r={3.5} fill="#ef4d23" />
      ))}
      <circle cx={16} cy={16} r={3.5} fill="#ef4d23" />
    </svg>
  );
}

type NavbarProps = {
  onEarlyAccess: () => void;
  onHome: () => void;
  onNavigate?: (id: string) => void;
};

export function Navbar({ onEarlyAccess, onHome, onNavigate }: NavbarProps) {
  const [open, setOpen] = useState(false);

  const go = (id: string) => {
    setOpen(false);
    if (id === "home") onHome();
    else onNavigate?.(id);
  };

  return (
    <div className="flex justify-center pt-4 sm:pt-6 px-3 sm:px-4">
      <div className="bg-white rounded-full shadow-sm border border-neutral-200 pl-2 pr-2 py-2 w-full max-w-[760px] relative flex items-center gap-2">
        <button type="button" onClick={onHome} className="shrink-0" aria-label={brand.productName}>
          <Logo />
        </button>

        <nav className="hidden md:flex items-center gap-6 text-[14px] ml-4">
          <button type="button" onClick={() => go("home")} className="inline-flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full bg-black" />
            Home
          </button>
          <button type="button" onClick={() => go("features")}>
            How it works
          </button>
          <button type="button" onClick={() => go("about")}>
            Languages
          </button>
          <button type="button" onClick={() => go("pages")} className="inline-flex items-center gap-1 text-[#ef4d23]">
            Desk
            <ChevronDown className="w-3.5 h-3.5" />
          </button>
        </nav>

        <div className="ml-auto flex items-center gap-1 sm:gap-2">
          <button type="button" className="hidden md:inline-flex p-2" aria-label="Cart">
            <ShoppingCart className="w-5 h-5" />
          </button>
          <button
            type="button"
            onClick={onEarlyAccess}
            className="inline-flex items-center gap-2 bg-[#ef4d23] text-white rounded-full pl-3 sm:pl-4 pr-1.5 py-1.5 text-[14px]"
          >
            <span className="hidden sm:inline">Start a case</span>
            <span className="sm:hidden">Start</span>
            <span className="w-6 h-6 rounded-full bg-white/20 inline-flex items-center justify-center">
              <ChevronRight className="w-4 h-4" />
            </span>
          </button>
          <button
            type="button"
            className="md:hidden inline-flex p-2"
            aria-label="Menu"
            aria-expanded={open}
            onClick={() => setOpen((value) => !value)}
          >
            <Menu className="w-5 h-5" />
          </button>
        </div>

        {open ? (
          <div className="absolute top-full left-2 right-2 mt-2 bg-white rounded-2xl shadow-lg border border-neutral-200 p-3 z-20 md:hidden">
            <div className="flex flex-col">
              {LINKS.map((link) => (
                <button
                  key={link.id}
                  type="button"
                  onClick={() => go(link.id)}
                  className={`flex items-center gap-2 rounded-xl px-3 py-3 text-left text-[14px] ${link.id === "pages" ? "text-[#ef4d23]" : ""}`}
                >
                  {link.id === "home" ? <span className="w-1.5 h-1.5 rounded-full bg-black" /> : null}
                  {link.label}
                  {link.id === "pages" ? <ChevronDown className="w-3.5 h-3.5" /> : null}
                </button>
              ))}
            </div>
          </div>
        ) : null}
      </div>
    </div>
  );
}
