# PantryPal 🍽️

PantryPal is an AI-powered weekly meal planning assistant that uses large language models (LLMs) to help you plan, prep, and shop smarter.

### 👩‍🍳 Built by fellow techies — for busy families, foodies, and everyone in between.

---

## 🚀 What It Does

- ✨ **Recipe Ingestion**: Extract recipes from YouTube links, food blogs, or manual entry
- 📅 **Meal Scheduling**: Schedule meals for specific times (e.g., "add pulao for Monday lunch")
- 🗓️ **Weekly Calendar View**: See your meal plans for the week in an organized calendar interface
- 🛒 **Grocery List Generation**: Get a comprehensive list of all ingredients needed for the week
- 🧠 **LLM-Powered**: Uses LLMs to extract recipe metadata and enhance parsing

---

## 🧱 Tech Stack

- **Backend:** Python 3.12+ with FastAPI
- **Frontend:** Streamlit for the web interface
- **Database:** PostgreSQL
- **LLM Integration:** OpenAI / local LLMs
- **Recipe Parsing:** BeautifulSoup, yt-dlp, or similar

---

## 🎯 Poetry Migration Complete

### **Files Removed (No Longer Needed)**
- ✅ `requirements.txt` - Replaced by `pyproject.toml`
- ✅ `setup.py` - Poetry handles package configuration
- ✅ `Makefile` - Poetry commands replace make commands
- ✅ `scripts/setup_venv.py` - Poetry handles virtual environments
- ✅ `setup.sh` - Poetry commands are cross-platform
- ✅ `setup.bat` - Poetry commands are cross-platform

### **Files Updated**

#### **1. `pyproject.toml` - Poetry Configuration**
- ✅ Converted to Poetry format
- ✅ Added all dependencies with proper version constraints
- ✅ Separated dev dependencies into `[tool.poetry.group.dev.dependencies]`
- ✅ Added Poetry scripts for easy command execution
- ✅ Maintained all tool configurations (black, mypy, pytest)

#### **2. `README.md` - Updated Documentation**
- ✅ Added Poetry installation instructions
- ✅ Updated setup instructions to use Poetry commands
- ✅ Added Poetry-specific virtual environment management
- ✅ Updated project structure to reflect Poetry usage
- ✅ Added development setup instructions

#### **3. `.gitignore` - Poetry Support**
- ✅ Added Poetry-specific ignore patterns
- ✅ Maintained existing ignore patterns

## 🚀 New Poetry Workflow

### **Quick Start**
```bash
# Clone and setup
git clone https://github.com/your-username/pantrypal.git
cd pantrypal

# Install dependencies
poetry install

# Setup environment
cp env.example .env
# Edit .env with your configuration

# Initialize database
poetry run python scripts/init_db.py

# Run the application
poetry run streamlit run app/main.py
```

### **Development Setup**
```bash
# Install with dev dependencies
poetry install --with dev

# Activate virtual environment
poetry shell

# Run tests
poetry run pytest

# Format code
poetry run black app/ tests/

# Type checking
poetry run mypy app/
```

### **Common Poetry Commands**
```bash
poetry install          # Install dependencies
poetry add package      # Add new dependency
poetry add --group dev package  # Add dev dependency
poetry remove package   # Remove dependency
poetry update          # Update dependencies
poetry show            # Show installed packages
poetry run command     # Run command in venv
poetry shell           # Activate virtual environment
```

## ✅ Benefits of Poetry

1. **Modern Dependency Management**: Poetry uses `pyproject.toml` (PEP 518)
2. **Lock File**: `poetry.lock` ensures reproducible builds
3. **Virtual Environment Management**: Automatic venv creation and management
4. **Cross-Platform**: Works consistently on Windows, macOS, and Linux
5. **Development Tools**: Easy separation of dev and production dependencies
6. **Scripts**: Built-in script execution with `poetry run`

The project is now fully configured for Poetry and ready for development! 🎉

### Environment Variables

Create a `.env` file with the following variables:

```env
DATABASE_URL=postgresql://username:password@localhost:5432/pantrypal
OPENAI_API_KEY=your_openai_api_key_here
SECRET_KEY=your_secret_key_here
```

---

## 📁 Project Structure

```
pantrypal/
├── app/                    # Main application code
│   ├── main.py            # Streamlit frontend
│   ├── api/               # FastAPI backend
│   ├── models/            # Database models
│   ├── services/          # Business logic
│   │   ├── agent.py       # LangGraph agent
│   │   └── recipe_parser.py
│   └── utils/             # Utility functions
├── scripts/               # Database and setup scripts
├── tests/                 # Test files
├── examples/              # Example usage
├── pyproject.toml         # Poetry configuration
├── .env.example          # Environment variables template
└── README.md             # This file
```

## 🔌 API Endpoints

### Chat Endpoints
- `POST /chat` - Chat with the AI assistant (streaming)
- `GET /chat/session/{session_id}` - Get session state
- `DELETE /chat/session/{session_id}` - Clear session

### Recipe Endpoints
- `GET /recipes` - Get all recipes
- `POST /recipes` - Create new recipe
- `GET /recipes/{recipe_id}` - Get specific recipe
- `POST /recipes/parse-youtube` - Parse recipe from YouTube
- `POST /recipes/parse-blog` - Parse recipe from blog

### Meal Planning Endpoints
- `GET /meal-plans` - Get all meal plans
- `POST /meal-plans` - Create meal plan
- `GET /meal-plans/weekly` - Get weekly meal plan

### Grocery List Endpoints
- `GET /grocery-list` - Get grocery list
- `POST /grocery-list` - Add item to grocery list
- `POST /grocery-list/generate` - Generate from meal plan

---

## 🚀 Features

### 🤖 AI Chat Assistant
- **LangGraph-powered conversation agent** for natural meal planning
- **Streaming responses** for real-time interaction
- **Session management** to maintain conversation context
- **Intent recognition** for meal planning, recipe search, and preference updates
- **Tool integration** for recipe search and meal scheduling

### Recipe Management
- Add recipes manually with ingredients and instructions
- Extract recipes from YouTube cooking videos
- Parse recipes from food blogs and websites
- Store recipe metadata (ingredients, cooking time, difficulty, etc.)

### Meal Planning
- Schedule meals for specific days and times
- View weekly meal calendar
- Edit and reschedule meals
- Bulk meal planning for the week

### Shopping Assistant
- Generate grocery lists based on weekly meal plan
- Categorize ingredients by store section
- Track pantry items and suggest missing ingredients
- Export shopping lists in various formats

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.