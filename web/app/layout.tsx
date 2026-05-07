export const metadata = { title: "Live odds aggregator", description: "Best line per market" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body style={{ background: "#0a0a0a", color: "#ededed", margin: 0 }}>{children}</body>
    </html>
  );
}
