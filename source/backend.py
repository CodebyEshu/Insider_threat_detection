import pandas as pd
import numpy as np
import joblib
import json
import os
import random
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns
from xgboost import XGBClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.model_selection import RandomizedSearchCV, train_test_split

# --- CONFIGURATION ---
ARTIFACTS_DIR = '../artifacts'
PLOTS_DIR = '../reports'

if not os.path.exists(ARTIFACTS_DIR):
    os.makedirs(ARTIFACTS_DIR)
if not os.path.exists(PLOTS_DIR):
    os.makedirs(PLOTS_DIR)

DOMAINS = ['logon', 'http', 'device', 'file', 'email', 'psychometric']
TARGET_COL = 'is_insider_threat'

class InsiderThreatEngine:
    """
    The Core Backend Logic for the Insider Threat Detection System.
    Handles Training, Data Preparation, and Inference.
    """
    def __init__(self):
        self.models = {}
        self.encoders = {}
        self.features_meta = {}
        self.metrics = {}
        self.load_artifacts()

    def load_artifacts(self):
        """Loads models, encoders, and metrics from disk."""
        # Load Features Meta
        feat_path = os.path.join(ARTIFACTS_DIR, 'features.json')
        if os.path.exists(feat_path):
            with open(feat_path, 'r') as f:
                self.features_meta = json.load(f)
                
        # Load Metrics
        metrics_path = os.path.join(ARTIFACTS_DIR, "model_metrics.json")
        if os.path.exists(metrics_path):
            with open(metrics_path, 'r') as f:
                self.metrics = json.load(f)

        # Load Models & Encoders
        for domain in DOMAINS:
            mp = os.path.join(ARTIFACTS_DIR, f"model_{domain}.pkl")
            ep = os.path.join(ARTIFACTS_DIR, f"encoders_{domain}.pkl")
            
            if os.path.exists(mp):
                self.models[domain] = joblib.load(mp)
            if os.path.exists(ep):
                self.encoders[domain] = joblib.load(ep)
                
    def clean_source_name(self, raw_source):
        """Identifies the domain from a source string."""
        s = str(raw_source).lower()
        for d in DOMAINS:
            if d in s: return d
        return None

    def prepare_vector(self, domain, row_dict):
        """
        Transforms a raw dictionary (from CSV or UI) into the model-ready feature vector.
        """
        if domain not in self.features_meta:
            return None
            
        df = pd.DataFrame([row_dict])
        expected_cols = self.features_meta[domain]
        
        # 1. Date Derivation
        date_cols = [c for c in df.columns if 'date' in c.lower()]
        for c in date_cols:
            try:
                df[c] = pd.to_datetime(df[c], errors='coerce')
                df[c + '_hour'] = df[c].dt.hour
                df[c + '_weekday'] = df[c].dt.weekday
            except:
                pass
                
        # 2. Strict Feature Selection
        final_df = pd.DataFrame()
        for col in expected_cols:
            if col in df.columns:
                final_df[col] = df[col]
            else:
                final_df[col] = 0 # Default 0
                
        # 3. Encoding
        if domain in self.encoders:
            domain_les = self.encoders[domain]
            for col, le in domain_les.items():
                if col in final_df.columns:
                    val = str(final_df[col].iloc[0])
                    # Handle unknown labels safely
                    if val in le.classes_:
                        final_df[col] = le.transform([val])
                    else:
                        final_df[col] = 0 # Fallback
                        
        # 4. Final Cleanup
        final_df.fillna(0, inplace=True)
        
        # Ensure Numeric for XGBoost
        for col in final_df.select_dtypes(include=['object']):
            final_df[col] = final_df[col].astype('category').cat.codes
            
        return final_df

    def predict_vector(self, domain, feature_df):
        """
        Runs prediction on a single vector dataframe for a specific domain.
        Returns: (prediction_int, confidence_float)
        """
        if domain not in self.models: return None, 0.0
        try:
            model = self.models[domain]
            # Predict Proba if available
            if hasattr(model, "predict_proba"):
                probs = model.predict_proba(feature_df)[0]
                # Assuming binary classification where index 1 is threat
                score = probs[1]
                pred = int(score >= 0.5)
                return pred, score
            else:
                pred = int(model.predict(feature_df)[0])
                return pred, 1.0 if pred == 1 else 0.0
        except Exception as e:
            print(f"Prediction Error ({domain}): {e}")
            return 0, 0.0

    def predict_user_risk(self, user_profile_domains):
        """
        Aggregates risk across multiple domains for a single user (Ensemble Logic).
        Input: {'logon': {data}, 'http': {data}, ...}
        """
        votes = []
        details = {}

        for domain, features_dict in user_profile_domains.items():
            if domain in self.models:
                try:
                    # Prepare
                    final_df = self.prepare_vector(domain, features_dict)
                    if final_df is not None:
                        pred, _ = self.predict_vector(domain, final_df)
                        votes.append(pred)
                        verdict_str = "Threat" if pred == 1 else "Safe"
                        details[f"{domain}_model"] = verdict_str
                    else:
                        details[f"{domain}_model"] = "No Data"
                except Exception as e:
                    details[f"{domain}_model"] = "Error"
            else:
                pass # Domain not trained

        if not votes:
            return {
                "final_verdict": "UNKNOWN",
                "risk_score": 0.0,
                "reason": "No valid models ran.",
                "details": details
            }

        risk_score = (sum(votes) / len(votes)) * 100
        final_verdict = "MALIGN" if risk_score > 50 else "BENIGN"

        return {
            "final_verdict": final_verdict,
            "risk_score": risk_score,
            "details": details,
            "reason": None
        }

    def train_all_models(self):
        """
        Executes the Training Pipeline: EDA, Cleaning, Tuning (XGB vs RF), and Saving.
        """
        print("Starting Training Pipeline...")
        new_metrics = {}
        new_features = {}

        def tune_and_evaluate(model_name, model, params, X_train, y_train, X_val, y_val):
            # Optimized subsampling for speed
            search = RandomizedSearchCV(estimator=model, param_distributions=params, n_iter=5, scoring='f1', cv=2, verbose=0, random_state=42, n_jobs=-1)
            if len(X_train) > 50000:
                indices = np.random.choice(len(X_train), 20000, replace=False)
                search.fit(X_train.iloc[indices], y_train.iloc[indices])
                best_model = search.best_estimator_
                best_model.fit(X_train, y_train) # Refit on full
            else:
                search.fit(X_train, y_train)
                best_model = search.best_estimator_
            
            best_params = search.best_params_
            y_pred = best_model.predict(X_val)
            metrics = {
                'accuracy': accuracy_score(y_val, y_pred),
                'precision': precision_score(y_val, y_pred, zero_division=0),
                'recall': recall_score(y_val, y_pred, zero_division=0),
                'f1': f1_score(y_val, y_pred, zero_division=0)
            }
            cm = confusion_matrix(y_val, y_pred)
            return best_model, metrics, best_params, cm

        for domain in DOMAINS:
            print(f"\nProcessing {domain}...")
            # Load Data Logic
            filename = f"../data/processed/train_{domain}.csv"
            if not os.path.exists(filename): continue

            # ... (Simplified loading logic reused from previous scripts) ...
            try:
                # Basic load for brevity, assuming data is clean enough or user runs prepare_data separately
                # Implementing simple sampling for huge files
                if domain in ['http', 'email']:
                     df = pd.read_csv(filename, nrows=1000000) # Limit load for 'single code' performance
                else:
                     df = pd.read_csv(filename)
            except: continue
            
            # Basic Prep
            df.columns = df.columns.str.strip()
            date_cols = [c for c in df.columns if 'date' in c.lower()]
            for c in date_cols:
                df.drop(columns=[c], inplace=True, errors='ignore') # Simplified: Drop raw dates for training
                
            drop_cols = ['id', 'user', 'user_id', 'User_ID', 'employee_name', 'pc', 'source', 'source_file'] 
            actual_drops = [c for c in df.columns if (c in drop_cols or 'id' in c.lower()) and c != TARGET_COL]
            df.drop(columns=actual_drops, inplace=True, errors='ignore')
            
            if TARGET_COL not in df.columns or df[TARGET_COL].nunique() < 2: continue
            
            X = df.drop(columns=[TARGET_COL])
            y = df[TARGET_COL]
            
            # Fill NA
            X.fillna(0, inplace=True)

            # Encode
            domain_encoders = {}
            for col in X.select_dtypes(include=['object']).columns:
                le = LabelEncoder()
                X[col] = le.fit_transform(X[col].astype(str))
                domain_encoders[col] = le
            
            joblib.dump(domain_encoders, os.path.join(ARTIFACTS_DIR, f"encoders_{domain}.pkl"))
            new_features[domain] = X.columns.tolist()
            
            X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
            
            # Tuning
            xgb_params = {'n_estimators': [50, 100], 'max_depth': [3, 5], 'learning_rate': [0.1]}
            rf_params = {'n_estimators': [50, 100], 'max_depth': [10, None]}
            
            xgb_m, xgb_met, _, _ = tune_and_evaluate("XGB", XGBClassifier(use_label_encoder=False, eval_metric='logloss'), xgb_params, X_train, y_train, X_val, y_val)
            rf_m, rf_met, _, cm = tune_and_evaluate("RF", RandomForestClassifier(), rf_params, X_train, y_train, X_val, y_val)
            
            if xgb_met['f1'] > rf_met['f1']:
                winner, w_name, w_met = xgb_m, "XGBoost", xgb_met
            else:
                winner, w_name, w_met = rf_m, "RandomForest", rf_met
                
            joblib.dump(winner, os.path.join(ARTIFACTS_DIR, f"model_{domain}.pkl"))
            new_metrics[domain] = {'algorithm': w_name, 'metrics': w_met}
            
            # Save Confusion Matrix Plot
            plt.figure(figsize=(5,4))
            sns.heatmap(cm, annot=True, fmt='d')
            plt.title(f'{domain} - {w_name}')
            plt.savefig(os.path.join(PLOTS_DIR, f"confusion_matrix_{domain}.png"))
            plt.close()
            
        # Save Metadata
        with open(os.path.join(ARTIFACTS_DIR, "features.json"), 'w') as f:
            json.dump(new_features, f)
        with open(os.path.join(ARTIFACTS_DIR, "model_metrics.json"), 'w') as f:
            json.dump(new_metrics, f)
            
        print("Training Complete.")
        self.load_artifacts() # Reload new models

class FeatureSimulator:
    """Helper to simulate threat scenarios for the Live Demo."""
    def simulate_logon(self, level):
        if "High" in level: return {"date": "01/03/2010 03:00:00", "activity": "Logon", "failure_count": 5, "pc": "PC-5521"}
        return {"date": "01/04/2010 09:00:00", "activity": "Logon", "failure_count": 0, "pc": "PC-0012"}
    
    def simulate_device(self, level):
        if "Aggressive" in level: return {"date": "01/02/2010 02:30:00", "activity": "Connect", "usb_count": 3, "file_tree": "D:/Confidential"}
        return {"date": "01/04/2010 14:00:00", "activity": "Disconnect", "usb_count": 0, "file_tree": "E:/Photos"}

    def simulate_http(self, level):
        if "Malicious" in level: return {"date": "01/02/2010 01:15:00", "url": "http://hack-tools.com", "content": "keylogger_download", "activity": "Download"}
        return {"date": "01/04/2010 12:30:00", "url": "http://cnn.com", "content": "news_article", "activity": "Browse"}

    def simulate_email(self, level):
        if "High" in level: return {"date": "01/03/2010 04:30:00", "size": 25000, "attachment_count": 10, "content": "project_bluebook_dump", "recipients": "external@rival.com"}
        return {"date": "01/04/2010 10:00:00", "size": 15, "attachment_count": 0, "content": "lunch_plans", "recipients": "bob@company.com"}

    def simulate_file(self, level):
        if "Sensitive" in level: return {"date": "01/02/2010 23:55:00", "filename": "passwords.txt", "content": "root salary admin", "files_copied": 52}
        return {"date": "01/04/2010 11:00:00", "filename": "notes.docx", "content": "meeting agenda", "files_copied": 1}

    def simulate_psychometric(self, level):
        if "Disgruntled" in level: return {"O": 30, "C": 12, "E": 25, "A": 15, "N": 48}
        return {"O": 40, "C": 45, "E": 35, "A": 42, "N": 18}

if __name__ == "__main__":
    # If run directly, retrain models
    engine = InsiderThreatEngine()
    engine.train_all_models()
