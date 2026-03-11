import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Jtas Clone - ホテル清掃管理",
  description: "ホテル清掃優先度管理システム",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ja">
      <body>{children}</body>
    </html>
  );
}
