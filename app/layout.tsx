import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "Japanese for Tien | Học tiếng Nhật N2", description: "Học từ vựng, Kanji và ngữ pháp N2 với bài kiểm tra tương tác." };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) { return <html lang="vi"><body>{children}</body></html>; }
