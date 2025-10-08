// frontend/src/components/Application/ApplicationParent.jsx

import React, { useState } from 'react';
import ApplicationForm from './ApplicationForm';

const initialFormData = {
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
};

function ApplicationParent({ extractedData, isReview }) {
  const [formData, setFormData] = useState(initialFormData);

  const handleBack = () => {
    console.log('Back pressed');
  };

  const handleNext = () => {
    console.log('Next pressed');
  };

  const handlePredictionComplete = (prediction) => {
    console.log('Prediction result:', prediction);
  };

  return (
    <ApplicationForm
      extractedData={extractedData}
      formData={formData}
      setFormData={setFormData}
      onBack={handleBack}
      onNext={handleNext}
      onPredictionComplete={handlePredictionComplete}
      isReview={isReview}
      allowEditInReview={false} // set true if you want editable review
    />
  );
}

export default ApplicationParent;
