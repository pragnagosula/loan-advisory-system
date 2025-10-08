import React, { useState } from 'react';
import { uploadAPI } from '../../services/api';
import './Upload.css';

function DocumentUpload({ onDocumentUpload, onNext, extractedData }) {
  const [aadharFile, setAadharFile] = useState(null);
  const [panFile, setPanFile] = useState(null);
  const [bankFiles, setBankFiles] = useState([]);
  const [loading, setLoading] = useState({});
  const [bankAnalysis, setBankAnalysis] = useState(null);

  const handleAadharUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setAadharFile(file);
    setLoading({ ...loading, aadhar: true });

    try {
      const response = await uploadAPI.uploadAadhar(file);
      onDocumentUpload('aadhar', response.data.extracted_data);
      alert('Aadhar uploaded successfully!');
    } catch (error) {
      alert('Failed to upload Aadhar: ' + (error.response?.data?.detail || error.message));
    } finally {
      setLoading({ ...loading, aadhar: false });
    }
  };

  const handlePANUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setPanFile(file);
    setLoading({ ...loading, pan: true });

    try {
      const response = await uploadAPI.uploadPAN(file);
      onDocumentUpload('pan', response.data.extracted_data);
      alert('PAN uploaded successfully!');
    } catch (error) {
      alert('Failed to upload PAN: ' + (error.response?.data?.detail || error.message));
    } finally {
      setLoading({ ...loading, pan: false });
    }
  };

  const handleBankStatementsUpload = async (e) => {
  const file = e.target.files[0];
  if (!file) return;

  setBankFiles([file]); // Store the single file
  setLoading({ ...loading, bank: true });

  try {
    const response = await uploadAPI.uploadCombinedBankStatement(file);  // << Updated API call
    setBankAnalysis(response.data.analysis);
    onDocumentUpload('bankStatements', response.data.analysis);
    alert('Combined bank statement uploaded and analyzed successfully!');
  } catch (error) {
    alert('Failed to upload bank statement: ' + (error.response?.data?.detail || error.message));
  } finally {
    setLoading({ ...loading, bank: false });
  }
};


  const canProceed = aadharFile && panFile && bankFiles.length === 1;

  return (
    <div className="upload-container">
      <h2>Upload Your Documents</h2>
      <p className="upload-description">Please upload clear images or PDFs of your documents</p>

      <div className="upload-grid">
        {/* Aadhar Upload */}
        <div className="upload-card">
          <h3>Aadhar Card</h3>
          <input
            type="file"
            accept="image/*,.pdf"
            onChange={handleAadharUpload}
            disabled={loading.aadhar}
            id="aadhar-upload"
            className="file-input"
          />
          <label htmlFor="aadhar-upload" className="upload-label">
            {loading.aadhar ? 'Uploading...' : aadharFile ? '✓ Uploaded' : 'Choose File'}
          </label>
          {extractedData.aadhar && (
            <div className="extracted-info">
              <p><strong>Name:</strong> {extractedData.aadhar.name || 'N/A'}</p>
              <p><strong>DOB:</strong> {extractedData.aadhar.dob || 'N/A'}</p>
            </div>
          )}
        </div>

        {/* PAN Upload */}
        <div className="upload-card">
          <h3>PAN Card</h3>
          <input
            type="file"
            accept="image/*,.pdf"
            onChange={handlePANUpload}
            disabled={loading.pan}
            id="pan-upload"
            className="file-input"
          />
          <label htmlFor="pan-upload" className="upload-label">
            {loading.pan ? 'Uploading...' : panFile ? '✓ Uploaded' : 'Choose File'}
          </label>
          {extractedData.pan && (
            <div className="extracted-info">
              <p><strong>PAN:</strong> {extractedData.pan.pan_number || 'N/A'}</p>
              <p><strong>Name:</strong> {extractedData.pan.name || 'N/A'}</p>
            </div>
          )}
        </div>

        {/* Bank Statements Upload */}
        <div className="upload-card full-width">
          <h3>Bank Statements (Last 6 Months)</h3>
          <input
            type="file"
            accept=".pdf"
            onChange={handleBankStatementsUpload}
            disabled={loading.bank}
            id="bank-upload"
            className="file-input"
            />
            <label htmlFor="bank-upload" className="upload-label">
            {loading.bank
                ? 'Uploading...'
                : bankFiles.length > 0
                ? ` ✓ 1 File Uploaded`
                : 'Choose Combined PDF File'}
            </label>

          {bankAnalysis && (
            <div className="extracted-info">
              <h4>Financial Analysis:</h4>
              <p><strong>Estimated Monthly Income:</strong> ₹{bankAnalysis.estimated_monthly_income?.toLocaleString()}</p>
              <p><strong>Average Monthly Credit:</strong> ₹{bankAnalysis.avg_monthly_credit?.toLocaleString()}</p>
              <p><strong>Average Monthly Balance:</strong> ₹{bankAnalysis.avg_monthly_balance?.toLocaleString()}</p>
              <p><strong>Estimated Existing EMI:</strong> ₹{bankAnalysis.estimated_existing_emi?.toLocaleString()}</p>
              <p><strong>Financial Stability:</strong> {bankAnalysis.financial_stability}</p>
            </div>
          )}
        </div>
      </div>

      <div className="upload-actions">
        <button 
          onClick={onNext} 
          disabled={!canProceed}
          className="btn-primary btn-large"
        >
          Continue to Application Form
        </button>
      </div>
    </div>
  );
}


export default DocumentUpload;