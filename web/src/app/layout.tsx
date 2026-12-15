import type { ReactNode } from "react";

export const metadata = {
  title: "Reality to Resolution",
  description: "Independent civic intelligence and road hazard resolution platform",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body style={{ margin: 0, fontFamily: "system-ui, -apple-system, sans-serif" }}>
        {children}
      </body>
    </html>
  );
}
