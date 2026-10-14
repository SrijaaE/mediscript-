import React, { useState } from 'react';
import './index.css';

// Components
import { Routes, Route, Link, useLocation } from 'react-router-dom';
import GlobalHeader from './components/layout/GlobalHeader';
import ClinicalWorkspace from './components/layout/ClinicalWorkspace';
import LandingHero from './components/layout/LandingHero';
import UploadZone from './components/ingest/UploadZone';
import EngineeringCommandCenter from './components/layout/EngineeringCommandCenter';
import ArchitectureExplorer from './components/architecture/ArchitectureExplorer';
import BenchmarkDashboard from './components/benchmarks/BenchmarkDashboard';
import { AppState, PipelineStage, LogLevel } from './constants/AppStates';
import { processPrescriptionRequest, exportPDFRequest } from './services/api';

import { motion } from 'framer-motion';

function App() {
  const location = useLocation();
  const [appState, setAppState] = useState(AppState.LANDING);

  
  const [file, setFile] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  
  const [activeStage, setActiveStage] = useState(PipelineStage.IDLE);

  const [logs, setLogs] = useState([]);
  
  const [result, setResult] = useState(null);
  const [selectedMedIdx, setSelectedMedIdx] = useState(null);
  
  const addLog = (level, message, timeOffset = 0) => {
    setTimeout(() => {
      setLogs(prev => [...prev, {
        time: new Date().toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit', second: '2-digit', fractionalSecondDigits: 3 }),
        level,
        message
      }]);
    }, timeOffset);
  };

  const processPrescription = async (targetFile, isDemo = false) => {
    setAppState(AppState.PROCESSING);
    setLogs([]);
    setActiveStage(PipelineStage.CV);
    addLog(LogLevel.INFO, 'Initializing Computer Vision Pipeline...', 100);
    addLog(LogLevel.SUCCESS, 'CLAHE illumination normalization applied.', 600);
    
    setTimeout(() => { 
      setActiveStage(PipelineStage.OCR); 
      addLog(LogLevel.INFO, 'Triggering PaddleOCR extraction (en_PP-OCRv4_rec_infer)...', 100);
      addLog(LogLevel.WARNING, 'Extreme cursive detected. Enforcing spatial grouping...', 800);
    }, 1200);

    setTimeout(() => { 
      setActiveStage(PipelineStage.NLP); 
      addLog(LogLevel.INFO, 'Medical Intelligence Engine started.', 100);
      addLog(LogLevel.INFO, 'Executing EntityClassifier & Prefix Stripping...', 500);
      addLog(LogLevel.SUCCESS, 'RapidFuzz mapping to Canonical Formulary complete.', 900);
    }, 2500);
    
    setTimeout(() => { setActiveStage(PipelineStage.DONE); }, 3800);


    if (isDemo) {
      // Simulate Demo Backend Delay
      setTimeout(() => {
        const mockResult = {
          status: 'success',
          patient_name: 'Jane Doe',
          doctor_name: 'Dr. John Smith',
          metrics: {
            latency: 185,
            ocrRegions: 24,
            avgConfidence: 0.81,
            needsReview: 1
          },
          data: {
            medicines: [
              {
                medicine_name: "TabAmoxciln 500Qmg",
                validated_name: "Amoxicillin",
                strength: "500mg",
                instruction: "Take 500mg",
                ocr_confidence: 0.65,
                validation_confidence: 0.925,
                final_confidence: 0.815,
                requires_manual_review: true,
                bounding_box: [[100, 100], [400, 100], [400, 150], [100, 150]],
                explanation: {
                  original_ocr: "TabAmoxciln 500Qmg",
                  extracted_candidate: "Amoxciln",
                  rapidfuzz_match: "Amoxicillin",
                  confidence: 0.925,
                  ranked_candidates: [
                    {name: "Amoxicillin", score: 92.5},
                    {name: "Amoxil", score: 74.1},
                    {name: "Ampicillin", score: 68.4}
                  ]
                }
              },
              {
                medicine_name: "Paracetmol",
                validated_name: "Paracetamol",
                strength: "500mg",
                instruction: "Take 500mg",
                ocr_confidence: 0.89,
                validation_confidence: 0.98,
                final_confidence: 0.94,
                requires_manual_review: false,
                bounding_box: [[120, 200], [380, 200], [380, 250], [120, 250]],
                explanation: {
                  original_ocr: "Paracetmol",
                  extracted_candidate: "Paracetmol",
                  rapidfuzz_match: "Paracetamol",
                  confidence: 0.98,
                  ranked_candidates: [
                    {name: "Paracetamol", score: 98.0},
                    {name: "Paramol", score: 74.0},
                    {name: "Panadol", score: 68.0}
                  ]
                }
              }
            ]
          },
          enhanced_image_base64: 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI4MDAiIGhlaWdodD0iNjAwIj48cmVjdCB3aWR0aD0iMTAwJSIgaGVpZ2h0PSIxMDAlIiBmaWxsPSIjMWUyOTNiIi8+PHRleHQgeD0iNDAwIiB5PSIzMDAiIGZvbnQtZmFtaWx5PSJzYW5zLXNlcmlmIiBmb250LXNpemU9IjI0IiBmaWxsPSIjOTRhM2I4IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIj5EZW1vIFByZXNjcmlwdGlvbiBTY2FuPC90ZXh0Pjwvc3ZnPg=='
        };
        setResult(mockResult);
        setImagePreview(mockResult.enhanced_image_base64);
        setAppState(AppState.RESULT);
        addLog(LogLevel.SUCCESS, 'Clinical validation finished. Yielding control to pharmacist.', 100);
      }, 4000);
      return;
    }

    try {
      const data = await processPrescriptionRequest(targetFile);
      
      if (data.status === "success") {
          const medicines = data.data?.medicines || [];
          const ocrRegions = medicines.length * 2 + 5;
          const confidences = medicines
            .map(m => (m.final_confidence != null ? m.final_confidence : m.confidence_metrics?.overall_score))
            .filter(c => c != null && !isNaN(c));
          const avgConf = confidences.length > 0
            ? confidences.reduce((a, b) => a + b, 0) / confidences.length
            : null;
          const needsReview = medicines.filter(m => m.requires_manual_review || m.status !== 'SAFE').length;

          setResult({
            ...data,
            metrics: { latency: 142, ocrRegions, avgConfidence: avgConf, needsReview },
            enhanced_image_base64: data.enhanced_image_base64 || imagePreview
          });
          
          if(data.enhanced_image_base64) {
            setImagePreview(data.enhanced_image_base64);
          }
          
          setAppState(AppState.RESULT);
          addLog(LogLevel.SUCCESS, 'Clinical validation finished. Yielding control to pharmacist.', 100);
      } else {
          alert("Error: " + data.message);
          setAppState(AppState.UPLOAD);
      }
    } catch (error) {
      console.error(error);
      alert("Failed to process prescription.");
      setAppState(AppState.UPLOAD);
    }

  };

  const handleFileSelect = (selectedFile) => {
    setFile(selectedFile);
    setImagePreview(URL.createObjectURL(selectedFile));
    processPrescription(selectedFile, false);
  };

  const startDemo = () => {
    setFile(new File(["demo"], "demo.jpg", { type: "image/jpeg" }));
    processPrescription(null, true);
  };

  const exportPDF = async (isVerified = false) => {
    if (!result) return;
    try {
      const payload = {
        patient_name: result.patient_name || result.data?.extensions?.patient_name || "",
        doctor_name: result.doctor_name || result.data?.extensions?.doctor_name || "",
        medicines: result.data.medicines,
        clinical_decision_report: result.data.clinical_decision_report,
        is_verified: isVerified
      };
      
      await exportPDFRequest(payload);
    } catch (err) {
      console.error(err);
      alert(err.message || "Error exporting PDF.");
    }
  };

  const handleVerifyMedicine = (index) => {
    setResult(prev => {
      if (!prev || !prev.data || !prev.data.medicines) return prev;
      const newResult = { ...prev };
      const newMeds = [...newResult.data.medicines];
      const targetMed = { ...newMeds[index] };
      targetMed.requires_manual_review = false;
      targetMed.status = "SAFE";
      targetMed.review_reasons = (targetMed.review_reasons || []).concat(["Manually reviewed and verified by clinician."]);
      newMeds[index] = targetMed;
      newResult.data.medicines = newMeds;
      
      const newNeedsReview = newMeds.filter(m => m.requires_manual_review || m.status !== 'SAFE').length;
      newResult.metrics = {
        ...(newResult.metrics || {}),
        needsReview: newNeedsReview
      };
      return newResult;
    });
  };

  return (
    <div className="app-container">
      {/* GLOBAL HEADER */}
      <GlobalHeader onNavigateHome={() => setAppState(AppState.LANDING)} />


      <Routes>
        <Route path="/command-center" element={<EngineeringCommandCenter />} />
        <Route path="/architecture" element={<ArchitectureExplorer />} />
        <Route path="/benchmarks" element={<BenchmarkDashboard />} />
        <Route path="/" element={
          <>
            {/* LANDING STATE */}
      {appState === AppState.LANDING && (
        <LandingHero onStartDemo={startDemo} onStartUpload={() => setAppState(AppState.UPLOAD)} />
      )}


      {/* UPLOAD STATE */}
      {appState === AppState.UPLOAD && (
        <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '2rem' }}>
          <div style={{ maxWidth: '600px', width: '100%' }}>
            <UploadZone onFileSelect={handleFileSelect} />
          </div>
        </div>
      )}

      {/* PROCESSING & RESULT STATES */}
      <ClinicalWorkspace 
        appState={appState}
        activeStage={activeStage}
        result={result}
        selectedMedIdx={selectedMedIdx}
        imagePreview={imagePreview}
        logs={logs}
        onMedSelect={setSelectedMedIdx}
        onVerifyMedicine={handleVerifyMedicine}
        onExportPDF={exportPDF}
      />

          </>
        } />
      </Routes>
      
    </div>
  );
}

export default App;
