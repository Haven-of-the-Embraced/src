import './globals.css';
import Navbar from '@/components/Navbar';
import Footer from '@/components/Footer';

export const metadata = {
  title: 'Haven of the Embraced — A Classic World of Darkness MUD',
  description:
    'A Classic World of Darkness MUD set in the Dark Ages. Ancient bloodlines, primal rage, and reality-bending magick collide across nearly 10,000 rooms of medieval Europe.',
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link
          href="https://fonts.googleapis.com/css2?family=Cinzel:wght@400;700;900&family=EB+Garamond:ital,wght@0,400;0,500;1,400&family=Share+Tech+Mono&display=swap"
          rel="stylesheet"
        />
      </head>
      <body>
        <Navbar />
        <main className="main-content">
          {children}
          <Footer />
        </main>
      </body>
    </html>
  );
}
