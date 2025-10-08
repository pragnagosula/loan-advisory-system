# backend/app/services/ml_service.py

import numpy as np
import pandas as pd
from typing import Dict
import logging
import os
import joblib
import json

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
if not logger.handlers:
    ch = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    ch.setFormatter(formatter)
    logger.addHandler(ch)


class LoanPredictionService:
    def __init__(self):
        self.model = None
        self.scaler = None
        self.label_encoders = {}
        self.feature_columns = None
        self.model_loaded = False
        self.load_model()

    def load_model(self):
        """Load trained ML model and preprocessing objects"""
        try:
            model_dir = "models"
            
            # Model files
            model_path = os.path.join(model_dir, 'loan_model.pkl')
            scaler_path = os.path.join(model_dir, 'scaler.pkl')
            encoders_path = os.path.join(model_dir, 'label_encoders.pkl')
            features_path = os.path.join(model_dir, 'feature_columns.json')
            
            if not all(os.path.exists(p) for p in [model_path, scaler_path, encoders_path, features_path]):
                logger.warning("Model files not found. Using rule-based prediction.")
                return
            
            # Load model, scaler, encoders, feature columns
            self.model = joblib.load(model_path)
            self.scaler = joblib.load(scaler_path)
            self.label_encoders = joblib.load(encoders_path)
            with open(features_path, 'r') as f:
                self.feature_columns = json.load(f)
            
            self.model_loaded = True
            logger.info("="*50)
            logger.info("ML MODEL READY - Using trained model for predictions")
            logger.info("="*50)
        
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            logger.warning("Falling back to rule-based prediction")
            self.model_loaded = False

    def predict(self, application_data: Dict) -> Dict:
        """Make loan eligibility prediction"""
        try:
            logger.info("Received prediction request")
            
            # Required fields
            required_fields = [
                'age', 'gender', 'married', 'dependents', 'education',
                'employment_type', 'monthly_income', 'work_experience_years',
                'credit_score', 'existing_emi', 'loan_amount', 'loan_term', 'property_area'
            ]
            missing_fields = [f for f in required_fields if f not in application_data]
            if missing_fields:
                raise ValueError(f"Missing fields: {', '.join(missing_fields)}")
            
            # Use ML if loaded, else fallback
            if self.model_loaded:
                result = self._predict_with_model(application_data)
                logger.info(f"ML Prediction: {result['prediction']}, Probability: {result['probability']:.3f}")
            else:
                result = self._predict_rule_based(application_data)
                logger.info(f"Rule-based Prediction: {result['prediction']}, Probability: {result['probability']:.3f}")
            
            return result
        
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}", exc_info=True)
            raise Exception(f"Prediction failed: {str(e)}")

    # ---------------- ML Prediction ----------------
    def _predict_with_model(self, data: Dict) -> Dict:
        """Predict using trained ML model"""
        try:
            features_df = self._prepare_features(data)
            
            # Encode categorical
            for col in ['gender', 'married', 'education', 'employment_type', 'property_area']:
                if col in self.label_encoders:
                    features_df[col] = self.label_encoders[col].transform(features_df[col].astype(str))
            
            # Ensure correct order and scale
            features_df = features_df[self.feature_columns]
            features_scaled = self.scaler.transform(features_df)
            
            # Prediction
            prediction = self.model.predict(features_scaled)[0]
            probability = self.model.predict_proba(features_scaled)[0][1]
            
            explanation = self._generate_ml_explanation(data, features_df, prediction, probability)
            
            return {
                "prediction": bool(prediction),
                "probability": float(probability),
                "confidence": self._get_confidence(probability),
                "explanation": explanation,
                "model_used": "ML Model"
            }
        except Exception as e:
            logger.error(f"ML prediction error: {str(e)}")
            raise

    def _prepare_features(self, data: Dict) -> pd.DataFrame:
        """Prepare features for ML model"""
        features = {
            'age': int(data.get('age', 30)),
            'gender': data.get('gender', 'Male'),
            'married': data.get('married', 'Yes'),
            'dependents': int(data.get('dependents', 0)),
            'education': data.get('education', 'Graduate'),
            'employment_type': data.get('employment_type', 'Salaried'),
            'monthly_income': float(data.get('monthly_income', 50000)),
            'work_experience_years': float(data.get('work_experience_years', 5)),
            'credit_score': int(data.get('credit_score', 700)),
            'existing_emi': float(data.get('existing_emi', 0)),
            'loan_amount': float(data.get('loan_amount', 500000)),
            'loan_term': int(data.get('loan_term', 240)),
            'property_area': data.get('property_area', 'Urban')
        }
        
        # Calculate DTI
        monthly_rate = 0.085 / 12
        n_payments = features['loan_term']
        new_emi = (features['loan_amount'] * monthly_rate * (1 + monthly_rate)**n_payments) / \
                  ((1 + monthly_rate)**n_payments - 1)
        total_emi = features['existing_emi'] + new_emi
        features['debt_to_income_ratio'] = total_emi / features['monthly_income'] if features['monthly_income'] > 0 else 1.0
        
        return pd.DataFrame([features])

    def _generate_ml_explanation(self, original_data: Dict, features_df: pd.DataFrame, 
                                 prediction: int, probability: float) -> Dict:
        """Generate explanation based on feature importances"""
        try:
            if hasattr(self.model, 'feature_importances_'):
                importances = self.model.feature_importances_
            else:
                importances = np.ones(len(self.feature_columns)) / len(self.feature_columns)
            
            feature_importance = dict(zip(self.feature_columns, importances))
            sorted_features = sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)
            
            top_positive, top_negative = [], []
            for feature, importance in sorted_features[:8]:
                value = features_df[feature].values[0]
                if feature in ['gender', 'married', 'education', 'employment_type', 'property_area']:
                    try:
                        value = self.label_encoders[feature].inverse_transform([int(value)])[0]
                    except:
                        pass
                factor_dict = {
                    "factor": self._get_feature_description(feature, value, original_data),
                    "impact": float(importance * 100),
                    "positive": prediction == 1
                }
                if prediction == 1:
                    top_positive.append(factor_dict)
                else:
                    top_negative.append(factor_dict)
            
            return {
                "top_positive_factors": top_positive[:5],
                "top_negative_factors": top_negative[:5],
                "model_confidence": float(probability),
                "key_factors": [f[0] for f in sorted_features[:5]]
            }
        except Exception as e:
            logger.error(f"Error generating explanation: {str(e)}")
            return {
                "top_positive_factors": [],
                "top_negative_factors": [],
                "note": "Explanation generation failed"
            }

    def _get_feature_description(self, feature: str, value, original_data: Dict) -> str:
        descriptions = {
            'credit_score': f"Credit Score: {original_data.get('credit_score', int(value))}",
            'monthly_income': f"Monthly Income: ₹{original_data.get('monthly_income', int(value)):,}",
            'debt_to_income_ratio': f"Debt-to-Income Ratio: {value:.1%}",
            'loan_amount': f"Loan Amount: ₹{original_data.get('loan_amount', int(value)):,}",
            'age': f"Age: {original_data.get('age', int(value))} years",
            'work_experience_years': f"Work Experience: {value:.1f} years",
            'existing_emi': f"Existing EMI: ₹{original_data.get('existing_emi', int(value)):,}",
            'education': f"Education: {value}",
            'employment_type': f"Employment: {value}",
            'property_area': f"Property Area: {value}",
            'loan_term': f"Loan Term: {int(value)} months",
            'dependents': f"Dependents: {int(value)}",
            'married': f"Marital Status: {value}",
            'gender': f"Gender: {value}"
        }
        return descriptions.get(feature, f"{feature}: {value}")

    def _get_confidence(self, probability: float) -> str:
        if abs(probability - 0.5) > 0.3:
            return "High"
        elif abs(probability - 0.5) > 0.15:
            return "Medium"
        else:
            return "Low"

    # ---------------- Rule-Based Fallback ----------------
    def _predict_rule_based(self, data: Dict) -> Dict:
        """Fallback rule-based prediction"""
        try:
            score = 0
            max_score = 100

            age = int(data.get('age', 30))
            monthly_income = float(data.get('monthly_income', 50000))
            credit_score = int(data.get('credit_score', 700))
            existing_emi = float(data.get('existing_emi', 0))
            loan_amount = float(data.get('loan_amount', 500000))
            loan_term = int(data.get('loan_term', 240))
            work_experience = float(data.get('work_experience_years', 5))
            dependents = int(data.get('dependents', 0))
            employment_type = data.get('employment_type', 'Salaried')
            education = data.get('education', 'Graduate')
            married = data.get('married', 'Yes')
            property_area = data.get('property_area', 'Urban')

            # Calculate EMI & DTI
            monthly_rate = 0.085 / 12
            new_emi = (loan_amount * monthly_rate * (1 + monthly_rate)**loan_term) / \
                      ((1 + monthly_rate)**loan_term - 1) if loan_amount > 0 else 0
            total_emi = existing_emi + new_emi
            dti_ratio = total_emi / monthly_income if monthly_income > 0 else 1.0

            # Scoring rules
            score += 30 if credit_score >= 750 else 25 if credit_score >= 700 else 15 if credit_score >= 650 else 5 if credit_score >= 600 else -20
            score += 30 if dti_ratio <= 0.3 else 20 if dti_ratio <= 0.4 else 10 if dti_ratio <= 0.5 else -25
            score += 20 if monthly_income >= 100000 else 17 if monthly_income >= 75000 else 13 if monthly_income >= 50000 else 8 if monthly_income >= 35000 else -10
            score += 10 if employment_type == 'Salaried' and education == 'Graduate' else 7 if employment_type == 'Salaried' else 5 if education == 'Graduate' else 0
            score += 10 if work_experience >= 10 else 7 if work_experience >= 5 else 4 if work_experience >= 2 else -5
            score += 5 if 25 <= age <= 55 else 0
            score += 3 if dependents <= 2 else 0
            score += 2 if married == 'Yes' else 0
            score += 2 if property_area == 'Urban' else 0

            probability = min(score / max_score, 0.99)
            prediction = probability >= 0.55
            confidence = self._get_confidence(probability)

            return {
                "prediction": prediction,
                "probability": round(probability, 3),
                "confidence": confidence,
                "explanation": {
                    "overall_score": score,
                    "max_score": max_score,
                    "dti_ratio": round(dti_ratio, 3),
                    "new_emi": round(new_emi, 2),
                    "total_emi": round(total_emi, 2)
                },
                "model_used": "Rule-Based"
            }

        except Exception as e:
            logger.error(f"Rule-based prediction failed: {str(e)}")
            raise Exception(f"Rule-based prediction failed: {str(e)}")
