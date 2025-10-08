import React from 'react';
import './Results.css';

function PredictionResults({ prediction, onNewApplication }) {
  const { prediction: approved, probability, confidence, explanation } = prediction;

  return (
    <div className="results-container">
      <div className={`result-card ${approved ? 'approved' : 'rejected'}`}>
        <div className="result-icon">
          {approved ? '✓' : '✗'}
        </div>
        <h2>Loan {approved ? 'Pre-Approved' : 'Not Approved'}</h2>
        <p className="probability">Approval Probability: {(probability * 100).toFixed(1)}%</p>
        <div className="confidence-badge">
          Confidence: {confidence}
        </div>
      </div>

      {explanation && (
        <>
          {explanation.top_positive_factors && explanation.top_positive_factors.length > 0 && (
            <div className="factors-card positive">
              <h3>✓ Positive Factors</h3>
              <div className="factors-list">
                {explanation.top_positive_factors.map((factor, index) => (
                  <div key={index} className="factor-item">
                    <span className="factor-name">{factor.factor}</span>
                    <span className="factor-impact">+{factor.impact}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {explanation.top_negative_factors && explanation.top_negative_factors.length > 0 && (
            <div className="factors-card negative">
              <h3>✗ Areas for Improvement</h3>
              <div className="factors-list">
                {explanation.top_negative_factors.map((factor, index) => (
                  <div key={index} className="factor-item">
                    <span className="factor-name">{factor.factor}</span>
                    <span className="factor-impact">{factor.impact}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {explanation.overall_score !== undefined && (
            <div className="score-card">
              <h3>Overall Score</h3>
              <div className="score-display">
                <div className="score-bar">
                  <div 
                    className="score-fill" 
                    style={{ width: `${(explanation.overall_score / explanation.max_score) * 100}%` }}
                  ></div>
                </div>
                <p>{explanation.overall_score} / {explanation.max_score}</p>
              </div>
            </div>
          )}
        </>
      )}

      <div className="results-actions">
        <button onClick={onNewApplication} className="btn-primary btn-large">
          New Application
        </button>
      </div>
    </div>
  );
}

export default PredictionResults;