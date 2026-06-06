import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'PromptIQ - AI Collaboration Analytics',
  description: 'Measure how effectively you collaborate with AI',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className="antialiased">
        {children}
      </body>
    </html>
  )
}
