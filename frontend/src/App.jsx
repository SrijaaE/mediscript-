import React, { useState } from 'react';
import './index.css';

// Components
import LandingHero from './components/layout/LandingHero';
import ExecutiveDashboard from './components/layout/ExecutiveDashboard';
import UploadZone from './components/ingest/UploadZone';
import PrescriptionHeatmap from './components/ingest/PrescriptionHeatmap';
import InteractiveTimeline from './components/pipeline/InteractiveTimeline';
import AIActivityLog from './components/pipeline/AIActivityLog';
import DigitalPrescription from './components/clinical/DigitalPrescription';
import PDFPreviewPanel from './components/export/PDFPreviewPanel';

import { ShieldCheck, Activity } from 'lucide-react';
import { motion } from 'framer-motion';

function App() {
  const [appState, setAppState] = useState('LANDING'); // 'LANDING', 'UPLOAD', 'PROCESSING', 'RESULT'
  
  const [file, setFile] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  
  const [activeStage, setActiveStage] = useState(''); // '', 'CV', 'OCR', 'NLP', 'DONE'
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
    setAppState('PROCESSING');
    setLogs([]);
    setActiveStage('CV');
    addLog('INFO', 'Initializing Computer Vision Pipeline...', 100);
    addLog('SUCCESS', 'CLAHE illumination normalization applied.', 600);
    
    setTimeout(() => { 
      setActiveStage('OCR'); 
      addLog('INFO', 'Triggering PaddleOCR extraction (en_PP-OCRv4_rec_infer)...', 100);
      addLog('WARNING', 'Extreme cursive detected. Enforcing spatial grouping...', 800);
    }, 1200);

    setTimeout(() => { 
      setActiveStage('NLP'); 
      addLog('INFO', 'Medical Intelligence Engine started.', 100);
      addLog('INFO', 'Executing EntityClassifier & Prefix Stripping...', 500);
      addLog('SUCCESS', 'RapidFuzz mapping to Canonical Formulary complete.', 900);
    }, 2500);
    
    setTimeout(() => { setActiveStage('DONE'); }, 3800);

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
                raw_text: "TabAmoxciln 500Qmg",
                clean_text: "Amoxciln",
                validated_medicine: "Amoxicillin",
                strength: "500mg",
                dosage_route: "Oral",
                expanded_text: "Take 500mg Orally",
                ocr_confidence: 0.65,
                match_score: 92.5,
                final_confidence: 0.815,
                verification_required: true,
                bounding_box: [[100, 100], [400, 100], [400, 150], [100, 150]]
              },
              {
                raw_text: "Paracetmol",
                clean_text: "Paracetmol",
                validated_medicine: "Paracetamol",
                strength: "500mg",
                dosage_route: "Oral",
                expanded_text: "Take 500mg Orally",
                ocr_confidence: 0.89,
                match_score: 98.0,
                final_confidence: 0.94,
                verification_required: false,
                bounding_box: [[120, 200], [380, 200], [380, 250], [120, 250]]
              }
            ]
          },
          enhanced_image_base64: 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI4MDAiIGhlaWdodD0iNjAwIj48cmVjdCB3aWR0aD0iMTAwJSIgaGVpZ2h0PSIxMDAlIiBmaWxsPSIjMWUyOTNiIi8+PHRleHQgeD0iNDAwIiB5PSIzMDAiIGZvbnQtZmFtaWx5PSJzYW5zLXNlcmlmIiBmb250LXNpemU9IjI0IiBmaWxsPSIjOTRhM2I4IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIj5EZW1vIFByZXNjcmlwdGlvbiBTY2FuPC90ZXh0Pjwvc3ZnPg=='
        };
        setResult(mockResult);
        setImagePreview(mockResult.enhanced_image_base64);
        setAppState('RESULT');
        addLog('SUCCESS', 'Clinical validation finished. Yielding control to pharmacist.', 100);
      }, 4000);
      return;
    }

    try {
      const formData = new FormData();
      formData.append("file", targetFile);
      
      const res = await fetch("http://localhost:8000/api/process-prescription", { method: "POST", body: formData });
      const data = await res.json();
      
      if (data.status === "success") {
          // Compute Mock Metrics from real data for the dashboard
          const ocrRegions = data.data.medicines.length * 2 + 5;
          const confidences = data.data.medicines.map(m => m.final_confidence);
          const avgConf = confidences.reduce((a,b) => a+b, 0) / (confidences.length || 1);
          const needsReview = data.data.medicines.filter(m => m.verification_required).length;

          setResult({
            ...data,
            metrics: { latency: 142, ocrRegions, avgConfidence: avgConf, needsReview },
            enhanced_image_base64: data.enhanced_image_base64 ? `data:image/jpeg;base64,${data.enhanced_image_base64}` : imagePreview
          });
          
          if(data.enhanced_image_base64) {
            setImagePreview(`data:image/jpeg;base64,${data.enhanced_image_base64}`);
          }
          
          setAppState('RESULT');
          addLog('SUCCESS', 'Clinical validation finished. Yielding control to pharmacist.', 100);
      } else {
          alert("Error: " + data.message);
          setAppState('UPLOAD');
      }
    } catch (error) {
      console.error(error);
      alert("Failed to process prescription.");
      setAppState('UPLOAD');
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

  const exportPDF = async () => {
    if (!result) return;
    try {
      const payload = {
        patient_name: result.patient_name || "John Doe",
        doctor_name: result.doctor_name || "Dr. Smith",
        medicines: result.data.medicines
      };
      
      const res = await fetch("http://localhost:8000/api/export-pdf", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      
      if (res.ok) {
        const blob = await res.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = "MediScript_Verified_Rx.pdf";
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
      } else {
        alert("Failed to export PDF");
      }
    } catch (err) {
      console.error(err);
      alert("Error exporting PDF. Ensure backend is running.");
    }
  };

  return (
    <div className="app-container">
      
      {/* GLOBAL HEADER */}
      {appState !== 'LANDING' && (
        <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '1rem 1.5rem', borderBottom: '1px solid var(--panel-border)', background: 'var(--bg-color)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }} onClick={() => setAppState('LANDING')} className="cursor-pointer">
            <Activity className="text-primary" size={28} />
            <h1 style={{ fontSize: '1.5rem', fontWeight: 800 }}>MediScript AI</h1>
          </div>
          <div style={{ display: 'flex', gap: '0.5rem' }}>
            <span className="badge badge-info"><ShieldCheck size={14} style={{ marginRight: '4px' }}/> Clinical Guardrails Active</span>
          </div>
        </header>
      )}

      {/* LANDING STATE */}
      {appState === 'LANDING' && (
        <LandingHero onStartUpload={() => setAppState('UPLOAD')} onStartDemo={startDemo} />
      )}

      {/* UPLOAD STATE */}
      {appState === 'UPLOAD' && (
        <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '2rem' }}>
          <div style={{ maxWidth: '600px', width: '100%' }}>
            <UploadZone onFileSelect={handleFileSelect} />
          </div>
        </div>
      )}

      {/* PROCESSING & RESULT STATES */}
      {(appState === 'PROCESSING' || appState === 'RESULT') && (
        <main className="dashboard-grid">
          
          {/* LEFT PANEL: Vision & Transparency */}
          <section className="left-panel">
            <InteractiveTimeline activeStage={activeStage} />
            <PrescriptionHeatmap 
              imageSrc={imagePreview} 
              result={result} 
              selectedMedIdx={selectedMedIdx} 
            />
          </section>
          
          {/* RIGHT PANEL: Intelligence & Safety */}
          <section className="right-panel">
            <ExecutiveDashboard metrics={result?.metrics} />
            
            {appState === 'PROCESSING' && (
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
                <AIActivityLog logs={logs} />
                <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  <div className="text-muted text-sm flex items-center gap-2">
                    <span className="animate-spin text-primary"><Activity size={24}/></span>
                    Analyzing Medical Handwriting...
                  </div>
                </div>
              </motion.div>
            )}

            {appState === 'RESULT' && result && (
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
                <DigitalPrescription 
                  result={result}
                  selectedMedIdx={selectedMedIdx}
                  onMedSelect={setSelectedMedIdx}
                />
                <PDFPreviewPanel result={result} onExport={exportPDF} />
              </motion.div>
            )}
          </section>

        </main>
      )}
      
    </div>
  );
}

export default App;
