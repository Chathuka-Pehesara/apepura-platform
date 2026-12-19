import type { ReactNode } from "react";
import { Plus_Jakarta_Sans } from "next/font/google";
import { LocaleProvider } from "@/i18n/LocaleProvider";
import "./globals.css";

const jakarta = Plus_Jakarta_Sans({
  subsets: ["latin"],
  weight: ["400", "500", "600", "700", "800"],
});

export const metadata = {
  title: "ApePura — Reality to Resolution",
  description: "Independent civic intelligence and road hazard resolution platform",
  icons: {
    icon: "/brand/apepura-icon.png",
  },
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className={jakarta.className}>
        <LocaleProvider>{children}</LocaleProvider>
      </body>
    </html>
  );
}
