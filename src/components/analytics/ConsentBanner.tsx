"use client";

import { useEffect, useState } from "react";

export const ANALYTICS_CONSENT_KEY = "tcn_analytics_consent";
export type AnalyticsConsent = "granted" | "denied";

interface ConsentBannerProps {
  onChange: (value: AnalyticsConsent) => void;
}

export default function ConsentBanner({ onChange }: ConsentBannerProps) {
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    const stored = window.localStorage.getItem(ANALYTICS_CONSENT_KEY);
    if (stored !== "granted" && stored !== "denied") setVisible(true);
  }, []);

  if (!visible) return null;

  const choose = (value: AnalyticsConsent) => {
    window.localStorage.setItem(ANALYTICS_CONSENT_KEY, value);
    onChange(value);
    setVisible(false);
  };

  return (
    <aside
      role="dialog"
      aria-label="Lựa chọn quyền riêng tư"
      className="fixed inset-x-4 bottom-4 z-50 mx-auto max-w-2xl rounded-2xl border border-[#E6E1D8] bg-[#FAF7F2] p-5 shadow-2xl dark:border-[#2E3531] dark:bg-[#1D221F]"
    >
      <p className="text-sm leading-relaxed text-[#2D312E] dark:text-[#F0ECE6]">
        Trại Cai Nghiện dùng dữ liệu đo lường ẩn danh để hiểu nội dung hữu ích hơn và cải thiện website. Bố có thể đồng ý hoặc từ chối các công cụ phân tích bên thứ ba.
      </p>
      <div className="mt-4 flex flex-wrap justify-end gap-3">
        <button type="button" onClick={() => choose("denied")} className="rounded-lg border border-[#A9A39A] px-4 py-2 text-sm font-semibold text-[#4A514C] dark:text-[#D6D1C7]">
          Từ chối
        </button>
        <button type="button" onClick={() => choose("granted")} className="rounded-lg bg-[#3A5A40] px-4 py-2 text-sm font-semibold text-white hover:bg-[#2D4832]">
          Đồng ý
        </button>
      </div>
    </aside>
  );
}
