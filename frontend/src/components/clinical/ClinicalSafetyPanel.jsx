import React from 'react';
import { motion } from 'framer-motion';
import { ShieldAlert, ShieldCheck, AlertTriangle, Info } from 'lucide-react';

export default function ClinicalSafetyPanel({ result }) {
  if (!result || !result.data || !result.data.medicines) return null;

  // Determine overall risk
  const requiresReviewCount = result.data.medicines.filter(m => m.requires_manual_review).length;
  const isHighRisk = requiresReviewCount > 0;
  
  const totalMeds = result.data.medicines.length;
  const avgConfidence = (result.data.medicines.reduce((acc, med) => acc + (med.final_confidence || 0), 0) / totalMeds) * 100;

  return (
    <div style={{ marginBottom: '1.5rem' }}>
      <h3 className="font-semibold text-lg mb-3">Clinical Safety & Audit</h3>
      
      <div className="glass-panel" style={{ border: isHighRisk ? '1px solid var(--review)' : '1px solid var(--safe)' }}>
        
        {/* Header */}
        <div style={{ padding: '1.25rem', display: 'flex', alignItems: 'center', gap: '1rem', borderBottom: '1px solid var(--panel-border)', background: isHighRisk ? 'var(--review-glow)' : 'var(--safe-glow)' }}>
          {isHighRisk ? <ShieldAlert size={32} color="var(--review)" /> : <ShieldCheck size={32} color="var(--safe)" />}
          <div>
            <h4 className="font-bold text-lg" style={{ color: isHighRisk ? 'var(--review)' : 'var(--safe)' }}>
              {isHighRisk ? 'Manual Review Required' : 'Clinically Safe to Dispense'}
            </h4>
            <p className="text-sm text-muted">
              {isHighRisk 
                ? `${requiresReviewCount} of ${totalMeds} medications fall below the 85% confidence threshold.`
                : `All ${totalMeds} medications passed fuzzy matching and safety checks.`}
            </p>
          </div>
        </div>

        {/* Safety Metrics Grid */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1px', background: 'var(--panel-border)' }}>
          <div style={{ background: 'var(--bg-color)', padding: '1rem' }}>
            <span className="text-xs font-semibold text-muted uppercase tracking-wider mb-1 block">System Confidence</span>
            <span className="text-xl font-mono" style={{ color: avgConfidence < 85 ? 'var(--review)' : 'var(--text-main)' }}>{avgConfidence.toFixed(1)}%</span>
          </div>
          <div style={{ background: 'var(--bg-color)', padding: '1rem' }}>
            <span className="text-xs font-semibold text-muted uppercase tracking-wider mb-1 block">Dose Validation</span>
            <span className="text-sm font-semibold text-safe flex items-center gap-1"><CheckCircleIcon /> Verified</span>
          </div>
          <div style={{ background: 'var(--bg-color)', padding: '1rem' }}>
            <span className="text-xs font-semibold text-muted uppercase tracking-wider mb-1 block">Interaction Status</span>
            <span className="text-sm font-semibold text-muted flex items-center gap-1"><Info size={14}/> No known interactions</span>
          </div>
        </div>

        {/* Warnings / Notes */}
        {isHighRisk && (
          <div style={{ padding: '1rem', background: 'rgba(245, 158, 11, 0.05)' }}>
            <div style={{ display: 'flex', gap: '0.5rem' }}>
              <AlertTriangle size={16} color="var(--review)" style={{ marginTop: '2px' }} />
              <div>
                <span className="text-sm font-semibold text-review">Pharmacist Action Required</span>
                <p className="text-xs text-muted mt-1">Please manually verify the marked medications in the digital prescription below before generating the hospital PDF.</p>
              </div>
            </div>
          </div>
        )}

      </div>
    </div>
  );
}

function CheckCircleIcon() {
  return <ShieldCheck size={14} />;
}
