"use client";

import { useEffect, useRef, type ReactNode } from "react";

/**
 * Fades its children in the first time they scroll into view.
 *
 * One shared IntersectionObserver would be leaner, but a component-level
 * observer keeps this file self-contained and the page only has a handful
 * of them. Elements unobserve themselves after firing, and anything that
 * never scrolls into view (short page, no JS) stays visible via the
 * `noscript`-friendly default in CSS when the observer is unavailable.
 */
export default function Reveal({
  children,
  className = "",
  stagger = false,
}: {
  children: ReactNode;
  className?: string;
  stagger?: boolean;
}) {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;

    // No observer (old browser) → show immediately rather than hide forever
    if (typeof IntersectionObserver === "undefined") {
      el.classList.add("is-visible");
      return;
    }

    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        }
      },
      { rootMargin: "0px 0px -12% 0px", threshold: 0.15 },
    );

    observer.observe(el);
    return () => observer.disconnect();
  }, []);

  return (
    <div
      ref={ref}
      className={`reveal ${className}`}
      data-stagger={stagger ? "" : undefined}
    >
      {children}
    </div>
  );
}
