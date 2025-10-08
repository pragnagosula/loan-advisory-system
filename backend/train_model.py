# backend/train_model.py - Complete ML Model Training Script

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score, accuracy_score
import xgboost as xgb
from imblearn.over_sampling import SMOTE
import joblib
import json
from datetime import datetime
import logging
import os

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class LoanDataGenerator:
    """Generate realistic synthetic loan application data for training"""
    
    def __init__(self, seed=42):
        np.random.seed(seed)
        self.seed = seed
        
    def generate_dataset(self, n_samples=10000):
        """Generate comprehensive loan dataset with realistic patterns"""
        
        logger.info(f"Generating {n_samples} loan applications...")
        
        # Age distribution (21-65)
        age = np.random.normal(35, 8, n_samples).astype(int)
        age = np.clip(age, 21, 65)
        
        # Gender
        gender = np.random.choice(['Male', 'Female'], n_samples, p=[0.65, 0.35])
        
        # Marital Status
        married = np.random.choice(['Yes', 'No'], n_samples, p=[0.7, 0.3])
        
        # Dependents
        dependents = np.random.choice([0, 1, 2, 3], n_samples, p=[0.4, 0.3, 0.2, 0.1])
        
        # Education
        education = np.random.choice(
            ['Graduate', 'Not Graduate'], 
            n_samples, 
            p=[0.7, 0.3]
        )
        
        # Employment type
        employment_type = np.random.choice(
            ['Salaried', 'Self Employed'], 
            n_samples, 
            p=[0.75, 0.25]
        )
        
        # Property Area
        property_area = np.random.choice(
            ['Urban', 'Semiurban', 'Rural'], 
            n_samples, 
            p=[0.5, 0.3, 0.2]
        )
        
        # Work experience (correlated with age)
        work_experience = np.maximum(0, age - 22 + np.random.normal(0, 2, n_samples))
        work_experience = np.clip(work_experience, 0, 40)
        
        # Income based on education, employment, experience
        base_income = np.where(education == 'Graduate', 45000, 30000)
        base_income = np.where(employment_type == 'Self Employed', 
                              base_income * 1.2, base_income)
        
        # Add experience bonus and randomness
        monthly_income = base_income + (work_experience * 1200) + np.random.normal(0, 12000, n_samples)
        monthly_income = np.maximum(15000, monthly_income)
        
        # Credit score (correlated with positive factors)
        base_credit = 650
        credit_boost = (
            (education == 'Graduate') * 30 +
            (employment_type == 'Salaried') * 20 +
            (work_experience > 5) * 25 +
            (monthly_income > 50000) * 30
        )
        
        credit_score = base_credit + credit_boost + np.random.normal(0, 40, n_samples)
        credit_score = np.clip(credit_score, 300, 850).astype(int)
        
        # Existing EMI (inversely correlated with credit score)
        emi_probability = 1 - (credit_score - 300) / 550
        has_existing_loan = np.random.binomial(1, emi_probability * 0.6, n_samples)
        
        existing_emi = np.where(
            has_existing_loan, 
            np.random.uniform(0.1, 0.4, n_samples) * monthly_income,
            0
        )
        
        # Loan amount (based on income and area)
        income_multiplier = np.random.uniform(3, 8, n_samples)
        area_multiplier = {'Urban': 1.2, 'Semiurban': 1.0, 'Rural': 0.8}
        
        loan_amount = (monthly_income * income_multiplier * 
                      [area_multiplier[area] for area in property_area])
        loan_amount = np.round(loan_amount / 10000) * 10000
        
        # Loan term
        loan_term = np.random.choice([120, 180, 240, 300, 360], n_samples, 
                                   p=[0.1, 0.2, 0.4, 0.2, 0.1])
        
        # Calculate EMI for requested loan
        monthly_rate = 0.085 / 12
        requested_emi = (loan_amount * monthly_rate * 
                        (1 + monthly_rate)**loan_term) / ((1 + monthly_rate)**loan_term - 1)
        
        # Total EMI
        total_emi = existing_emi + requested_emi
        
        # Debt-to-Income ratio
        debt_to_income = total_emi / monthly_income
        
        # Create DataFrame
        df = pd.DataFrame({
            'age': age,
            'gender': gender,
            'married': married,
            'dependents': dependents,
            'education': education,
            'employment_type': employment_type,
            'monthly_income': monthly_income.astype(int),
            'work_experience_years': work_experience.round(1),
            'credit_score': credit_score,
            'existing_emi': existing_emi.astype(int),
            'loan_amount': loan_amount.astype(int),
            'loan_term': loan_term,
            'property_area': property_area,
            'debt_to_income_ratio': debt_to_income.round(3)
        })
        
        # Generate realistic loan approvals based on multiple factors
        df['loan_approved'] = self._generate_approvals(df)
        
        logger.info(f"Dataset generated with {len(df)} samples")
        logger.info(f"Approval rate: {df['loan_approved'].mean():.2%}")
        
        return df
    
    def _generate_approvals(self, df):
        """Generate loan approvals based on realistic lending criteria"""
        
        # Initialize approval probability
        approval_prob = np.ones(len(df)) * 0.5
        
        # Credit Score Impact
        credit_impact = np.where(
            df['credit_score'] >= 750, 0.35,
            np.where(df['credit_score'] >= 700, 0.25,
                    np.where(df['credit_score'] >= 650, 0.10,
                            np.where(df['credit_score'] >= 600, -0.05, -0.25)))
        )
        approval_prob += credit_impact
        
        # DTI Impact
        dti_impact = np.where(
            df['debt_to_income_ratio'] <= 0.3, 0.25,
            np.where(df['debt_to_income_ratio'] <= 0.4, 0.15,
                    np.where(df['debt_to_income_ratio'] <= 0.5, -0.05, -0.25))
        )
        approval_prob += dti_impact
        
        # Income Impact
        income_impact = np.where(
            df['monthly_income'] >= 75000, 0.15,
            np.where(df['monthly_income'] >= 50000, 0.10,
                    np.where(df['monthly_income'] >= 30000, 0.05, -0.10))
        )
        approval_prob += income_impact
        
        # Employment Stability
        employment_impact = np.where(df['employment_type'] == 'Salaried', 0.08, -0.05)
        approval_prob += employment_impact
        
        # Education Impact
        education_impact = np.where(df['education'] == 'Graduate', 0.05, -0.05)
        approval_prob += education_impact
        
        # Work Experience
        exp_impact = np.where(df['work_experience_years'] >= 5, 0.08, 
                             np.where(df['work_experience_years'] >= 2, 0.04, -0.08))
        approval_prob += exp_impact
        
        # Property Area
        area_impact = np.where(df['property_area'] == 'Urban', 0.05,
                              np.where(df['property_area'] == 'Semiurban', 0, -0.05))
        approval_prob += area_impact
        
        # Clip probabilities
        approval_prob = np.clip(approval_prob, 0.05, 0.95)
        
        # Generate binary outcomes
        return np.random.binomial(1, approval_prob, len(df))


class LoanModelTrainer:
    """Train and save loan eligibility ML models"""
    
    def __init__(self):
        self.models = {}
        self.best_model = None
        self.best_model_name = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_columns = None
        
    def prepare_data(self, df):
        """Prepare data for ML model"""
        
        logger.info("Preparing data for training...")
        
        # Separate features and target
        X = df.drop('loan_approved', axis=1)
        y = df['loan_approved']
        
        # Encode categorical variables
        categorical_cols = ['gender', 'married', 'education', 'employment_type', 'property_area']
        
        X_encoded = X.copy()
        for col in categorical_cols:
            le = LabelEncoder()
            X_encoded[col] = le.fit_transform(X[col].astype(str))
            self.label_encoders[col] = le
        
        # Store feature columns
        self.feature_columns = list(X_encoded.columns)
        
        logger.info(f"Features prepared: {len(self.feature_columns)} features")
        
        return X_encoded, y
    
    def train_models(self, X_train, y_train, X_val, y_val):
        """Train multiple models and select the best one"""
        
        logger.info("Training multiple models...")
        
        # Handle class imbalance with SMOTE
        smote = SMOTE(random_state=42)
        X_train_balanced, y_train_balanced = smote.fit_resample(X_train, y_train)
        
        logger.info(f"After SMOTE: {len(X_train_balanced)} samples (originally {len(X_train)})")
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train_balanced)
        X_val_scaled = self.scaler.transform(X_val)
        
        # Define models
        models = {
            'RandomForest': RandomForestClassifier(
                n_estimators=200,
                max_depth=12,
                min_samples_split=10,
                min_samples_leaf=5,
                random_state=42,
                n_jobs=-1
            ),
            'XGBoost': xgb.XGBClassifier(
                n_estimators=200,
                max_depth=8,
                learning_rate=0.1,
                subsample=0.8,
                colsample_bytree=0.8,
                random_state=42,
                eval_metric='logloss'
            ),
            'GradientBoosting': GradientBoostingClassifier(
                n_estimators=200,
                max_depth=8,
                learning_rate=0.1,
                subsample=0.8,
                random_state=42
            )
        }
        
        results = {}
        best_val_auc = 0
        
        for name, model in models.items():
            logger.info(f"\nTraining {name}...")
            
            # Train model
            model.fit(X_train_balanced, y_train_balanced)
            
            # Predictions
            train_pred = model.predict(X_train_balanced)
            train_proba = model.predict_proba(X_train_balanced)[:, 1]
            
            val_pred = model.predict(X_val)
            val_proba = model.predict_proba(X_val)[:, 1]
            
            # Metrics
            train_auc = roc_auc_score(y_train_balanced, train_proba)
            val_auc = roc_auc_score(y_val, val_proba)
            val_acc = accuracy_score(y_val, val_pred)
            
            results[name] = {
                'model': model,
                'train_auc': train_auc,
                'val_auc': val_auc,
                'val_accuracy': val_acc
            }
            
            logger.info(f"  Train AUC: {train_auc:.4f}")
            logger.info(f"  Val AUC: {val_auc:.4f}")
            logger.info(f"  Val Accuracy: {val_acc:.4f}")
            
            # Track best model
            if val_auc > best_val_auc:
                best_val_auc = val_auc
                self.best_model = model
                self.best_model_name = name
        
        self.models = results
        
        logger.info(f"\n{'='*50}")
        logger.info(f"Best Model: {self.best_model_name} (Val AUC: {best_val_auc:.4f})")
        logger.info(f"{'='*50}")
        
        return results
    
    def evaluate_model(self, X_test, y_test):
        """Evaluate the best model on test set"""
        
        logger.info("\nEvaluating best model on test set...")
        
        X_test_scaled = self.scaler.transform(X_test)
        
        test_pred = self.best_model.predict(X_test_scaled)
        test_proba = self.best_model.predict_proba(X_test_scaled)[:, 1]
        
        test_auc = roc_auc_score(y_test, test_proba)
        test_acc = accuracy_score(y_test, test_pred)
        
        logger.info(f"\nTest Set Performance:")
        logger.info(f"  AUC: {test_auc:.4f}")
        logger.info(f"  Accuracy: {test_acc:.4f}")
        logger.info(f"\nClassification Report:")
        print(classification_report(y_test, test_pred, 
                                   target_names=['Rejected', 'Approved']))
        
        return test_auc, test_acc
    
    def save_model(self, output_dir='models'):
        """Save model and preprocessing objects"""
        
        os.makedirs(output_dir, exist_ok=True)
        
        logger.info(f"\nSaving model to {output_dir}/...")
        
        # Save best model
        model_path = os.path.join(output_dir, 'loan_model.pkl')
        joblib.dump(self.best_model, model_path)
        logger.info(f"✓ Model saved: {model_path}")
        
        # Save scaler
        scaler_path = os.path.join(output_dir, 'scaler.pkl')
        joblib.dump(self.scaler, scaler_path)
        logger.info(f"✓ Scaler saved: {scaler_path}")
        
        # Save label encoders
        encoders_path = os.path.join(output_dir, 'label_encoders.pkl')
        joblib.dump(self.label_encoders, encoders_path)
        logger.info(f"✓ Label encoders saved: {encoders_path}")
        
        # Save feature columns
        features_path = os.path.join(output_dir, 'feature_columns.json')
        with open(features_path, 'w') as f:
            json.dump(self.feature_columns, f)
        logger.info(f"✓ Feature columns saved: {features_path}")
        
        # Save model metadata
        metadata = {
            'model_name': self.best_model_name,
            'training_date': datetime.now().isoformat(),
            'feature_columns': self.feature_columns,
            'n_features': len(self.feature_columns)
        }
        
        metadata_path = os.path.join(output_dir, 'model_metadata.json')
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        logger.info(f"✓ Metadata saved: {metadata_path}")
        
        logger.info("\n✓ All model files saved successfully!")


def main():
    """Main training pipeline"""
    
    logger.info("="*70)
    logger.info("LOAN ELIGIBILITY ML MODEL TRAINING")
    logger.info("="*70)
    
    # Step 1: Generate data
    logger.info("\n[1/5] Generating training data...")
    generator = LoanDataGenerator(seed=42)
    df = generator.generate_dataset(n_samples=15000)
    
    # Step 2: Prepare data
    logger.info("\n[2/5] Preparing data...")
    trainer = LoanModelTrainer()
    X, y = trainer.prepare_data(df)
    
    # Split data
    X_train, X_temp, y_train, y_temp = train_test_split(
        X, y, test_size=0.4, random_state=42, stratify=y
    )
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.5, random_state=42, stratify=y_temp
    )
    
    logger.info(f"  Training set: {len(X_train)} samples")
    logger.info(f"  Validation set: {len(X_val)} samples")
    logger.info(f"  Test set: {len(X_test)} samples")
    
    # Step 3: Train models
    logger.info("\n[3/5] Training models...")
    results = trainer.train_models(X_train, y_train, X_val, y_val)
    
    # Step 4: Evaluate
    logger.info("\n[4/5] Evaluating on test set...")
    test_auc, test_acc = trainer.evaluate_model(X_test, y_test)
    
    # Step 5: Save model
    logger.info("\n[5/5] Saving model...")
    trainer.save_model('models')
    
    logger.info("\n" + "="*70)
    logger.info("TRAINING COMPLETE!")
    logger.info("="*70)
    logger.info(f"Best Model: {trainer.best_model_name}")
    logger.info(f"Test AUC: {test_auc:.4f}")
    logger.info(f"Test Accuracy: {test_acc:.4f}")
    logger.info("\nModel saved to 'models/' directory")
    logger.info("You can now use this model in your application!")
    logger.info("="*70)


if __name__ == "__main__":
    main()