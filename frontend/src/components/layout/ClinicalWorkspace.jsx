import React from 'react';
import PropTypes from 'prop-types';
import { motion } from 'framer-motion';
import { AppState } from '../../constants/AppStates';

import InteractiveTimeline from '../pipeline/InteractiveTimeline';
import PrescriptionHeatmap from '../ingest/PrescriptionHeatmap';
import PipelineSummary from '../pipeline/PipelineSummary';
import EvidenceChain from '../pipeline/EvidenceChain';
import AIActivityLog from '../pipeline/AIActivityLog';
import PrescriptionIntelligenceReport from '../clinical/PrescriptionIntelligenceReport';
import DigitalPrescription from '../clinical/DigitalPrescription';
import PDFPreviewPanel from '../export/PDFPreviewPanel';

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
  if (appState !== AppState.PROCESSING && appState !== AppState.RESULT) {
    return null;
  }

  const isProcessing = appState === AppState.PROCESSING;

  return (
    <main className="grid grid-cols-1 lg:grid-cols-12 gap-6 p-6 min-h-[calc(100vh-80px)]">
      
      {/* LEFT PANEL: Vision & Transparency (Col-span 5) */}
      <section className="lg:col-span-5 flex flex-col gap-6">
        <InteractiveTimeline activeStage={activeStage} isProcessing={isProcessing} />
        <PrescriptionHeatmap 
          imageSrc={imagePreview} 
          result={result} 
          selectedMedIdx={selectedMedIdx}
          appState={appState}
        />
      </section>
      
      {/* RIGHT PANEL: Intelligence & Safety (Col-span 7) */}
      <section className="lg:col-span-7 flex flex-col gap-6 overflow-hidden">
        
        <PipelineSummary 
          metrics={result?.metrics} 
          isProcessing={isProcessing} 
        />
        
        {isProcessing && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex-1 flex flex-col">
            <AIActivityLog logs={logs} />
          </motion.div>
        )}

        {!isProcessing && result && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex-1 flex flex-col overflow-y-auto pr-2 pb-10">
            <PrescriptionIntelligenceReport result={result} />
            <EvidenceChain result={result} isProcessing={isProcessing} />
            
            <DigitalPrescription 
              result={result} 
              selectedMedIdx={selectedMedIdx}
              onMedSelect={onMedSelect}
              onVerify={onVerifyMedicine}
            />
            
            <div className="mt-8">
              <PDFPreviewPanel result={result} onExport={onExportPDF} />
            </div>
          </motion.div>
        )}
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
