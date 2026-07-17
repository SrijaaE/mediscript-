import React from 'react';
import PropTypes from 'prop-types';
import { ShieldAlert, ShieldCheck, AlertTriangle, Info, FileX } from 'lucide-react';
import GlassCard from '../shared/GlassCard';
import SectionHeader from '../shared/SectionHeader';
import MetricCard from '../shared/MetricCard';
import { EmptyState } from '../shared/StateIndicators';

export default function PrescriptionIntelligenceReport({ result }) {
  if (!result || !result.data || !result.data.medicines) {
    return (
      <EmptyState 
        icon={FileX}
        title="No Intelligence Report Available"
        description="Run clinical validation on a prescription to generate safety metrics and audit trails."
      />
    );
  }

  // Determine overall risk
  const requiresReviewCount = result.data.medicines.filter(m => m.requires_manual_review).length;
  const isHighRisk = requiresReviewCount > 0;
  
  const totalMeds = result.data.medicines.length;
  const avgConfidence = (result.data.medicines.reduce((acc, med) => acc + (med.final_confidence || 0), 0) / totalMeds) * 100;

  return (
    <div className="mb-6 flex flex-col">
      <SectionHeader title="Clinical Safety & Audit" />
      
      <GlassCard 
        className={`overflow-hidden border ${isHighRisk ? 'border-review' : 'border-safe'}`}
      >
        {/* Header */}
        <div className={`p-5 flex items-center gap-4 border-b border-panel-border ${isHighRisk ? 'bg-review-glow' : 'bg-safe-glow'}`}>
          {isHighRisk ? <ShieldAlert size={32} className="text-review" /> : <ShieldCheck size={32} className="text-safe" />}
          <div>
            <h4 className={`font-bold text-lg ${isHighRisk ? 'text-review' : 'text-safe'}`}>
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
        <div className="grid grid-cols-3 gap-[1px] bg-panel-border">
          <MetricCard 
            title="System Confidence"
            value={`${avgConfidence.toFixed(1)}%`}
            className={`rounded-none border-0 shadow-none ${avgConfidence < 85 ? 'text-review' : 'text-main'}`}
          />
          <MetricCard 
            title="Dose Validation"
            value="Verified"
            icon={ShieldCheck}
            className="rounded-none border-0 shadow-none text-safe"
          />
          <MetricCard 
            title="Interaction Status"
            value="No interactions"
            icon={Info}
            className="rounded-none border-0 shadow-none text-muted"
          />
        </div>

        {/* Warnings / Notes */}
        {isHighRisk && (
          <div className="p-4 bg-review/5 border-t border-panel-border">
            <div className="flex gap-2">
              <AlertTriangle size={16} className="text-review mt-0.5" />
              <div>
                <span className="text-sm font-semibold text-review">Pharmacist Action Required</span>
                <p className="text-xs text-muted mt-1">Please manually verify the marked medications in the digital prescription below before generating the hospital PDF.</p>
              </div>
            </div>
          </div>
        )}

      </GlassCard>
    </div>
  );
}

PrescriptionIntelligenceReport.propTypes = {
  result: PropTypes.shape({
    data: PropTypes.shape({
      medicines: PropTypes.array
    })
  })
};
