import './globals.css';

export const metadata = {
  title: 'Bank',
  description: 'A small banking app',
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
