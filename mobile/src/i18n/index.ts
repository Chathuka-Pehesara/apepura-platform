export type MobileLocale = "en" | "si" | "ta";

export const MOBILE_STRINGS: Record<MobileLocale, Record<string, string>> = {
  en: {
    title: "Reality to Resolution",
    reportBtn: "Report Road Hazard",
    myReports: "My Reports & Privacy",
    offlineQueue: "Offline Drafts",
    selectLang: "Language",
  },
  si: {
    title: "Reality to Resolution",
    reportBtn: "මාර්ග ගැටළුවක් වාර්තා කරන්න",
    myReports: "මගේ වාර්තා සහ රහස්‍යතාව",
    offlineQueue: "නොබැඳි කෙටුම්පත්",
    selectLang: "භාෂාව",
  },
  ta: {
    title: "Reality to Resolution",
    reportBtn: "சாலை பிரச்சினையைப் புகாரளிக்கவும்",
    myReports: "எனது புகார்கள் & தனியுரிமை",
    offlineQueue: "ஆஃப்லைன் வரைவுகள்",
    selectLang: "மொழி",
  },
};
