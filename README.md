# AI RSS Reader

A desktop RSS reader application built with Tauri (Vue 3 + Rust) and a Python FastAPI backend.

## Features

- RSS feed parsing and subscription management
- Article reading with AI-powered summarization
- Local SQLite database for offline storage
- Clean, modern desktop interface

## Prerequisites

- **Node.js**: v18 or higher
- **Rust**: Latest stable version
- **Python**: 3.9 or higher
- **npm**: Latest version

## Project Structure

```
AI_RssReader/
├── src/                 # Vue frontend source
├── src-tauri/          # Tauri/Rust backend
├── backend/            # Python FastAPI backend
├── dist/               # Built frontend assets
└── package.json        # Node dependencies
```

## Running the Application

### 1. Start the Backend

```bash
cd backend
pip install -r requirements.txt
python run.py
```

The backend API runs on `http://localhost:8000`

### 2. Start the Frontend (Development)

```bash
npm install
npm run dev
```

The frontend dev server runs on `http://localhost:1420`

### 3. Open the App

With both backend and frontend running, open the Tauri application:

```bash
npm run tauri dev
```

## Building for Production

### Build the Tauri Application

```bash
npm run tauri build
```

This will create a production build. The output is located in:

```
src-tauri/target/release/bundle/
```

Depending on your OS, the built application will be in:
- **Windows**: `.exe` installer in `src-tauri/target/release/bundle/msi/`
- **macOS**: `.dmg` in `src-tauri/target/release/bundle/dmg/`
- **Linux**: `.deb` or `.AppImage` in `src-tauri/target/release/bundle/`

## Testing

1. Start the backend: `cd backend && python run.py`
2. Start the frontend dev server: `npm run dev`
3. Open the Tauri app: `npm run tauri dev`

## Tech Stack

- **Frontend**: Vue 3, Vite, TypeScript, Pinia
- **Desktop Framework**: Tauri 2.0
- **Backend**: Python, FastAPI, SQLAlchemy
- **Database**: SQLite

## Notes

- The frontend expects the backend API at `http://localhost:8000`
- For production builds, ensure the backend URL is correctly configured
- The application requires an internet connection for RSS feed fetching
