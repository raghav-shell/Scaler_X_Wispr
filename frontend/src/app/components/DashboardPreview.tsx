import { ChevronDown, TrendingDown, TrendingUp, X } from "lucide-react";
import { Gauge } from "./Gauge";

function Toggle({ active, inactive }: { active: string; inactive: string }) {
  return (
    <div className="bg-neutral-100 rounded-full p-1 flex text-[13px]">
      <span className="flex-1 rounded-full bg-white shadow text-center py-1.5">{active}</span>
      <span className="flex-1 text-center py-1.5 text-neutral-500">{inactive}</span>
    </div>
  );
}

export function DashboardPreview() {
  return (
    <div className="px-3 sm:px-4">
      <div className="bg-[#f5f2ee] rounded-3xl p-4 sm:p-6 w-full max-w-[880px] mx-auto">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 sm:gap-4">
          <article className="bg-white rounded-2xl p-5">
            <div className="flex items-baseline justify-between text-[13px]">
              <span className="text-[#ef4d23]">Cause</span>
              <span className="text-neutral-500">Likely</span>
            </div>
            <div className="mt-3 flex items-center gap-2 flex-wrap">
              <span className="text-[28px] font-semibold leading-none">Not seeded</span>
              <span className="inline-flex items-center gap-1 bg-red-50 text-red-600 rounded-full px-2 py-0.5 text-[11px]">
                <TrendingDown className="w-3 h-3" />
                Pension stopped
              </span>
            </div>
            <p className="mt-2 text-[12px] text-neutral-500">The bank must seed Aadhaar. Not the pension counter.</p>
            <p className="mt-4 text-center text-[13px]">Three questions, then the slip</p>
            <Gauge value={92} showLabels min="Ask" max="Slip" />
            <Toggle active="Hindi" inactive="Kannada" />
          </article>

          <article className="bg-white rounded-2xl p-5 flex flex-col gap-3">
            <label className="flex flex-col gap-1 text-[12px] text-neutral-700">
              Who is speaking
              <button type="button" className="flex items-center justify-between border border-neutral-200 rounded-lg px-3 py-2 text-[14px] text-[#0b0f1a]">
                The person
                <ChevronDown className="w-4 h-4 text-neutral-500" />
              </button>
            </label>
            <label className="flex flex-col gap-1 text-[12px] text-neutral-700">
              Language
              <button type="button" className="flex items-center justify-between border border-neutral-200 rounded-lg px-3 py-2 text-[14px] text-[#0b0f1a]">
                Hindi
                <ChevronDown className="w-4 h-4 text-neutral-500" />
              </button>
            </label>
            <label className="flex flex-col gap-1 text-[12px] text-neutral-700">
              Scheme
              <span className="flex items-center border border-neutral-200 rounded-lg px-3 py-2 text-[14px] text-[#0b0f1a]">
                <span className="text-neutral-400 mr-1">#</span>
                Pension
              </span>
            </label>
            <label className="flex flex-col gap-1 text-[12px] text-neutral-700">
              Stopped for
              <span className="flex items-center border border-neutral-200 rounded-lg px-3 py-2 text-[14px] text-[#0b0f1a]">
                <span className="text-neutral-400 mr-1">#</span>
                3 months
              </span>
            </label>
            <div className="mt-1 flex items-center gap-4 text-[14px]">
              <button type="button" className="bg-[#ef4d23] text-white rounded-lg px-5 py-2">
                Save
              </button>
              <button type="button" className="underline">
                Cancel
              </button>
              <X className="ml-auto w-4 h-4" />
            </div>
          </article>

          <article className="bg-white rounded-2xl p-5 sm:col-span-2 lg:col-span-1">
            <div className="flex items-baseline justify-between text-[13px]">
              <span className="text-[#ef4d23]">Slip</span>
              <span className="text-neutral-500">ready</span>
            </div>
            <div className="mt-3 flex items-center gap-2">
              <span className="text-[28px] font-semibold leading-none">2</span>
              <span className="inline-flex items-center gap-1 bg-neutral-100 text-neutral-600 rounded-full px-2 py-0.5 text-[11px]">
                <TrendingUp className="w-3 h-3" />
                Hindi + English
              </span>
            </div>
            <p className="mt-2 text-[12px] text-neutral-500">Office, the sentence to say, the papers to carry.</p>
            <div className="mt-6">
              <Gauge value={68} color="#9ca3af" />
            </div>
            <Toggle active="Print" inactive="Share" />
          </article>
        </div>
      </div>
    </div>
  );
}
