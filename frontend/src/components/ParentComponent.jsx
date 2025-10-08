import React, { useState } from 'react';
import ApplicationForm from './Application/ApplicationForm';

function ParentComponent({ extractedData }) {
  const [appFormData, setAppFormData] = useState({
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

  const [isReview, setIsReview] = useState(false);
  const [predictionResult, setPredictionResult] = useState(null);

  const handleNext = () => setIsReview(true);
  const handleBack = () => setIsReview(false);

  const handlePrediction = (data) => {
    setPredictionResult(data);
    console.log('Prediction Result:', data);
  };

  return (
    <div>
      <ApplicationForm
        extractedData={extractedData}
        formData={appFormData}
        setFormData={setAppFormData}
        isReview={isReview}
        onBack={handleBack}
        onNext={handleNext}
        onPredictionComplete={handlePrediction}
      />

      {predictionResult && (
        <div>
          <h3>Prediction Result:</h3>
          <pre>{JSON.stringify(predictionResult, null, 2)}</pre>
        </div>
      )}
    </div>
  );
}

export default ParentComponent;
