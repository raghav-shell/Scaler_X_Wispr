import { useEffect, useState } from "react";
import { ChevronRight } from "lucide-react";
import { brand } from "../brand";
import CaseApp from "../App";
import { Dashboard } from "./components/Dashboard";
import { DashboardPreview } from "./components/DashboardPreview";
import { Navbar } from "./components/Navbar";
import "../styles/fonts.css";

const VIDEO =
  "https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20260424_064411_9e9d7f84-9277-41f4-ab10-59172d89e6be.mp4";
const POSTER = "https://images.unsplash.com/photo-1557683316-973673baf926?w=1600&q=60";

export default function App() {
  const [page, setPage] = useState<"landing" | "desk" | "case">("landing");

  useEffect(() => {
    document.title = page === "case" ? brand.productName : page === "desk" ? `Desk — ${brand.productName}` : brand.productName;
  }, [page]);

  if (page === "case") return <CaseApp />;
  if (page === "desk") return <Dashboard onHome={() => setPage("landing")} onStart={() => setPage("case")} />;

  const openCase = () => setPage("case");
  const scrollTo = (id: string) => {
    if (id === "pages") {
      setPage("desk");
      return;
    }
    document.getElementById(id)?.scrollIntoView({ block: "start" });
  };

  return (
    <div className="min-h-screen w-full overflow-hidden bg-[#ededed] p-3 sm:p-4" style={{ fontFamily: "Inter, sans-serif" }}>
      <div className="relative w-full h-[calc(100vh-24px)] sm:h-[calc(100vh-32px)] overflow-hidden bg-[#d9d9d9] rounded-2xl sm:rounded-3xl">
        <video
          className="absolute inset-0 w-full h-full object-cover pointer-events-none"
          autoPlay
          loop
          muted
          playsInline
          preload="auto"
          disableRemotePlayback
          poster={POSTER}
          src={VIDEO}
          webkit-playsinline="true"
          x5-playsinline="true"
        />
        <div className="absolute inset-0 bg-white/10" />
        <div className="relative z-10">
          <Navbar onEarlyAccess={openCase} onHome={() => setPage("landing")} onNavigate={scrollTo} />
          <div className="flex flex-col items-center px-4 pt-10 sm:pt-16 pb-8 sm:pb-12 text-center">
            <p className="inline-flex items-center gap-2 bg-white rounded-full px-4 py-1.5 shadow-sm text-[13px]">
              <span className="w-1.5 h-1.5 rounded-full bg-[#ef4d23]" />
              {brand.productName}
            </p>
            <h1
              className="mt-5 sm:mt-6 max-w-4xl"
              style={{ fontSize: "clamp(36px, 8vw, 72px)", lineHeight: 1.05, fontWeight: 500, letterSpacing: "-0.02em" }}
            >
              Spoken in{" "}
              <span style={{ fontFamily: "'Instrument Serif', serif", fontStyle: "italic", fontWeight: 400 }}>
                your words
              </span>
              <br />
              printed for the counter
            </h1>
            <p id="about" className="mt-4 sm:mt-6 text-neutral-700 px-2" style={{ fontSize: "clamp(13px, 3.5vw, 16px)" }}>
              {brand.tagline}
            </p>
            <button
              type="button"
              onClick={openCase}
              className="mt-6 sm:mt-8 inline-flex items-center gap-3 bg-[#0b0f1a] text-white rounded-full pl-6 sm:pl-7 pr-2 py-2 sm:py-2.5 text-[14px]"
            >
              Get Started
              <span className="w-6 h-6 sm:w-7 sm:h-7 rounded-full bg-white/15 inline-flex items-center justify-center">
                <ChevronRight className="w-4 h-4" />
              </span>
            </button>
          </div>
          <div id="features">
            <DashboardPreview />
          </div>
        </div>
      </div>
    </div>
  );
}
