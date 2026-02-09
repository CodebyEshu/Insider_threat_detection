# Insider Threat Detection System

A high-fidelity **Insider Threat Detection System** featuring a futuristic **Cyber-Ops Command Center**. Powered by an ensemble of XGBoost and Random Forest models, this platform analyzes behavioral anomalies in real-time logs (Logon, HTTP, Device, Email, File, Psychometric) and includes a fully interactive **Attack Simulator** wrapped in a custom 'Anti-Gravity' Streamlit UI.

## Features

- **Multi-Domain Threat Detection**: Analyzes 6 different behavioral domains
- **Real-Time Attack Simulation**: Interactive scenario testing with live parameter adjustment
- **Professional SecOps Dashboard**: Glassmorphic UI with neon aesthetics
- **Ensemble ML Models**: XGBoost and Random Forest classifiers
- **Batch Testing**: Process and analyze large datasets with real-time progress tracking

## Dataset

This project uses the **CERT Insider Threat Dataset v4.2** (CMU-CERT), a publicly available dataset designed for insider threat research.

### Dataset Overview
- **Source**: Carnegie Mellon University Software Engineering Institute
- **Size**: ~32.7 million records across multiple behavioral domains
- **Time Period**: 18 months of simulated enterprise activity
- **Users**: 1,000 employees with synthetic behavioral patterns

### Data Domains
The dataset includes 6 behavioral domains:

1. **Logon Events** (~60M records): Login/logout activities, timestamps, PC identifiers
2. **Device Usage** (~30M records): USB device connections, file transfers
3. **HTTP Traffic** (~2.9B records): Web browsing history, URLs visited
4. **Email Communications** (~1.4B records): Email metadata, attachments, recipients
5. **File Operations** (~194M records): File access, creation, deletion events
6. **Psychometric Data** (~1K records): Employee personality profiles (OCEAN model)

### How We Used the Dataset

#### 1. **Data Preprocessing**
- Cleaned and normalized timestamps across all domains
- Handled missing values and outliers
- Extracted temporal features (hour, day of week, time since last activity)
- Encoded categorical variables using Label Encoding

#### 2. **Feature Engineering**
- Created behavioral aggregations (e.g., login frequency, USB usage patterns)
- Generated time-based features (night activity, weekend work)
- Computed statistical features (mean, std, count) per user per domain

#### 3. **Model Training**
- Split data: 80% training, 20% testing
- Trained separate models for each domain (6 models total)
- Used ensemble approach: XGBoost + Random Forest
- Applied class balancing techniques (SMOTE) for imbalanced datasets

#### 4. **Ground Truth Labels**
- Used the provided `insiders.csv` file containing confirmed insider threat cases
- Labeled normal vs. malicious behavior based on user IDs and timestamps
- Validated against known attack scenarios

### Dataset Access
Due to the large size (4.5+ GB), the raw dataset is **not included** in this repository. 

**To obtain the dataset:**
1. Visit: [CERT Insider Threat Dataset](https://resources.sei.cmu.edu/library/asset-view.cfm?assetid=508099)
2. Download CERT r4.2
3. Extract to `data/raw/` directory in the project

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
