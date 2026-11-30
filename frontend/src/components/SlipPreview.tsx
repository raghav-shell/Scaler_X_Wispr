import { forwardRef, useEffect, useRef, useState } from "react";

/** Slip HTML in an iframe, scaled down to fit the screen width (no horizontal scroll). */
export const SlipPreview = forwardRef<HTMLIFrameElement, { src: string; title: string; pageWidth?: number }>(
  function SlipPreview({ src, title, pageWidth = 560 }, ref) {
    const box = useRef<HTMLDivElement>(null);
    const [scale, setScale] = useState(0.6);
    const [height, setHeight] = useState(800);

    useEffect(() => {
      const el = box.current;
      if (!el) return;
      const update = () => setScale(Math.min(1, el.clientWidth / pageWidth));
      update();
      const ro = new ResizeObserver(update);
      ro.observe(el);
      return () => ro.disconnect();
    }, [pageWidth]);

    return (
      <div ref={box} className="w-full shrink-0 overflow-hidden rounded-2xl border-2 border-brand/25 bg-white" style={{ height: height * scale }}>
        <iframe
          ref={ref}
          src={src}
          title={title}
          onLoad={(e) => {
            try {
              const doc = e.currentTarget.contentDocument;
              if (doc) setHeight(Math.max(400, doc.documentElement.scrollHeight));
            } catch {
              /* cross-origin: keep default */
            }
          }}
          style={{ width: pageWidth, height, transform: `scale(${scale})`, transformOrigin: "0 0", border: 0 }}
        />
      </div>
    );
  },
);
