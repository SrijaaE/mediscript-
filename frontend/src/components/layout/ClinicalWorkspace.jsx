import React, { useState } from 'react';
import PropTypes from 'prop-types';
import { motion } from 'framer-motion';
import { AppState } from '../../constants/AppStates';
import { 
  FileText, 
  ShieldCheck, 
  Layers, 
  Activity, 
  FileDown, 
  CheckCircle2, 
  AlertCircle,
  HelpCircle
} from 'lucide-react';

import PrescriptionHeatmap from '../ingest/PrescriptionHeatmap';
import DigitalPrescription from '../clinical/DigitalPrescription';
import PrescriptionIntelligenceReport from '../clinical/PrescriptionIntelligenceReport';
import EvidenceChain from '../pipeline/EvidenceChain';
import PDFPreviewPanel from '../export/PDFPreviewPanel';
import StatusBadge, { BadgeVariant } from '../shared/StatusBadge';

export default function ClinicalWorkspace({
  appState,
  activeStage,
  result,
  selectedMedIdx,
  imagePreview,
  logs,
  onMedSelect,
  onVerifyMedicine,
  onExportPDF
}) {
  const [activeTab, setActiveTab] = useState('review'); // 'review' | 'report' | 'evidence' | 'export'

  if (appState !== AppState.PROCESSING && appState !== AppState.RESULT) {
    return null;
  }

  const isProcessing = appState === AppState.PROCESSING;
  const medicines = result?.data?.medicines || [];
  const verifiedCount = medicines.filter(m => !m.requires_manual_review && m.status === 'SAFE').length;
  const hasCritical = medicines.some(m => m.status === 'CRITICAL' || m.clinical_validation?.severity === 'CRITICAL');
  const allVerified = medicines.length > 0 && verifiedCount === medicines.length;

  return (
    <main className="workstation-grid flex-1 overflow-hidden p-4 lg:p-6 bg-[#F8F9FA]">
      
      {/* ========================================================
          LEFT: PRESCRIPTION VIEWER (High-fidelity Document Canvas)
          ======================================================== */}
      <section className="flex flex-col h-full min-h-[500px] overflow-hidden">
        <PrescriptionHeatmap 
          imageSrc={imagePreview} 
          result={result} 
          selectedMedIdx={selectedMedIdx}
          onMedSelect={onMedSelect}
          appState={appState}
        />
      </section>

      {/* ========================================================
          RIGHT: MEDICATION REVIEW & CLINICAL DECISION WORKSTATION
          ======================================================== */}
      <section className="flex flex-col h-full overflow-hidden bg-white border border-slate-200 rounded-md shadow-sm">
        
        {/* Workspace Action & Tabs Header */}
        <div className="flex items-center justify-between px-5 py-3 border-b border-slate-200 bg-white shrink-0">
          <div className="flex items-center gap-3">
            <div>
              <h2 className="text-sm font-bold text-slate-900 tracking-tight">Clinical Verification</h2>
              <div className="flex items-center gap-2 text-[0.6875rem] text-slate-500 mt-0.5">
                <span>Patient: <strong className="text-slate-700 font-mono">{result?.patient_name || 'NOT DETECTED'}</strong></span>
                <span>•</span>
                <span>Doctor: <strong className="text-slate-700 font-mono">{result?.doctor_name || 'NOT DETECTED'}</strong></span>
              </div>
            </div>
          </div>

          {/* Quick Tab Switcher */}
          <div className="flex items-center bg-slate-100 p-0.5 rounded border border-slate-200 text-xs font-medium">
            <button
              onClick={() => setActiveTab('review')}
              className={`px-3 py-1 rounded transition-colors ${
                activeTab === 'review'
                  ? 'bg-white text-slate-900 shadow-xs font-semibold'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Medications ({medicines.length})
            </button>
            <button
              onClick={() => setActiveTab('report')}
              className={`px-3 py-1 rounded transition-colors ${
                activeTab === 'report'
                  ? 'bg-white text-slate-900 shadow-xs font-semibold'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Safety Report
            </button>
            <button
              onClick={() => setActiveTab('evidence')}
              className={`px-3 py-1 rounded transition-colors ${
                activeTab === 'evidence'
                  ? 'bg-white text-slate-900 shadow-xs font-semibold'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Reasoning Chain
            </button>
            <button
              onClick={() => setActiveTab('export')}
              className={`px-3 py-1 rounded transition-colors flex items-center gap-1 ${
                activeTab === 'export'
                  ? 'bg-white text-slate-900 shadow-xs font-semibold'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              <FileDown size={12} />
              <span>PDF Draft</span>
            </button>
          </div>
        </div>

        {/* Scrollable Workstation Content */}
        <div className="flex-1 overflow-y-auto p-5">
          {isProcessing ? (
            <div className="h-full flex flex-col items-center justify-center text-center p-8 text-slate-500">
              <span className="w-8 h-8 border-2 border-[var(--primary)] border-t-transparent rounded-full animate-spin mb-3" />
              <p className="text-sm font-semibold text-slate-700">Executing Clinical Intelligence Cascade</p>
              <p className="text-xs text-slate-400 mt-1">Normalizing OCR tokens and querying canonical formulary database...</p>
            </div>
          ) : result ? (
            <>
              {/* TAB 1: Primary Task — Medication Review Queue */}
              {activeTab === 'review' && (
                <div className="flex flex-col">
                  {/* High Priority Critical Warning Banner */}
                  {hasCritical && (
                    <div className="mb-4 p-3 rounded bg-rose-50 border border-rose-200 text-rose-900 flex items-start gap-2.5 text-xs">
                      <span className="p-1 rounded bg-rose-200 text-rose-800 shrink-0 mt-0.5 font-bold">!</span>
                      <div>
                        <strong className="font-bold text-rose-950 block">CRITICAL OVERDOSE HAZARD DETECTED</strong>
                        <p className="mt-0.5 text-rose-800 leading-relaxed">
                          One or more detected medications exceed maximum formulary reference limits. Prescriptions with critical alerts cannot be dispensed without clinician adjustment.
                        </p>
                      </div>
                    </div>
                  )}

                  <DigitalPrescription 
                    result={result} 
                    selectedMedIdx={selectedMedIdx}
                    onMedSelect={onMedSelect}
                    onVerify={onVerifyMedicine}
                  />

                  {/* Quick Export Panel footer inside review tab */}
                  <div className="mt-6 pt-4 border-t border-slate-200 flex items-center justify-between">
                    <div className="text-xs text-slate-500">
                      {allVerified ? (
                        <span className="text-emerald-700 font-semibold flex items-center gap-1">
                          <CheckCircle2 size={14} /> All medications clinically verified
                        </span>
                      ) : (
                        <span>
                          {medicines.length - verifiedCount} medication(s) require review prior to verified export.
                        </span>
                      )}
                    </div>

                    <div className="flex items-center gap-2">
                      <button 
                        onClick={() => onExportPDF(false)}
                        className="btn-outline text-xs py-1.5 px-3"
                      >
                        <FileDown size={14} />
                        Export Draft (PDF)
                      </button>

                      <button 
                        onClick={() => onExportPDF(true)}
                        disabled={!allVerified || hasCritical}
                        className="btn-primary text-xs py-1.5 px-3"
                        title={allVerified ? "Export clinician verified prescription" : "Approve all items first"}
                      >
                        <ShieldCheck size={14} />
                        Export Verified PDF
                      </button>
                    </div>
                  </div>
                </div>
              )}

              {/* TAB 2: Clinical Safety Report */}
              {activeTab === 'report' && (
                <PrescriptionIntelligenceReport result={result} />
              )}

              {/* TAB 3: Evidence Chain & Explainability */}
              {activeTab === 'evidence' && (
                <EvidenceChain result={result} isProcessing={isProcessing} />
              )}

              {/* TAB 4: PDF Preview Panel */}
              {activeTab === 'export' && (
                <PDFPreviewPanel result={result} onExport={onExportPDF} />
              )}
            </>
          ) : (
            <div className="h-full flex items-center justify-center text-slate-400 text-xs">
              No prescription analysis data available.
            </div>
          )}
        </div>

      </section>

    </main>
  );
}

ClinicalWorkspace.propTypes = {
  appState: PropTypes.string.isRequired,
  activeStage: PropTypes.string.isRequired,
  result: PropTypes.object,
  selectedMedIdx: PropTypes.number,
  imagePreview: PropTypes.string,
  logs: PropTypes.array.isRequired,
  onMedSelect: PropTypes.func.isRequired,
  onVerifyMedicine: PropTypes.func.isRequired,
  onExportPDF: PropTypes.func.isRequired,
};
