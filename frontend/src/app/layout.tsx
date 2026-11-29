import type { Metadata } from "next";
import "./globals.css";
import AppShell from "@/components/AppShell";

export const metadata: Metadata = {
  title: "TaxOS - India's Intelligent Tax Research & Compliance Platform",
  description: "Enterprise taxation operating system combining deterministic computation, tax law research, GST reconciliation, and compliance audit intelligence.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className="bg-[#070E1E] text-slate-100 font-sans antialiased">
        <AppShell>{children}</AppShell>
      </body>
    </html>
  );
}