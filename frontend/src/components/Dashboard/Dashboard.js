import React, { useState, useEffect } from 'react';
import { authAPI } from '../../services/api';
import { logout } from '../../utils/auth';
import DocumentUpload from '../Upload/DocumentUpload';
import ApplicationForm from '../Application/ApplicationForm';
import PredictionResults from '../Results/PredictionResults';
import './Dashboard.css';

function Dashboard() {
  const [user, setUser] = useState(null);
  const [currentStep, setCurrentStep] = useState(1);
  const [documents, setDocuments] = useState({
    aadhar: null,
    pan: null,
    bankStatements: []
  });
  const [extractedData, setExtractedData] = useState({});
  const [prediction, setPrediction] = useState(null);

  useEffect(() => {
    fetchUserProfile();
  }, []);

  const fetchUserProfile = async () => {
    try {
      const response = await authAPI.getProfile();
      setUser(response.data);
    } catch (error) {
      console.error('Error fetching profile:', error);
      logout();
    }
  };

  const handleDocumentUpload = (type, data) => {
    setExtractedData(prev => ({
      ...prev,
      [type]: data
    }));
  };

  const handlePredictionComplete = (result) => {
    setPrediction(result);
    setCurrentStep(4);
  };

  const handleNewApplication = () => {
    setCurrentStep(1);
    setDocuments({ aadhar: null, pan: null, bankStatements: [] });
    setExtractedData({});
    setPrediction(null);
  };

  return (
    <div className="dashboard">
      <nav className="dashboard-nav">
        <div className="nav-content">
          <h1>Loan Eligibility System</h1>
          <div className="nav-user">
            <span>Welcome, {user?.full_name}</span>
            <button onClick={logout} className="btn-logout">Logout</button>
          </div>
        </div>
      </nav>

      <div className="dashboard-container">
        <div className="steps-indicator">
          <div className={`step ${currentStep >= 1 ? 'active' : ''}`}>
            <div className="step-number">1</div>
            <div className="step-label">Documents</div>
          </div>
          <div className="step-line"></div>
          <div className={`step ${currentStep >= 2 ? 'active' : ''}`}>
            <div className="step-number">2</div>
            <div className="step-label">Application</div>
          </div>
          <div className="step-line"></div>
          <div className={`step ${currentStep >= 3 ? 'active' : ''}`}>
            <div className="step-number">3</div>
            <div className="step-label">Review</div>
          </div>
          <div className="step-line"></div>
          <div className={`step ${currentStep >= 4 ? 'active' : ''}`}>
            <div className="step-number">4</div>
            <div className="step-label">Result</div>
          </div>
        </div>

        <div className="dashboard-content">
          {currentStep === 1 && (
            <DocumentUpload
              onDocumentUpload={handleDocumentUpload}
              onNext={() => setCurrentStep(2)}
              extractedData={extractedData}
            />
          )}

          {currentStep === 2 && (
            <ApplicationForm
              extractedData={extractedData}
              onBack={() => setCurrentStep(1)}
              onNext={() => setCurrentStep(3)}
            />
          )}

          {currentStep === 3 && (
            <ApplicationForm
              extractedData={extractedData}
              onBack={() => setCurrentStep(2)}
              onPredictionComplete={handlePredictionComplete}
              isReview={true}
            />
          )}

          {currentStep === 4 && prediction && (
            <PredictionResults
              prediction={prediction}
              onNewApplication={handleNewApplication}
            />
          )}
        </div>
      </div>
    </div>
  );
}

export default Dashboard;