# Truth Verifier Frontend

A production-ready Next.js frontend for the Multi-Agent Truth Verifier system. This UI visualizes multi-round adversarial reasoning, claim verification, and confidence scoring.

## Features

- **Multi-Round Pipeline Visualization**: See Generator, Critic, and Evidence agents debate across rounds
- **Claim Analysis**: Detailed view of each claim with status (Supported/Unsupported/Conflicting/Insufficient)
- **Confidence Meter**: Visual breakdown of confidence scoring factors
- **Evidence Viewer**: Comprehensive evidence summary with source attribution
- **Analytics Dashboard**: System performance metrics and insights
- **Three Processing Modes**:
  - **Fast Mode**: Single round, quick results (~10s)
  - **Debate Mode**: Full multi-round adversarial reasoning (~30s)
  - **Strict Mode**: Maximum scrutiny, lowest confidence caps (~45s)

## Tech Stack

- **Framework**: Next.js 16 (App Router)
- **Styling**: Tailwind CSS 4
- **Charts**: Recharts
- **Icons**: Lucide React
- **State**: React hooks (no external state management)

## Getting Started

### Prerequisites

- Node.js 18+
- Backend server running (see main project README)

### Installation

```bash
# Install dependencies
npm install

# Copy environment file
cp .env.example .env.local

# Edit .env.local with your backend URL
# NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Development

```bash
# Start development server
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

### Production Build

```bash
# Build for production
npm run build

# Start production server
npm start
```

## Project Structure

```
frontend/
├── app/
│   ├── components/
│   │   ├── QueryInput.tsx      # Search input with mode selector
│   │   ├── AgentCard.tsx       # Agent output display card
│   │   ├── ClaimAnalysis.tsx   # Individual claim status card
│   │   ├── ConfidenceMeter.tsx # Confidence gauge with breakdown
│   │   ├── RoundComparison.tsx # Round 1 vs Round 2 comparison
│   │   ├── EvidenceViewer.tsx  # Evidence summary dashboard
│   │   ├── LoadingState.tsx    # Pipeline execution animation
│   │   └── AnalyticsDashboard.tsx # System analytics modal
│   ├── lib/
│   │   └── api.ts              # API client with caching
│   ├── types/
│   │   └── index.ts            # TypeScript interfaces
│   ├── page.tsx                # Main application page
│   ├── layout.tsx              # Root layout with metadata
│   └── globals.css             # Global styles
├── .env.example                # Environment template
├── next.config.ts              # Next.js configuration
├── vercel.json                 # Vercel deployment config
└── package.json
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `NEXT_PUBLIC_API_URL` | Backend API URL | `http://localhost:8000` |

## Deployment

### Vercel (Recommended)

1. Push your code to GitHub
2. Import project in [Vercel](https://vercel.com)
3. Set environment variable `NEXT_PUBLIC_API_URL` to your backend URL
4. Deploy

### Manual

```bash
npm run build
npm start
```

## API Integration

The frontend connects to these backend endpoints:

- `POST /api/v1/verify` - Main verification endpoint
- `GET /api/v1/health` - Health check

### Request Format

```typescript
{
  query: string;      // The claim/question to verify
  mode?: 'fast' | 'debate' | 'strict';
}
```

### Response Format

```typescript
{
  query: string;
  final_answer: string;
  confidence_score: number;
  confidence_level: string;
  confidence_reason: string;
  round_1_output?: RoundOutput;
  round_2_output?: RoundOutput;
  claims_analysis: ClaimAnalysis[];
  improvement_summary?: ImprovementSummary;
  evidence_summary?: EvidenceSummary;
  sources_used: string[];
  memory_hits: number;
  confidence_breakdown?: ConfidenceBreakdown;
}
```

## UI Principles

This is NOT a basic chat UI. The frontend is designed to:

1. **Show disagreement** - Display critic challenges to generator outputs
2. **Visualize reasoning** - Multi-round pipeline with clear flow
3. **Evidence transparency** - Every claim shows supporting/contradicting evidence
4. **Confidence breakdown** - Mathematical explanation of confidence scoring
5. **Improvement tracking** - Visual comparison of Round 1 vs Round 2

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing`)
5. Open a Pull Request

## License

MIT
