import type { Metadata } from "next";
import { Geist, Playfair_Display } from "next/font/google";
import "./globals.css";

const geist = Geist({
  subsets: ["latin"],
  variable: "--font-geist-sans",
});

const playfair = Playfair_Display({
  subsets: ["latin"],
  variable: "--font-playfair",
  style: ["normal", "italic"],
});

export const metadata: Metadata = {
  title: "Фото-память",
  description: "Загрузите фото, и ИИ превратит ваши воспоминания в личную историю.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className={`${geist.variable} ${playfair.variable}`}>
      <body className="min-h-screen bg-parchment font-sans antialiased">
        <div className="mx-auto w-full max-w-xl px-4 py-12">
          {children}
        </div>
      </body>
    </html>
  );
}
