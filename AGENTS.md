# AGENTS.md - Development Guidelines for Lumina Festival

## Project Overview
React 19.2.0 + TypeScript 5.8.2 + Vite 6.2.0 music festival landing page with AI chat integration.

## Build Commands

```bash
# Frontend
npm run dev              # Start dev server on port 3000
npm run build           # Build for production
npm run preview         # Preview production build locally
npm install             # Install all dependencies

# Backend
cd backend
python app.py           # Start Flask server on port 5000
pip install -r requirements.txt
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app  # Production

# Testing (if Vitest is added)
npm install -D vitest @testing-library/react @testing-library/jest-dom
vitest run               # Run all tests
vitest run test.spec.ts  # Run single test file
vitest --watch          # Run in watch mode
```

## Code Style Guidelines

### File Structure (Flat Architecture)
```
lumina-festival/
├── App.tsx              # Main application
├── index.tsx            # React entry point
├── types.ts             # Centralized type definitions
├── components/          # Reusable UI components
└── services/            # External API integrations
```

### File Header
Every source file must start with:
```typescript
/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */
```

### Import Organization
```typescript
// 1. React & Hooks
import React, { useState, useEffect } from 'react';

// 2. Third-party libraries
import { motion } from 'framer-motion';
import { Sparkles, X } from 'lucide-react';

// 3. Local imports
import { sendMessageToGemini } from '../services/geminiService';
import { ChatMessage } from '../types';
```

### Naming Conventions
- **Components**: PascalCase (`ArtistCard`, `AIChat`)
- **Functions/Variables**: camelCase (`handleSend`, `isLoading`)
- **Constants**: SCREAMING_SNAKE_CASE (`LINEUP`, `API_KEY`)
- **Interfaces**: PascalCase (`ArtistCardProps`, `ChatMessage`)
- **Event Handlers**: `handle` + action (`handlePurchase`, `handleKeyDown`)
- **Boolean State**: `is` + adjective (`isOpen`, `isLoading`)

### Component Structure
Interface props → hooks → refs → helpers → handlers → return JSX → export default. Use `React.FC<PropsType>` for functional components.

### TypeScript Patterns
```typescript
// Props with interface
interface Props { artist: Artist; onClick: () => void; }

// State with generics
const [messages, setMessages] = useState<ChatMessage[]>([]);
const [selectedArtist, setSelectedArtist] = useState<Artist | null>(null);

// Function return types
export const sendMessage = async (msg: string): Promise<string> => { ... };

// Ref typing
const ref = useRef<HTMLDivElement>(null);
```

### Error Handling
```typescript
export const asyncFunction = async (param: string): Promise<string> => {
  if (!API_KEY) return "Missing API Key";
  try {
    const result = await fetchSomething();
    return result.text || "Fallback message";
  } catch (error) {
    console.error("Error:", error);
    return "Error message for user";
  }
};
// Early returns for validation: if (!input.trim()) return;
```

### Styling (Tailwind CSS Only)
- Use Tailwind utility classes exclusively
- No custom CSS files (index.css is empty)
- Order: layout → spacing → sizing → typography → colors → effects
- Add `data-hover="true"` to interactive elements for custom cursor
- Use `will-change-transform` on animated elements for performance

### Animations (Framer Motion)
```typescript
// Motion variants
const variants = {
  rest: { scale: 1, opacity: 0.6 },
  hover: { scale: 1.05, opacity: 0.9 }
};

// Performance optimizations
<motion.div
  variants={variants}
  transition={{ duration: 0.6, ease: [0.33, 1, 0.68, 1] }}
  className="will-change-transform"
>
  {/* content */}
</motion.div>
```

### Async/Await Patterns
Validate input → optimistic update → reset state → async call → update state. Use useMemo for expensive computations. Add `style={{ transform: 'translateZ(0)' }}` for hardware acceleration.

## Tech Stack
- **Frontend**: React 19.2.0 + TypeScript 5.8.2 + Vite 6.2.0
- **Styling**: Tailwind CSS (via CDN)
- **Animations**: Framer Motion 12.23.24
- **Icons**: Lucide React 0.553.0
- **AI**: Google Generative AI (@google/genai) 1.29.0
- **Backend**: Flask + ZhipuAI GLM-4-Flash

## Environment Variables
- Frontend: `GEMINI_API_KEY` in `.env.local`
- Backend: `ZHIPUAI_API_KEY` in `backend/.env`
- API keys injected via Vite's `define` config

## Key Features
- Custom cursor (desktop only)
- Smooth scroll navigation
- Artist modal with keyboard navigation (Arrow keys + Escape)
- AI chat concierge (LUMI) - festival-specific persona
- Ticket purchase simulation
- Responsive design (mobile-first)

## Path Alias
Use `@/*` to reference project root:
```typescript
import { Artist } from '@/types';
import { Component } from '@/components/Component';
```

## Backend Structure (Flask)
```
backend/
├── app.py                  # Flask application with LUMI persona
├── requirements.txt        # Python dependencies
├── .env                    # ZhipuAI API key configuration
└── .env.example            # Environment template
```

**Backend Environment Variables** (backend/.env):
```env
ZHIPUAI_API_KEY=your_actual_api_key_here
```

**Backend Configuration**:
- **Model**: GLM-4-Flash
- **Persona**: LUMI (festival concierge) - configurable in `backend/app.py`
- **Production**: `gunicorn -w 4 -b 0.0.0.0:5000 app:app`

## Linting/Formatting Tools
This project has no ESLint or Prettier configuration. Follow the patterns above for consistency.

**If Cursor or Copilot rules are added**, make sure they align with the patterns defined in this document.

## Backend Structure (Flask)
```
backend/
├── app.py                  # Flask application with LUMI persona
├── requirements.txt        # Python dependencies
├── .env                    # ZhipuAI API key configuration
└── .env.example            # Environment template
```

**Backend Environment Variables** (backend/.env):
```env
ZHIPUAI_API_KEY=your_actual_api_key_here
```

## Backend Configuration
- **Model**: GLM-4-Flash
- **Persona**: LUMI (festival concierge) - configurable in `backend/app.py`
- **Production**: `gunicorn -w 4 -b 0.0.0.0:5000 app:app`
