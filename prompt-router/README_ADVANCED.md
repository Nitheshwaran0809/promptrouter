# 🚀 Advanced Prompt Router System

A professional AI-powered prompt routing system with intelligent agent selection and modern web interface.

## ✨ Features

### 🧠 Intelligent Routing
- **Groq LLM Integration**: Uses Groq's Llama3-8B model for context extraction
- **Multi-Agent Architecture**: 10 specialized agents for different domains
- **Confidence Scoring**: Advanced scoring algorithm for agent selection
- **Fallback Mechanisms**: Robust keyword-based fallback when API fails

### 🎨 Professional UI/UX
- **Modern Design**: Glass morphism effects with gradient backgrounds
- **Dark/Light Theme**: Toggle between themes with smooth transitions
- **Responsive Layout**: Works perfectly on desktop, tablet, and mobile
- **Real-time Analytics**: Live charts and statistics dashboard
- **Smooth Animations**: Fade-ins, hover effects, and loading indicators

### 📊 Advanced Analytics
- **Usage Statistics**: Track requests, confidence scores, and success rates
- **Agent Distribution**: Visual charts showing agent usage patterns
- **Real-time Monitoring**: Live activity feed and performance metrics
- **Historical Data**: Persistent routing history and trends

### 🔧 Technical Excellence
- **FastAPI Backend**: High-performance async API with automatic documentation
- **Type Safety**: Full Pydantic models and type hints
- **Error Handling**: Comprehensive error handling and graceful degradation
- **Scalable Architecture**: Modular design for easy extension

## 🏗️ Architecture

```
prompt-router/
├── 📁 agents/                 # Specialized AI agents
│   ├── coding_agent.py       # Programming assistance
│   ├── marketing_agent.py    # Marketing strategies
│   ├── recipe_agent.py       # Cooking recipes
│   ├── rnd_agent.py          # Research & development
│   ├── ux_agent.py           # User experience design
│   ├── data_science_agent.py # Data analysis
│   ├── support_agent.py      # Customer support
│   ├── qa_agent.py           # Quality assurance
│   ├── devops_agent.py       # DevOps operations
│   └── pm_agent.py           # Project management
├── 📁 web/                   # Web interface
│   ├── 📁 templates/         # HTML templates
│   │   └── index.html        # Main UI
│   └── 📁 static/            # Static assets
├── 📄 extractor.py           # Context extraction with Groq
├── 📄 router.py              # Intelligent routing engine
├── 📄 app.py                 # FastAPI web server
├── 📄 main.py                # Core system integration
├── 📄 start.py               # Startup script
├── 📄 requirements.txt       # Dependencies
└── 📄 rules.json             # Routing rules
```

## 🚀 Quick Start

### 1. Installation & Setup

```bash
# Clone or navigate to the project directory
cd prompt-router

# Run the startup script (handles everything automatically)
python start.py
```

The startup script will:
- ✅ Install all required dependencies
- ✅ Test Groq API connectivity
- ✅ Start the web server at http://localhost:8000

### 2. Access the Interface

Open your browser and navigate to:
- **Main Interface**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/api/health

## 🎯 Available Agents

| Agent | Specialization | Use Cases |
|-------|----------------|-----------|
| 🔧 **Coding Assistant** | Programming & Development | Code writing, debugging, algorithms |
| 📈 **Marketing Strategist** | Business & Marketing | Campaigns, SEO, social media |
| 👨‍🍳 **Recipe Master** | Cooking & Culinary | Recipes, cooking tips, meal planning |
| 🔬 **R&D Specialist** | Research & Innovation | Experiments, studies, innovation |
| 🎨 **UX Designer** | User Experience | UI/UX design, wireframes, interfaces |
| 📊 **Data Scientist** | Data Analysis | Statistics, ML, data insights |
| 🛠️ **Support Specialist** | Customer Support | Troubleshooting, help, assistance |
| ✅ **QA Engineer** | Quality Assurance | Testing, validation, quality control |
| 🚀 **DevOps Engineer** | Operations & Deployment | CI/CD, infrastructure, deployment |
| 📋 **Project Manager** | Project Management | Planning, timelines, coordination |

## 🔧 Configuration

### Environment Variables
```bash
# Optional: Set Groq API key as environment variable
export GROQ_API_KEY="your_groq_api_key_here"
```

### Customizing Agents
Edit `rules.json` to modify routing rules:
```json
{
  "agents": {
    "custom_agent": {
      "domains": ["custom_domain"],
      "intents": ["custom_intent"],
      "keywords": ["custom", "keywords"],
      "priority": 1
    }
  }
}
```

## 📡 API Endpoints

### Core Endpoints
- `POST /api/route` - Process and route a prompt
- `GET /api/agents` - Get available agents list
- `GET /api/analytics` - Get system analytics
- `GET /api/health` - Health check

### Example API Usage
```python
import requests

# Route a prompt
response = requests.post("http://localhost:8000/api/route", json={
    "prompt": "Help me write a Python function to sort data",
    "user_id": "user123"
})

result = response.json()
print(f"Selected Agent: {result['routing_decision']['agent']}")
print(f"Confidence: {result['routing_decision']['confidence']}")
```

## 🎨 UI Features

### Modern Design Elements
- **Glass Morphism**: Translucent cards with backdrop blur
- **Gradient Backgrounds**: Beautiful color transitions
- **Smooth Animations**: Fade-ins, hover effects, loading states
- **Responsive Grid**: Adapts to all screen sizes
- **Dark/Light Theme**: Toggle with smooth transitions

### Interactive Components
- **Real-time Processing**: Live typing indicators and progress
- **Agent Cards**: Hover effects and visual feedback
- **Analytics Dashboard**: Interactive charts and metrics
- **Responsive Forms**: Smart validation and UX patterns

## 📊 Analytics & Monitoring

### Metrics Tracked
- **Total Requests**: Number of prompts processed
- **Agent Distribution**: Usage patterns across agents
- **Confidence Scores**: Average routing confidence
- **Processing Time**: Performance metrics
- **Success Rate**: System reliability stats

### Real-time Dashboard
- **Live Activity Feed**: Recent routing decisions
- **Usage Charts**: Visual representation of data
- **Performance Metrics**: System health indicators
- **Historical Trends**: Long-term usage patterns

## 🔒 Security & Best Practices

### API Security
- Input validation with Pydantic models
- Error handling without sensitive data exposure
- Rate limiting ready (can be added with middleware)

### Data Privacy
- No persistent storage of user prompts by default
- Configurable data retention policies
- Secure API key handling

## 🚀 Deployment Options

### Local Development
```bash
python start.py
```

### Production Deployment
```bash
# Using Gunicorn
pip install gunicorn
gunicorn app:app -w 4 -k uvicorn.workers.UnicornWorker

# Using Docker (create Dockerfile)
docker build -t prompt-router .
docker run -p 8000:8000 prompt-router
```

### Cloud Deployment
- **Heroku**: Ready for Heroku deployment
- **AWS/GCP**: Compatible with cloud platforms
- **Vercel/Netlify**: Frontend can be deployed separately

## 🔧 Troubleshooting

### Common Issues

**Groq API Connection Failed**
```bash
# Check API key
python -c "from groq import Groq; print('API key valid')"

# System will use fallback extraction automatically
```

**Port Already in Use**
```bash
# Change port in app.py or kill existing process
lsof -ti:8000 | xargs kill -9  # macOS/Linux
netstat -ano | findstr :8000   # Windows
```

**Missing Dependencies**
```bash
# Reinstall requirements
pip install -r requirements.txt --force-reinstall
```

## 🤝 Contributing

### Adding New Agents
1. Create agent file in `agents/` directory
2. Implement `respond(prompt)` function
3. Update `rules.json` with routing rules
4. Add agent info to `app.py` agents list

### Customizing UI
1. Edit `web/templates/index.html` for layout changes
2. Modify CSS classes for styling updates
3. Add new Alpine.js components for functionality

## 📝 License

This project is open source and available under the MIT License.

## 🎉 Demo & Examples

### Example Prompts to Try

**Coding Request**:
```
"Help me write a Python function to sort a list of dictionaries by multiple keys"
```

**Marketing Request**:
```
"Create a social media marketing campaign for a new eco-friendly water bottle"
```

**Recipe Request**:
```
"I need a chocolate cake recipe that serves 8 people for a birthday party"
```

**Data Science Request**:
```
"Analyze this dataset and find correlations between customer age and purchase behavior"
```

---

## 🌟 Key Highlights

✅ **Professional Grade**: Enterprise-ready architecture and design  
✅ **Modern UI/UX**: Glass morphism, dark theme, responsive design  
✅ **AI-Powered**: Groq LLM integration with intelligent fallbacks  
✅ **Real-time Analytics**: Live dashboards and performance monitoring  
✅ **Scalable**: Modular architecture for easy extension  
✅ **Production Ready**: Comprehensive error handling and security  

**Ready to revolutionize your prompt routing experience!** 🚀
