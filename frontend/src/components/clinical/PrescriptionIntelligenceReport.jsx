import React from 'react';
import PropTypes from 'prop-types';
import { 
  ShieldAlert, 
  ShieldCheck, 
  AlertTriangle, 
  AlertOctagon, 
  Info, 
  FileX, 
  HelpCircle,
  FileCheck2,
  Stethoscope
} from 'lucide-react';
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

  const medicines = result.data.medicines;
  const totalMeds = medicines.length;
  const report = result.data.clinical_decision_report || {};

  // Status hierarchy from backend report (never default missing status to SAFE)
  const overallStatus = report.overall_status || 'REVIEW_REQUIRED';
  const isCritical = overallStatus === 'CRITICAL' || medicines.some(m => m.status === 'CRITICAL');
  const isReviewRequired = isCritical || overallStatus !== 'SAFE' || medicines.some(m => m.requires_manual_review || m.status !== 'SAFE');

  // Compute average confidence honestly (exclude null/undefined)
  const validConfidences = medicines
    .map(m => (m.final_confidence != null ? m.final_confidence : m.confidence_metrics?.overall_score))
    .filter(c => c != null && !isNaN(c));
  const avgConf = validConfidences.length > 0
    ? (validConfidences.reduce((acc, val) => acc + val, 0) / validConfidences.length) * 100
    : null;

  // Real dose validation summary
  const hasCriticalDose = medicines.some(m => m.clinical_validation?.severity === 'CRITICAL');
  const hasWarningDose = medicines.some(m => m.clinical_validation?.severity === 'WARNING');
  const hasUnassessedDose = medicines.some(m => m.clinical_validation?.severity === 'NOT_ASSESSED' || !m.clinical_validation);

  let doseValidationLabel = 'Not Assessed';
  let doseValidationClass = 'text-slate-500';
  let DoseIcon = HelpCircle;

  if (hasCriticalDose) {
    doseValidationLabel = 'CRITICAL OVERDOSE';
    doseValidationClass = 'text-rose-700';
    DoseIcon = AlertOctagon;
  } else if (hasWarningDose) {
    doseValidationLabel = 'Dose Warning';
    doseValidationClass = 'text-amber-700';
    DoseIcon = AlertTriangle;
  } else if (hasUnassessedDose) {
    doseValidationLabel = 'Unassessed Bounds';
    doseValidationClass = 'text-slate-600';
    DoseIcon = HelpCircle;
  } else if (medicines.length > 0) {
    doseValidationLabel = 'Within Limits';
    doseValidationClass = 'text-emerald-700';
    DoseIcon = ShieldCheck;
  }

  const criticalAlerts = report.critical_alerts || [];
  const warnings = report.warnings || [];

  return (
    <div className="mb-4 flex flex-col">
      <SectionHeader 
        title="Clinical Safety & Decision Report" 
        description="Deterministic formulary cross-checks and clinical rule evaluations"
      />
      
      <GlassCard 
        className={`overflow-hidden border ${
          isCritical 
            ? 'border-rose-300 bg-white' 
            : isReviewRequired 
              ? 'border-amber-200 bg-white' 
              : 'border-emerald-200 bg-white'
        }`}
      >
        {/* Header Status Banner */}
        <div className={`p-4 flex items-center gap-3.5 border-b ${
          isCritical 
            ? 'bg-rose-50 border-rose-200' 
            : isReviewRequired 
              ? 'bg-amber-50 border-amber-200' 
              : 'bg-emerald-50 border-emerald-200'
        }`}>
          {isCritical ? (
            <AlertOctagon size={24} className="text-rose-700 shrink-0" />
          ) : isReviewRequired ? (
            <ShieldAlert size={24} className="text-amber-700 shrink-0" />
          ) : (
            <ShieldCheck size={24} className="text-emerald-700 shrink-0" />
          )}
          <div>
            <h4 className={`font-bold text-sm leading-tight ${
              isCritical ? 'text-rose-900' : isReviewRequired ? 'text-amber-900' : 'text-emerald-900'
            }`}>
              {isCritical 
                ? 'CRITICAL SAFETY HAZARD DETECTED' 
                : isReviewRequired 
                  ? 'Clinical Review Required Prior to Dispensing' 
                  : 'Formulary Checks Passed — Clinically Reviewed'}
            </h4>
            <p className="text-xs text-slate-600 mt-0.5">
              {isCritical 
                ? 'One or more prescribed doses exceed established safety ceilings. Prescription cannot be dispensed without clinician adjustment.'
                : isReviewRequired 
                  ? `${medicines.filter(m => m.requires_manual_review || m.status !== 'SAFE').length} of ${totalMeds} medications require human pharmacist or clinician review.`
                  : `All ${totalMeds} medications matched known formulary limits.`}
            </p>
          </div>
        </div>

        {/* Safety Metrics Grid */}
        <div className="grid grid-cols-3 divide-x divide-slate-100 bg-white border-b border-slate-100 text-center">
          <div className="p-3">
            <span className="text-[0.6875rem] font-semibold text-slate-400 uppercase tracking-wider block mb-1">
              OCR Identity
            </span>
            <span className="text-base font-mono font-bold text-slate-800">
              {avgConf != null ? `${avgConf.toFixed(1)}%` : 'NOT ASSESSED'}
            </span>
          </div>

          <div className="p-3">
            <span className="text-[0.6875rem] font-semibold text-slate-400 uppercase tracking-wider block mb-1">
              Dose Validation
            </span>
            <span className={`text-base font-bold flex items-center justify-center gap-1 ${doseValidationClass}`}>
              <DoseIcon size={14} />
              <span>{doseValidationLabel}</span>
            </span>
          </div>

          <div className="p-3">
            <span className="text-[0.6875rem] font-semibold text-slate-400 uppercase tracking-wider block mb-1">
              Interactions
            </span>
            <span className="text-base font-bold text-slate-400 flex items-center justify-center gap-1">
              <Info size={14} />
              <span>NOT ASSESSED</span>
            </span>
          </div>
        </div>

        {/* Critical Alerts Block */}
        {criticalAlerts.length > 0 && (
          <div className="p-3.5 bg-rose-50/70 border-b border-rose-100 flex flex-col gap-2">
            <div className="flex items-center gap-1.5 text-rose-800 text-xs font-bold uppercase tracking-wider">
              <AlertOctagon size={14} />
              <span>Critical Safety Violations ({criticalAlerts.length})</span>
            </div>
            <div className="flex flex-col gap-1.5">
              {criticalAlerts.map((alert, idx) => (
                <div key={idx} className="p-2 rounded bg-white border border-rose-200 text-xs flex flex-col gap-0.5">
                  <div className="flex justify-between items-center">
                    <span className="font-bold text-rose-900">{alert.medicine}</span>
                    <span className="font-semibold text-rose-700 bg-rose-100 px-1.5 py-0.2 rounded text-[0.6875rem]">{alert.action_required}</span>
                  </div>
                  <p className="text-slate-700">{alert.message}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Formulary Warnings Block */}
        {warnings.length > 0 && (
          <div className="p-3.5 bg-amber-50/50 flex flex-col gap-2">
            <div className="flex items-center gap-1.5 text-amber-800 text-xs font-bold uppercase tracking-wider">
              <AlertTriangle size={14} />
              <span>Formulary Warnings ({warnings.length})</span>
            </div>
            <div className="flex flex-col gap-1.5">
              {warnings.map((warn, idx) => (
                <div key={idx} className="p-2 rounded bg-white border border-amber-200 text-xs flex flex-col gap-0.5">
                  <div className="flex justify-between items-center">
                    <span className="font-bold text-slate-800">{warn.medicine}</span>
                    <span className="text-amber-700 font-medium text-[0.6875rem]">{warn.action_required}</span>
                  </div>
                  <p className="text-slate-600">{warn.message}</p>
                </div>
              ))}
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
      medicines: PropTypes.array,
      clinical_decision_report: PropTypes.object
    })
  })
};
