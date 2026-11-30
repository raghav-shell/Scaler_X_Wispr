import { useEffect, useRef, useState } from "react";
import { ListChecks, Mic, ReceiptText } from "lucide-react";
import { useT } from "../../i18n";

/** Light → violet → night: the three steps float on glass as the page turns to dusk. */
export function DuskSteps() {
  const t = useT();
  const ref = useRef<HTMLElement>(null);
  const [inView, setInView] = useState(false);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const io = new IntersectionObserver(([e]) => e.isIntersecting && setInView(true), { threshold: 0.25 });
    io.observe(el);
    return () => io.disconnect();
  }, []);
  const steps = [
    { Icon: Mic, title: t("land_s1"), body: t("land_s1d") },
    { Icon: ListChecks, title: t("land_s2"), body: t("land_s2d") },
    { Icon: ReceiptText, title: t("land_s3"), body: t("land_s3d") },
  ];
  return (
    <section ref={ref} className="hs-dusk hs-grain relative overflow-hidden px-4 pb-[14vh] pt-[34vh]">
      <div className="hs-glow pointer-events-none absolute left-1/2 top-[34%] h-[60vmin] w-[90vmin] -translate-x-1/2 rounded-full" aria-hidden="true" />
      <h2
        className="hs-display relative mx-auto mb-12 max-w-4xl text-center font-bold leading-[1.08] text-white transition duration-1000"
        style={{ fontSize: "var(--pfs)", opacity: inView ? 1 : 0, transform: inView ? "none" : "translateY(20px)" }}
      >
        {t("land_foot")}
      </h2>
      <ol className="relative mx-auto grid max-w-5xl gap-4 md:grid-cols-3">
        {steps.map(({ Icon, title, body }, i) => (
          <li
            key={title}
            className="rounded-[28px] border border-white/25 bg-white/10 p-6 text-white backdrop-blur-xl transition duration-700"
            style={{
              opacity: inView ? 1 : 0,
              transform: inView ? "none" : "translateY(28px)",
              transitionDelay: `${i * 0.12}s`,
              boxShadow: "0 30px 60px -30px rgba(12,11,18,.6), inset 0 1px 0 rgba(255,255,255,.25)",
            }}
          >
            <div className="flex items-center justify-between">
              <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-white text-violet">
                <Icon size={24} aria-hidden="true" />
              </span>
              <span className="font-mono text-base text-white/60">0{i + 1}</span>
            </div>
            <h3 className="hs-display mt-8 text-[1.6rem] font-bold">{title}</h3>
            <p className="mt-2 text-lg leading-snug text-white/75">{body}</p>
          </li>
        ))}
      </ol>
    </section>
  );
}
