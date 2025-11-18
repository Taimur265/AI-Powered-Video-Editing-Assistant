# AI-Powered Video Editing Assistant

An intelligent video editing assistant that analyzes raw footage and provides automated rough cuts, suggests edits based on retention data, generates B-roll suggestions, and learns from creator preferences to speed up the editing workflow.

## Features

### Smart Footage Analysis
- Automatic scene detection
- Speaker identification
- Audio quality assessment per segment
- Visual quality scoring (focus, lighting, framing)
- Action/highlight detection
- Filler word identification ("um", "uh", "like")
- Silence detection
- Duplicate take identification

### Automated Rough Cut Generation
- Remove silences and dead air
- Cut filler words automatically
- Select best takes from duplicates
- Arrange clips in logical order
- Match cuts on action
- Basic pacing optimization

### Retention-Based Edit Suggestions
- Identify potential drop-off points
- Suggest cuts for pacing
- Recommend hook improvements
- B-roll insertion points
- Text/graphic overlay suggestions
- Music/sound effect timing

### B-Roll & Asset Suggestions
- Analyze script/speech content
- Suggest relevant stock footage from Pexels/Pixabay
- Recommend graphics and text overlays
- Music mood matching

### Export & Integration
- Export to DaVinci Resolve (XML)
- Export to Premiere Pro (XML)
- Export to Final Cut Pro (FCPXML)
- Direct video export (MP4/MOV)

## Tech Stack

### Backend
- **FastAPI** - Modern, fast Python web framework
- **SQLAlchemy** - Database ORM
- **PostgreSQL** - Primary database
- **Redis** - Caching and task queue
- **Celery** - Background task processing

### Frontend
- **React 18** - UI framework
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **Zustand** - State management
- **React Query** - Data fetching

### ML/AI
- **OpenAI Whisper** - Speech-to-text
- **PySceneDetect** - Scene detection
- **OpenCV** - Video processing
- **FFmpeg** - Video encoding/decoding

## Getting Started

### Prerequisites
- Docker and Docker Compose
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)
- FFmpeg

### Quick Start with Docker

1. Clone the repository:
```bash
git clone https://github.com/yourusername/AI-Powered-Video-Editing-Assistant.git
cd AI-Powered-Video-Editing-Assistant
```

2. Copy environment file:
```bash
cp .env.example .env
```

3. Start all services:
```bash
docker-compose up -d
```

4. Access the application:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### Local Development

#### Backend Setup

1. Create virtual environment:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
.\venv\Scripts\activate  # Windows
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Start PostgreSQL and Redis (using Docker):
```bash
docker-compose up -d db redis
```

4. Run the backend:
```bash
uvicorn app.main:app --reload
```

#### Frontend Setup

1. Install dependencies:
```bash
cd frontend
npm install
```

2. Start development server:
```bash
npm run dev
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get token
- `GET /api/v1/auth/me` - Get current user

### Projects
- `POST /api/v1/projects` - Create project
- `GET /api/v1/projects` - List projects
- `GET /api/v1/projects/{id}` - Get project details
- `PUT /api/v1/projects/{id}` - Update project
- `DELETE /api/v1/projects/{id}` - Delete project

### Footage
- `POST /api/v1/footage/{project_id}/upload` - Upload footage
- `GET /api/v1/footage/{project_id}/footage` - List footage
- `GET /api/v1/footage/{project_id}/footage/{id}/status` - Get analysis status
- `GET /api/v1/footage/{project_id}/footage/{id}/segments` - Get analyzed segments
- `GET /api/v1/footage/{project_id}/footage/{id}/transcript` - Get transcript

### Timeline
- `POST /api/v1/timeline/{project_id}/rough-cut` - Generate rough cut
- `GET /api/v1/timeline/{project_id}/timeline` - List timelines
- `PUT /api/v1/timeline/{project_id}/timeline/{id}` - Update timeline
- `GET /api/v1/timeline/{project_id}/suggestions` - Get edit suggestions

### Assets
- `GET /api/v1/assets/{project_id}/suggestions` - Get asset suggestions
- `POST /api/v1/assets/search` - Search stock assets

### Export
- `POST /api/v1/export` - Create export job
- `GET /api/v1/export/{id}` - Get export status
- `GET /api/v1/export/{id}/download` - Download export

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── endpoints/     # API route handlers
│   │   │   ├── deps.py        # Dependencies
│   │   │   └── router.py      # API router
│   │   ├── core/
│   │   │   ├── config.py      # Configuration
│   │   │   ├── database.py    # Database setup
│   │   │   └── security.py    # Auth utilities
│   │   ├── models/            # SQLAlchemy models
│   │   ├── schemas/           # Pydantic schemas
│   │   ├── services/          # Business logic
│   │   └── main.py            # Application entry
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/        # React components
│   │   ├── pages/             # Page components
│   │   ├── services/          # API services
│   │   ├── store/             # State management
│   │   └── App.tsx            # Root component
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+asyncpg://...` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `SECRET_KEY` | JWT secret key | Change in production! |
| `WHISPER_MODEL` | Whisper model size | `base` |
| `PEXELS_API_KEY` | Pexels API key (optional) | - |
| `PIXABAY_API_KEY` | Pixabay API key (optional) | - |

## Subscription Tiers

| Feature | Free | Pro | Agency |
|---------|------|-----|--------|
| Monthly Projects | 3 | 20 | Unlimited |
| Monthly Exports | 5 | 50 | Unlimited |
| Max Video Length | 10 min | 60 min | Unlimited |
| Stock Asset Access | Limited | Full | Full |
| Priority Processing | No | Yes | Yes |

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [OpenAI Whisper](https://github.com/openai/whisper) for speech recognition
- [PySceneDetect](https://github.com/Breakthrough/PySceneDetect) for scene detection
- [Pexels](https://www.pexels.com/) and [Pixabay](https://pixabay.com/) for stock assets
