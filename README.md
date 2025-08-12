# WorkBuddy - Complete Wellness & Productivity Suite

A comprehensive wellness and productivity tracking application consisting of a modern Windows desktop GUI app and a connected web dashboard for monitoring and analytics.

## 🎯 Project Overview

WorkBuddy combines traditional productivity methodologies like the Pomodoro Technique with advanced wellness features including energy tracking, guided meditation, ambient soundscapes, and intelligent health reminders.

### Key Features

**Desktop Application (Python/Tkinter):**
- 🎯 Pomodoro focus sessions with customizable durations
- 📊 Automatic application usage tracking
- 🧘 5 guided meditation types with progress tracking
- 🔋 Energy level tracking with AI-powered insights
- 🎧 8 ambient soundscapes with real-time generation
- ⚠️ Modal blocking break reminders (non-dismissible)
- 📈 Comprehensive analytics with productivity scoring
- 🔒 Privacy-first design (all data stored locally)

**Web Application (React/Node.js):**
- 🌐 Beautiful responsive landing page
- 🔐 JWT-based authentication system
- 📊 Admin/Manager dashboard with analytics
- 📈 Interactive charts and data visualization
- 👥 User management for organizations
- 🔄 Optional data sync from desktop app

## 🏗️ Architecture

```
WorkBuddy/
├── 📱 Desktop App (Python/Tkinter)
│   ├── gui_main.py           # Main GUI application
│   ├── gui/                  # GUI components
│   ├── tracker/              # Core tracking modules
│   ├── db/                   # SQLite database
│   └── desktop_sync.py       # Web sync functionality
│
├── 🌐 Web App (React/Node.js)
│   ├── backend/              # Node.js/Express API
│   │   ├── server.js         # Main server
│   │   ├── models/           # MongoDB models
│   │   ├── routes/           # API routes
│   │   └── middleware/       # Auth & error handling
│   │
│   └── frontend/             # React/TypeScript
│       ├── src/
│       ├── components/       # Reusable components
│       ├── pages/            # Page components
│       └── contexts/         # React contexts
│
└── 📚 Documentation & Config
    ├── README.md             # This file
    ├── requirements.txt      # Python dependencies
    └── setup/                # Setup scripts
```

## 🚀 Quick Start

### Prerequisites

- **Python 3.11+** (for desktop app)
- **Node.js 16+** (for web app)
- **MongoDB** (for web app database)
- **Windows OS** (for desktop app - uses Windows APIs)

### Desktop Application Setup

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd WorkBuddy
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv workbuddy-env
   workbuddy-env\Scripts\activate  # Windows
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the desktop app:**
   ```bash
   # CLI version
   python main.py
   
   # GUI version
   python gui_main.py
   ```

### Web Application Setup

1. **Backend Setup:**
   ```bash
   cd web-app/backend
   npm install
   
   # Copy environment file
   copy env.example .env
   # Edit .env with your configuration
   
   # Start MongoDB (ensure it's running)
   # Start the backend
   npm run dev
   ```

2. **Frontend Setup:**
   ```bash
   cd web-app/frontend
   npm install
   npm run dev
   ```

3. **Access the applications:**
   - Web Frontend: http://localhost:3000
   - Backend API: http://localhost:3001
   - Desktop App: Run `python gui_main.py`

## 🔧 Configuration

### Desktop App Settings

Edit `config/gui_settings.json`:
```json
{
  "theme": "light",
  "auto_start_tracking": true,
  "minimize_to_tray": true,
  "show_notifications": true,
  "work_hours": {
    "start": "09:00",
    "end": "17:00"
  },
  "focus_duration": 25,
  "break_duration": 5,
  "long_break_duration": 15,
  "data_sync_enabled": false,
  "api_endpoint": "http://localhost:3001/api"
}
```

### Web App Environment

Backend `.env` configuration:
```bash
# Server
PORT=3001
NODE_ENV=development

# Database
MONGODB_URI=mongodb://localhost:27017/workbuddy

# JWT
JWT_SECRET=your_super_secure_jwt_secret_key
JWT_EXPIRE=24h

# CORS
FRONTEND_URL=http://localhost:3000
```

## 📊 Data Synchronization

The desktop app can optionally sync data to the web dashboard:

1. **Enable sync in desktop settings**
2. **Create web account** at http://localhost:3000/register
3. **Login in desktop app** sync settings
4. **Data automatically syncs** every 5 minutes

### Synced Data Types:
- Application usage statistics
- Focus session records
- Energy level check-ins
- Meditation session data
- Daily productivity scores

## 🎨 Features Deep Dive

### Desktop Application

**Focus Sessions:**
- Customizable Pomodoro timers (15-120 minutes)
- Automatic break suggestions
- Progress tracking with completion rates
- Session analytics and insights

**Wellness Tracking:**
- Energy level check-ins (1-10 scale)
- 5 guided meditation types
- Wellness score calculation
- Personalized insights and recommendations

**Activity Monitoring:**
- Automatic app usage tracking
- Productivity categorization
- Screen time analytics
- Idle time detection

**Soundscapes:**
- 8 ambient sound types
- Real-time sound generation
- Volume controls
- Timer functionality

### Web Application

**Landing Page:**
- Modern responsive design
- Feature showcase
- Download links
- Demo videos

**Admin Dashboard:**
- User analytics overview
- Productivity metrics
- Wellness trends
- Interactive charts

**Authentication:**
- JWT-based security
- Role-based access (admin/manager/user)
- HTTP-only cookies
- Refresh token rotation

## 🔒 Security & Privacy

### Desktop App:
- **Local data storage** - SQLite database
- **No external tracking** - zero data transmission by default
- **Optional sync** - user must explicitly enable
- **Encrypted settings** - sensitive data protection

### Web App:
- **JWT authentication** with secure HTTP-only cookies
- **Password hashing** with bcrypt (cost factor 12)
- **CORS protection** with configurable origins
- **Rate limiting** to prevent abuse
- **Input validation** with comprehensive sanitization

## 📦 Building & Deployment

### Desktop App Executable

```bash
# Install PyInstaller
pip install pyinstaller

# Build executable
pyinstaller --onefile --windowed gui_main.py

# Executable will be in dist/ folder
```

### Web App Production

**Backend:**
```bash
cd web-app/backend
npm run build
npm start
```

**Frontend:**
```bash
cd web-app/frontend
npm run build
# Serve dist/ folder with your web server
```

## 🧪 Testing

### Desktop App Tests
```bash
# Run component tests
python -m pytest tests/

# Test specific modules
python tracker/focus_session.py
python tracker/energy_tracker.py
```

### Web App Tests
```bash
# Backend tests
cd web-app/backend
npm test

# Frontend tests
cd web-app/frontend
npm test
```

## 📈 Performance & Optimization

### Desktop App:
- **Multi-threaded architecture** - UI never freezes
- **Efficient polling** - 5-second intervals for tracking
- **Memory management** - automatic cleanup of old data
- **Resource monitoring** - minimal CPU/RAM usage

### Web App:
- **React Query caching** - reduced API calls
- **Code splitting** - faster load times
- **Image optimization** - compressed assets
- **Database indexing** - optimized queries

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

### Development Guidelines:
- Follow PEP 8 for Python code
- Use TypeScript for React components
- Add tests for new features
- Update documentation
- Ensure cross-platform compatibility

## 📋 API Documentation

### Authentication Endpoints
```
POST /api/auth/register    # User registration
POST /api/auth/login       # User login
POST /api/auth/logout      # User logout
GET  /api/auth/me          # Get current user
POST /api/auth/refresh     # Refresh token
```

### Dashboard Endpoints
```
GET  /api/dashboard/stats     # Dashboard statistics
GET  /api/dashboard/analytics # Analytics data
GET  /api/dashboard/users     # User management
```

### Sync Endpoints
```
POST /api/sync/app-usage      # Sync app usage data
POST /api/sync/focus-sessions # Sync focus sessions
POST /api/sync/energy-levels  # Sync energy data
POST /api/sync/meditation     # Sync meditation data
```

## 🐛 Troubleshooting

### Common Issues:

**Desktop App:**
- **"Activity tracker failed"** - Windows API permissions issue
- **"Sounds not playing"** - pygame/audio driver problem
- **"Database errors"** - SQLite file permissions

**Web App:**
- **"Connection refused"** - MongoDB not running
- **"CORS errors"** - Check allowed origins in .env
- **"Token invalid"** - JWT secret mismatch

### Debug Mode:
```bash
# Desktop app with debug logging
python gui_main.py --debug

# Backend with debug mode
NODE_ENV=development npm run dev

# Frontend with verbose logging
npm run dev -- --debug
```

## 📞 Support

- **Issues:** GitHub Issues tracker
- **Discussions:** GitHub Discussions
- **Documentation:** `/docs` folder
- **Examples:** `/examples` folder

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Pomodoro Technique** - Francesco Cirillo
- **Meditation content** - Mindfulness practices
- **Sound generation** - NumPy and Wave libraries
- **UI/UX inspiration** - Modern productivity apps

---

**Built with ❤️ for better work-life balance and productivity.** 