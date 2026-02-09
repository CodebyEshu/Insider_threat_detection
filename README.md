# Insider Threat Detection System

A high-fidelity **Insider Threat Detection System** featuring a futuristic **Cyber-Ops Command Center**. Powered by an ensemble of XGBoost and Random Forest models, this platform analyzes behavioral anomalies in real-time logs (Logon, HTTP, Device, Email, File, Psychometric) and includes a fully interactive **Attack Simulator** wrapped in a custom 'Anti-Gravity' Streamlit UI.

## Features

- **Multi-Domain Threat Detection**: Analyzes 6 different behavioral domains
- **Real-Time Attack Simulation**: Interactive scenario testing with live parameter adjustment
- **Professional SecOps Dashboard**: Glassmorphic UI with neon aesthetics
- **Ensemble ML Models**: XGBoost and Random Forest classifiers
- **Batch Testing**: Process and analyze large datasets with real-time progress tracking

## Tech Stack

- **Frontend**: Streamlit with custom CSS (Glassmorphism, Anti-Gravity effects)
- **Backend**: Python with XGBoost, scikit-learn
- **ML Models**: Ensemble learning (XGBoost + Random Forest)
- **Data Processing**: Pandas, NumPy

## Installation

```bash
# Clone the repository
git clone https://github.com/CodebyEshu/Insider_threat_detection.git
cd Insider_threat_detection

# Install dependencies
pip install streamlit pandas numpy scikit-learn xgboost joblib requests streamlit-lottie

# Run the application
cd source
streamlit run frontend.py
```

## Usage

1. **Threat Analytics**: Upload and analyze batch testing data
2. **Attack Simulator**: Simulate various insider threat scenarios
3. **Entity Profiling**: Analyze user risk profiles

## Project Structure

```
Project/
├── source/
│   ├── frontend.py    # Streamlit UI
│   └── backend.py     # ML Engine & Models
├── .gitignore
└── README.md
```

## Author

**CodebyEshu**  
Email: codefromeshwar@gmail.com

## License

MIT License
