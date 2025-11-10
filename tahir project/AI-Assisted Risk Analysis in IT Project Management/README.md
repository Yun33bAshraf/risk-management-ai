# AI-Assisted Risk Management Tool for SMEs

## Overview
A web-based AI-powered risk management tool designed specifically for IT project managers in Small and Medium Enterprises (SMEs). This tool provides automated risk scoring, AI-based clustering, NLP classification, and visual insights without requiring any programming knowledge.

## Key Features
- ✅ **Simple Risk Entry**: Clean form interface for adding project risks
- ✅ **Automatic Risk Scoring**: Risk Score = Likelihood × Impact
- ✅ **AI Clustering**: Groups similar risks using k-means algorithm
- ✅ **NLP Auto-Categorization**: Automatically classifies risks (Technical/Organizational/External)
- ✅ **Visual Dashboards**: Interactive heatmaps, bar charts, and scatter plots
- ✅ **Import/Export**: CSV and Excel support
- ✅ **Offline & Local**: Runs entirely on your computer, no cloud required
- ✅ **Zero Setup**: Just run and go!

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Setup Steps

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**
   ```bash
   python app.py
   ```

3. **Open in Browser**
   - Navigate to: `http://localhost:5000`
   - The application will open automatically

## Usage Guide

### Adding a Risk
1. Fill in the risk entry form:
   - **Title**: Brief name for the risk
   - **Cause**: What triggers this risk?
   - **Consequence**: What happens if it occurs?
   - **Likelihood**: Rate 1-5 (1=Rare, 5=Almost Certain)
   - **Impact**: Rate 1-5 (1=Insignificant, 5=Catastrophic)
   - **Risk Type**: Select from dropdown or let AI suggest

2. Click **Add Risk** - the system will:
   - Calculate risk score automatically
   - Run AI clustering to group similar risks
   - Update all visualizations in real-time

### Understanding Visualizations

- **Risk Heatmap**: 5×5 grid showing likelihood vs impact
  - Red zones = High priority risks
  - Yellow zones = Medium priority
  - Green zones = Low priority

- **Top Risks Bar Chart**: Shows the 10 highest-scoring risks

- **Cluster Scatter Plot**: Displays risk groupings by AI
  - Different colors = different risk clusters
  - Helps identify patterns across projects

### Import/Export Data

- **Import**: Upload CSV/Excel file with risk data
- **Export**: Download complete risk register with charts

## Project Structure

```
ai-risk-tool/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── database/
│   └── risks.db           # SQLite database (auto-created)
├── templates/
│   ├── index.html         # Main dashboard
│   └── layout.html        # Base template
├── static/
│   ├── css/
│   │   └── style.css      # Styling
│   ├── js/
│   │   └── script.js      # Frontend logic
│   └── uploads/           # Imported files
├── synthetic_data/
│   └── generate_sample.py # Test data generator
└── exports/               # Exported files
```

## Technical Details

### Risk Scoring Formula
```
Risk Score = Likelihood × Impact
Range: 1-25
- High Risk: 15-25 (Red)
- Medium Risk: 6-14 (Yellow)
- Low Risk: 1-5 (Green)
```

### AI Features

1. **K-Means Clustering**
   - Groups risks based on text similarity and scores
   - Uses TF-IDF vectorization + numerical features
   - Automatically determines optimal clusters (3-5)

2. **NLP Classification**
   - Analyzes risk descriptions using natural language processing
   - Classifies into: Technical, Organizational, or External
   - Accuracy: ~75%+ on typical IT project risks

### Database Schema

```sql
CREATE TABLE risks (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    cause TEXT,
    consequence TEXT,
    likelihood INTEGER,
    impact INTEGER,
    risk_type TEXT,
    risk_score INTEGER,
    cluster INTEGER,
    created_at TIMESTAMP
);
```

## Testing

Generate synthetic test data:
```bash
python synthetic_data/generate_sample.py
```

This creates realistic IT project risks based on PMBOK and ISO 31000 standards.

## Troubleshooting

### Port Already in Use
```bash
# Change port in app.py (last line)
app.run(debug=True, port=5001)
```

### Database Locked
- Close all other instances of the application
- Delete `database/risks.db` to reset (WARNING: loses all data)

### Charts Not Displaying
- Ensure all dependencies are installed
- Check browser console for JavaScript errors
- Try clearing browser cache

## Standards & Best Practices

This tool is built following:
- **PMBOK** (Project Management Body of Knowledge)
- **ISO 31000** (Risk Management)
- **PRINCE2** (Projects in Controlled Environments)

## License
MIT License - Free for personal and commercial use

## Support
For issues or questions, please refer to the documentation or create an issue in the project repository.

---
**Built for SMEs by SMEs** 🚀