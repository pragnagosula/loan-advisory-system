// frontend/src/components/Application/ApplicationForm.js

import React, { useState, useEffect } from 'react';
import { predictionAPI } from '../../services/api';
import './Application.css';

function ApplicationForm({ extractedData, onBack, onNext, onPredictionComplete, isReview }) {
  const [formData, setFormData] = useState({
    age: '',
    gender: 'Male',
    married: 'Yes',
    dependents: 0,
    education: 'Graduate',
    employment_type: 'Salaried',
    monthly_income: '',
    work_experience_years: '',
    credit_score: '',
    existing_emi: '',
    loan_amount: '',
    loan_term: 240,
    property_area: 'Urban'
  });

  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (extractedData.bankStatements) {
      setFormData(prev => ({
        ...prev,
        monthly_income: extractedData.bankStatements.estimated_monthly_income || '',
        existing_emi: extractedData.bankStatements.estimated_existing_emi || ''
      }));
    }
  }, [extractedData]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (isReview) {
      setLoading(true);
      try {
        const predictionData = {
          age: parseInt(formData.age) || 35,
          gender: formData.gender,
          married: formData.married,
          dependents: parseInt(formData.dependents) || 0,
          education: formData.education,
          employment_type: formData.employment_type,
          monthly_income: parseFloat(formData.monthly_income) || 50000,
          work_experience_years: parseFloat(formData.work_experience_years) || 5,
          credit_score: parseInt(formData.credit_score) || 700,
          existing_emi: parseFloat(formData.existing_emi) || 0,
          loan_amount: parseFloat(formData.loan_amount) || 500000,
          loan_term: parseInt(formData.loan_term) || 240,
          property_area: formData.property_area
        };

        if (process.env.NODE_ENV === 'development') {
          console.log('Sending prediction data:', predictionData);
        }

        const response = await predictionAPI.predict(predictionData);
        onPredictionComplete(response.data);
      } catch (error) {
        console.error('Prediction error:', error);
        alert('Prediction failed: ' + (error.response?.data?.detail || error.message));
      } finally {
        setLoading(false);
      }
    } else {
      onNext();
    }
  };

  return (
    <div className="application-form">
      <h2>{isReview ? 'Review Your Application' : 'Loan Application Form'}</h2>

      {extractedData.bankStatements && (
        <div className="info-banner">
          <strong>✓ Bank Analysis Complete:</strong> Income and EMI have been auto-filled from your bank statements.
        </div>
      )}

      <form onSubmit={handleSubmit}>
        <div className="form-row">
          <div className="form-group">
            <label>Age *</label>
            <input
              type="number"
              name="age"
              value={formData.age}
              onChange={handleChange}
              required
              min="18"
              max="80"
              disabled={isReview}
            />
          </div>

          <div className="form-group">
            <label>Gender</label>
            <select name="gender" value={formData.gender} onChange={handleChange} disabled={isReview}>
              <option value="Male">Male</option>
              <option value="Female">Female</option>
            </select>
          </div>
        </div>

        <div className="form-row">
          <div className="form-group">
            <label>Marital Status</label>
            <select name="married" value={formData.married} onChange={handleChange} disabled={isReview}>
              <option value="Yes">Married</option>
              <option value="No">Single</option>
            </select>
          </div>

          <div className="form-group">
            <label>Number of Dependents</label>
            <input
              type="number"
              name="dependents"
              value={formData.dependents}
              onChange={handleChange}
              min="0"
              max="5"
              disabled={isReview}
            />
          </div>
        </div>

        <div className="form-row">
          <div className="form-group">
            <label>Education</label>
            <select name="education" value={formData.education} onChange={handleChange} disabled={isReview}>
              <option value="Graduate">Graduate</option>
              <option value="Not Graduate">Not Graduate</option>
            </select>
          </div>

          <div className="form-group">
            <label>Employment Type</label>
            <select name="employment_type" value={formData.employment_type} onChange={handleChange} disabled={isReview}>
              <option value="Salaried">Salaried</option>
              <option value="Self Employed">Self Employed</option>
            </select>
          </div>
        </div>

        <div className="form-row">
          <div className="form-group">
            <label>Monthly Income (₹) *</label>
            <input
              type="number"
              name="monthly_income"
              value={formData.monthly_income}
              onChange={handleChange}
              required
              min="10000"
              disabled={isReview}
              placeholder="Auto-filled from bank statements"
            />
          </div>

          <div className="form-group">
            <label>Work Experience (Years) *</label>
            <input
              type="number"
              name="work_experience_years"
              value={formData.work_experience_years}
              onChange={handleChange}
              required
              min="0"
              step="0.5"
              disabled={isReview}
            />
          </div>
        </div>

        <div className="form-row">
          <div className="form-group">
            <label>Credit Score (CIBIL) *</label>
            <input
              type="number"
              name="credit_score"
              value={formData.credit_score}
              onChange={handleChange}
              required
              min="300"
              max="850"
              disabled={isReview}
              placeholder="e.g., 750"
            />
          </div>

          <div className="form-group">
            <label>Existing Monthly EMI (₹)</label>
            <input
              type="number"
              name="existing_emi"
              value={formData.existing_emi}
              onChange={handleChange}
              min="0"
              disabled={isReview}
              placeholder="Auto-filled from bank statements"
            />
          </div>
        </div>

        <div className="form-row">
          <div className="form-group">
            <label>Loan Amount Requested (₹) *</label>
            <input
              type="number"
              name="loan_amount"
              value={formData.loan_amount}
              onChange={handleChange}
              required
              min="50000"
              disabled={isReview}
              placeholder="e.g., 500000"
            />
          </div>

          <div className="form-group">
            <label>Loan Term (Years)</label>
            <select name="loan_term" value={formData.loan_term} onChange={handleChange} disabled={isReview}>
              <option value={120}>10 Years (120 months)</option>
              <option value={180}>15 Years (180 months)</option>
              <option value={240}>20 Years (240 months)</option>
              <option value={300}>25 Years (300 months)</option>
              <option value={360}>30 Years (360 months)</option>
            </select>
          </div>
        </div>

        <div className="form-row">
          <div className="form-group">
            <label>Property Area</label>
            <select name="property_area" value={formData.property_area} onChange={handleChange} disabled={isReview}>
              <option value="Urban">Urban</option>
              <option value="Semiurban">Semi-Urban</option>
              <option value="Rural">Rural</option>
            </select>
          </div>
        </div>

        <div className="form-actions">
          <button type="button" onClick={onBack} className="btn-secondary">
            Back
          </button>
          <button type="submit" className="btn-primary" disabled={loading}>
            {loading ? 'Processing...' : isReview ? 'Get Prediction' : 'Review Application'}
          </button>
        </div>
      </form>
    </div>
  );
}

export default ApplicationForm;
