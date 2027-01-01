"use client";

import { useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";
import { Check, Loader2 } from "lucide-react";

export interface GlidingTabOption<T extends string> {
  id: T;
  label: string;
  icon?: React.ReactNode;
}

interface GlidingTabsProps<T extends string> {
  options: GlidingTabOption<T>[];
  value: T;
  onChange: (next: T) => void;
  ariaLabel?: string;
}

/** Smooth tap-pill glide segmented control that tracks active width and language changes. */
export function GlidingTabs<T extends string>({
  options,
  value,
  onChange,
  ariaLabel,
}: GlidingTabsProps<T>) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const btnRefs = useRef<Record<string, HTMLButtonElement | null>>({});
  const [pill, setPill] = useState<{ left: number; width: number; ready: boolean }>({
    left: 0,
    width: 0,
    ready: false,
  });

  const measure = useCallback(() => {
    const active = btnRefs.current[value];
    if (!active) return;
    setPill({
      left: active.offsetLeft,
      width: active.offsetWidth,
      ready: true,
    });
  }, [value]);

  useLayoutEffect(() => {
    measure();
  }, [measure, options]);

  useEffect(() => {
    const el = containerRef.current;
    if (!el || typeof ResizeObserver === "undefined") return;
    const ro = new ResizeObserver(() => measure());
    ro.observe(el);
    return () => ro.disconnect();
  }, [measure]);

  return (
    <div ref={containerRef} className="glide-tab-bar" role="tablist" aria-label={ariaLabel}>
      <span
        aria-hidden="true"
        className="glide-tab-pill"
        style={{
          transform: `translateX(${pill.left}px)`,
          width: `${pill.width}px`,
          opacity: pill.ready ? 1 : 0,
        }}
      />
      {options.map((opt) => {
        const active = opt.id === value;
        return (
          <button
            key={opt.id}
            ref={(node) => {
              btnRefs.current[opt.id] = node;
            }}
            type="button"
            role="tab"
            aria-selected={active}
            className={active ? "glide-tab-btn glide-tab-btn-active" : "glide-tab-btn"}
            onClick={() => onChange(opt.id)}
          >
            {opt.icon}
            <span>{opt.label}</span>
          </button>
        );
      })}
    </div>
  );
}

interface HoldToConfirmButtonProps {
  label: string;
  holdingLabel: string;
  onConfirm: () => void | Promise<void>;
  disabled?: boolean;
  tone?: "primary" | "danger";
  durationMs?: number;
  icon?: React.ReactNode;
}

/** Tactile hold-to-confirm button with matte fill progress for irreversible actions. */
export function HoldToConfirmButton({
  label,
  holdingLabel,
  onConfirm,
  disabled = false,
  tone = "primary",
  durationMs = 1000,
  icon,
}: HoldToConfirmButtonProps) {
  const [progress, setProgress] = useState(0);
  const [holding, setHolding] = useState(false);
  const [completed, setCompleted] = useState(false);
  const rafRef = useRef<number | null>(null);
  const startRef = useRef<number>(0);

  const cancelHold = useCallback(() => {
    if (rafRef.current !== null) {
      cancelAnimationFrame(rafRef.current);
      rafRef.current = null;
    }
    setHolding(false);
    setProgress(0);
  }, []);

  useEffect(() => () => cancelHold(), [cancelHold]);

  const startHold = useCallback(() => {
    if (disabled || completed) return;
    setHolding(true);
    startRef.current = performance.now();

    const tick = (now: number) => {
      const elapsed = now - startRef.current;
      const pct = Math.min(1, elapsed / durationMs);
      setProgress(pct);
      if (pct >= 1) {
        rafRef.current = null;
        setHolding(false);
        setCompleted(true);
        setProgress(0);
        void onConfirm();
        window.setTimeout(() => setCompleted(false), 700);
        return;
      }
      rafRef.current = requestAnimationFrame(tick);
    };
    rafRef.current = requestAnimationFrame(tick);
  }, [disabled, completed, durationMs, onConfirm]);

  const toneClass = tone === "danger" ? "hold-btn hold-btn-danger" : "hold-btn hold-btn-primary";

  return (
    <button
      type="button"
      disabled={disabled}
      aria-label={`${label} (${holdingLabel})`}
      className={holding ? `${toneClass} hold-btn-active` : toneClass}
      onPointerDown={startHold}
      onPointerUp={cancelHold}
      onPointerLeave={cancelHold}
      onPointerCancel={cancelHold}
      onKeyDown={(e) => {
        if ((e.key === " " || e.key === "Enter") && !e.repeat) {
          e.preventDefault();
          startHold();
        }
      }}
      onKeyUp={(e) => {
        if (e.key === " " || e.key === "Enter") {
          e.preventDefault();
          cancelHold();
        }
      }}
    >
      <span
        aria-hidden="true"
        className="hold-btn-fill"
        style={{ transform: `scaleX(${progress})` }}
      />
      <span className="hold-btn-content">
        {completed ? <Check size={14} /> : icon}
        <span>{holding ? holdingLabel : label}</span>
      </span>
    </button>
  );
}

interface ProgressActionButtonProps {
  type?: "button" | "submit";
  state: "idle" | "loading" | "success";
  idleLabel: string;
  loadingLabel: string;
  successLabel: string;
  icon?: React.ReactNode;
  disabled?: boolean;
  onClick?: () => void | Promise<void>;
  className?: string;
  style?: React.CSSProperties;
}

/** Button that smoothly morphs into an animated pill progress indicator and pop-in checkmark. */
export function ProgressActionButton({
  type = "button",
  state,
  idleLabel,
  loadingLabel,
  successLabel,
  icon,
  disabled = false,
  onClick,
  className = "btn-primary",
  style,
}: ProgressActionButtonProps) {
  const isBusy = state === "loading";
  const isSuccess = state === "success";
  return (
    <button
      type={type}
      disabled={disabled || isBusy}
      aria-busy={isBusy}
      onClick={onClick}
      className={`progress-morph-btn ${isBusy ? "is-loading" : ""} ${isSuccess ? "is-success" : ""} ${className}`}
      style={style}
    >
      <span aria-hidden="true" className="progress-morph-fill" />
      <span aria-hidden="true" className="progress-morph-track" />
      <span className="progress-morph-content" key={state}>
        <span className={isSuccess ? "progress-icon-pop" : "progress-icon-wrap"}>
          {isBusy ? (
            <Loader2 size={16} className="motion-spin" />
          ) : isSuccess ? (
            <Check size={16} strokeWidth={2.8} />
          ) : (
            icon
          )}
        </span>
        <span className="progress-label-swap">
          {isBusy ? loadingLabel : isSuccess ? successLabel : idleLabel}
        </span>
      </span>
    </button>
  );
}
