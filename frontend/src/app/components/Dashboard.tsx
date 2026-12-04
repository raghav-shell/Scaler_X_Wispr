import { useState } from "react";
import { ChevronDown, TrendingDown, TrendingUp, X } from "lucide-react";
import { brand } from "../../brand";
import { Gauge } from "./Gauge";
import { Navbar } from "./Navbar";

const SCHEMES = [
  { scheme: "Old-age pension", stop: "Not seeded to the bank", office: "The bank branch", papers: "Passbook, Aadhaar card" },
  { scheme: "Widow pension", stop: "Life certificate missing", office: "The bank or post office", papers: "Life certificate" },
  { scheme: "PM-KISAN", stop: "eKYC pending", office: "CSC or bank", papers: "Aadhaar, land papers" },
  { scheme: "LPG subsidy", stop: "Aadhaar not linked", office: "The distributor", papers: "Aadhaar, consumer number" },
];

type Metric = "impressions" | "clicks";
type VideoMetric = "clicks" | "starts";

export function Dashboard({ onHome, onStart }: { onHome: () => void; onStart: () => void }) {
  const [metric, setMetric] = useState<Metric>("clicks");
  const [videoMetric, setVideoMetric] = useState<VideoMetric>("clicks");
  const [monthTarget, setMonthTarget] = useState("Pension");
  const [yearTarget, setYearTarget] = useState("3 months");
  const [saved, setSaved] = useState(false);
  const [period, setPeriod] = useState("The person");
  const [compare, setCompare] = useState("Hindi");

  const clicksView = metric === "clicks";
  const headline = clicksView ? "Not seeded" : "17 causes";
  const gauge = clicksView ? 92 : 78;

  return (
    <div
      className="min-h-screen w-full bg-[#ededed] p-3 sm:p-4 text-[#0b0f1a]"
      style={{ fontFamily: "Inter, sans-serif" }}
    >
      <div className="relative w-full min-h-[calc(100vh-24px)] sm:min-h-[calc(100vh-32px)] overflow-hidden bg-[#d9d9d9] rounded-2xl sm:rounded-3xl flex flex-col">
        <Navbar onHome={onHome} onEarlyAccess={onStart} onNavigate={(id) => (id === "pages" ? onStart() : document.getElementById("desk")?.scrollIntoView({ block: "start" }))} />
        <div className="flex-1 overflow-y-auto px-3 sm:px-4 pb-8">
          <header className="mx-auto max-w-[880px] pt-6 sm:pt-8 text-center">
            <p className="inline-flex items-center gap-2 bg-white rounded-full px-4 py-1.5 shadow-sm text-[13px]">
              <span className="w-1.5 h-1.5 rounded-full bg-[#ef4d23]" />
              {brand.productName}
            </p>
            <h1
              className="mt-4"
              style={{ fontSize: "clamp(32px, 5vw, 48px)", lineHeight: 1.05, fontWeight: 500, letterSpacing: "-0.02em" }}
            >
              Case{" "}
              <span style={{ fontFamily: "'Instrument Serif', serif", fontStyle: "italic", fontWeight: 400 }}>
                desk
              </span>
            </h1>
            <p className="mt-3 text-neutral-700" style={{ fontSize: "clamp(13px, 3.5vw, 16px)" }}>
              {brand.taglineHi}
            </p>
          </header>

          <div id="desk" className="mt-8 bg-[#f5f2ee] rounded-3xl p-4 sm:p-6 w-full max-w-[880px] mx-auto">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 sm:gap-4">
              <article className="bg-white rounded-2xl p-5">
                <div className="flex items-baseline justify-between text-[13px]">
                  <span className="text-[#ef4d23]">{clicksView ? "Cause" : "Book"}</span>
                  <span className="text-neutral-500">{clicksView ? "Likely" : "Sourced"}</span>
                </div>
                <div className="mt-3 flex items-center gap-2 flex-wrap">
                  <span className="text-[28px] font-semibold leading-none">{headline}</span>
                  <span className="inline-flex items-center gap-1 bg-red-50 text-red-600 rounded-full px-2 py-0.5 text-[11px]">
                    <TrendingDown className="w-3 h-3" />
                    {clicksView ? "Pension stopped" : "Rules decide"}
                  </span>
                </div>
                <p className="mt-2 text-[12px] text-neutral-500">The bank must seed Aadhaar. Not the pension counter.</p>
                <p className="mt-4 text-center text-[13px]">Three questions, then the slip</p>
                <Gauge value={gauge} showLabels min="Ask" max="Slip" />
                <div className="bg-neutral-100 rounded-full p-1 flex text-[13px]">
                  <button
                    type="button"
                    onClick={() => setMetric("impressions")}
                    className={`flex-1 rounded-full py-1.5 ${metric === "impressions" ? "bg-white shadow" : "text-neutral-500"}`}
                  >
                    Hindi
                  </button>
                  <button
                    type="button"
                    onClick={() => setMetric("clicks")}
                    className={`flex-1 rounded-full py-1.5 ${metric === "clicks" ? "bg-white shadow" : "text-neutral-500"}`}
                  >
                    Kannada
                  </button>
                </div>
              </article>

              <article className="bg-white rounded-2xl p-5 flex flex-col gap-3">
                <label className="flex flex-col gap-1 text-[12px] text-neutral-700">
                  Who is speaking
                  <span className="relative">
                    <select
                      value={period}
                      onChange={(event) => setPeriod(event.target.value)}
                      className="w-full appearance-none border border-neutral-200 rounded-lg px-3 py-2 text-[14px] text-[#0b0f1a] bg-white"
                    >
                      <option>The person</option>
                      <option>A helper</option>
                    </select>
                    <ChevronDown className="pointer-events-none absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-neutral-500" />
                  </span>
                </label>
                <label className="flex flex-col gap-1 text-[12px] text-neutral-700">
                  Language
                  <span className="relative">
                    <select
                      value={compare}
                      onChange={(event) => setCompare(event.target.value)}
                      className="w-full appearance-none border border-neutral-200 rounded-lg px-3 py-2 text-[14px] text-[#0b0f1a] bg-white"
                    >
                      <option>Hindi</option>
                      <option>English</option>
                      <option>Kannada</option>
                    </select>
                    <ChevronDown className="pointer-events-none absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-neutral-500" />
                  </span>
                </label>
                <label className="flex flex-col gap-1 text-[12px] text-neutral-700">
                  Scheme
                  <span className="flex items-center border border-neutral-200 rounded-lg px-3 py-2">
                    <span className="text-neutral-400 mr-1">#</span>
                    <input
                      value={monthTarget}
                      onChange={(event) => {
                        setMonthTarget(event.target.value);
                        setSaved(false);
                      }}
                      className="w-full bg-transparent text-[14px] outline-none"
                    />
                  </span>
                </label>
                <label className="flex flex-col gap-1 text-[12px] text-neutral-700">
                  Stopped for
                  <span className="flex items-center border border-neutral-200 rounded-lg px-3 py-2">
                    <span className="text-neutral-400 mr-1">#</span>
                    <input
                      value={yearTarget}
                      onChange={(event) => {
                        setYearTarget(event.target.value);
                        setSaved(false);
                      }}
                      className="w-full bg-transparent text-[14px] outline-none"
                    />
                  </span>
                </label>
                <div className="mt-1 flex items-center gap-4 text-[14px]">
                  <button
                    type="button"
                    onClick={() => (saved ? onStart() : setSaved(true))}
                    className="bg-[#ef4d23] text-white rounded-lg px-5 py-2"
                  >
                    {saved ? "Open the case" : "Save"}
                  </button>
                  <button
                    type="button"
                    className="underline"
                    onClick={() => {
                      setMonthTarget("Pension");
                      setYearTarget("3 months");
                      setPeriod("The person");
                      setCompare("Hindi");
                      setSaved(false);
                    }}
                  >
                    Cancel
                  </button>
                  <button
                    type="button"
                    className="ml-auto"
                    aria-label="Clear targets"
                    onClick={() => {
                      setMonthTarget("");
                      setYearTarget("");
                      setSaved(false);
                    }}
                  >
                    <X className="w-4 h-4" />
                  </button>
                </div>
              </article>

              <article className="bg-white rounded-2xl p-5 sm:col-span-2 lg:col-span-1">
                <div className="flex items-baseline justify-between text-[13px]">
                  <span className="text-[#ef4d23]">{videoMetric === "starts" ? "Slip" : "Papers"}</span>
                  <span className="text-neutral-500">ready</span>
                </div>
                <div className="mt-3 flex items-center gap-2">
                  <span className="text-[28px] font-semibold leading-none">{videoMetric === "starts" ? "2" : "4"}</span>
                  <span className="inline-flex items-center gap-1 bg-neutral-100 text-neutral-600 rounded-full px-2 py-0.5 text-[11px]">
                    <TrendingUp className="w-3 h-3" />
                    {videoMetric === "starts" ? "Hindi + English" : "Carry these"}
                  </span>
                </div>
                <p className="mt-2 text-[12px] text-neutral-500">Office, the sentence to say, the papers to carry.</p>
                <div className="mt-6">
                  <Gauge value={videoMetric === "starts" ? 68 : 54} color="#9ca3af" />
                </div>
                <div className="bg-neutral-100 rounded-full p-1 flex text-[13px]">
                  <button
                    type="button"
                    onClick={() => setVideoMetric("clicks")}
                    className={`flex-1 rounded-full py-1.5 ${videoMetric === "clicks" ? "bg-white shadow" : "text-neutral-500"}`}
                  >
                    Print
                  </button>
                  <button
                    type="button"
                    onClick={() => setVideoMetric("starts")}
                    className={`flex-1 rounded-full py-1.5 ${videoMetric === "starts" ? "bg-white shadow" : "text-neutral-500"}`}
                  >
                    Share
                  </button>
                </div>
              </article>
            </div>

            <section className="mt-4 bg-white rounded-2xl p-5">
              <div className="flex items-baseline justify-between">
                <h2 className="text-[15px] font-medium">What the book can name</h2>
                <span className="text-[13px] text-[#ef4d23]">{compare}</span>
              </div>
              <div className="mt-4 overflow-x-auto">
                <table className="w-full min-w-[520px] text-left text-[13px]">
                  <thead className="text-neutral-500">
                    <tr>
                      <th className="font-medium pb-2">Scheme</th>
                      <th className="font-medium pb-2">What stops</th>
                      <th className="font-medium pb-2">Office</th>
                      <th className="font-medium pb-2">Papers</th>
                    </tr>
                  </thead>
                  <tbody>
                    {SCHEMES.map((row) => (
                      <tr key={row.scheme} className="border-t border-neutral-100">
                        <td className="py-3">{row.scheme}</td>
                        <td className="py-3">{row.stop}</td>
                        <td className="py-3">{row.office}</td>
                        <td className="py-3">{row.papers}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          </div>
        </div>
      </div>
    </div>
  );
}
