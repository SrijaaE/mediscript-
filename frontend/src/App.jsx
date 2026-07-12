import { useState, useRef } from 'react';
import './index.css';

function App() {
  const [file, setFile] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  const [loadingState, setLoadingState] = useState(''); // '', 'CV', 'OCR', 'NLP', 'DONE'
  const [result, setResult] = useState(null);
  const [showEnhanced, setShowEnhanced] = useState(false);
  const [imgSize, setImgSize] = useState({ w: 1, h: 1 });
  const [selectedMedIdx, setSelectedMedIdx] = useState(null);
  const fileInputRef = useRef(null);

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setImagePreview(URL.createObjectURL(e.target.files[0]));
      setResult(null);
      setLoadingState('');
      setSelectedMedIdx(null);
    }
  };

  const processPrescription = async () => {
    if (!file) return;
    setLoadingState('CV');
    
    // Simulate pipeline timeline for demo UX
    setTimeout(() => { setLoadingState(prev => prev !== 'DONE' ? 'OCR' : prev); }, 1500);
    setTimeout(() => { setLoadingState(prev => prev !== 'DONE' ? 'NLP' : prev); }, 3000);
    
    try {
      const formData = new FormData();
      formData.append("file", file);
      
      const res = await fetch("http://localhost:8000/api/process-prescription", { method: "POST", body: formData });
      const data = await res.json();
      
      if (data.status === "success") {
          setResult(data);
          setLoadingState('DONE');
      } else {
          alert("Error: " + data.message);
          setLoadingState('');
      }
    } catch (error) {
      console.error(error);
      alert("Failed to process prescription.");
      setLoadingState('');
    }
  };

  const handleImageLoad = (e) => {
    setImgSize({ w: e.target.naturalWidth, h: e.target.naturalHeight });
  };

  const getColor = (conf) => {
    if (conf >= 0.9) return 'var(--green)';
    if (conf >= 0.75) return 'var(--yellow)';
    return 'var(--red)';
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
        a.download = "prescription.pdf";
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
      } else {
        alert("Failed to export PDF");
      }
    } catch (err) {
      console.error(err);
      alert("Error exporting PDF");
    }
  };

  return (
    <div className="app-container">
      <header>
        <h1>MediScript AI</h1>
        <p>Production-Grade Explainable Prescription Processing</p>
      </header>

      <main className="main-content">
        {/* LEFT PANEL: CV & Image View */}
        <section className="panel">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
            <h2>1. Document Analysis</h2>
            {result && (
              <button className="btn" style={{ padding: '0.4rem 0.8rem', fontSize: '0.85rem' }} onClick={() => setShowEnhanced(!showEnhanced)}>
                {showEnhanced ? 'View Original' : 'View CV Enhanced'}
              </button>
            )}
          </div>
          
          {!file ? (
            <div className="upload-zone" onClick={() => fileInputRef.current.click()}>
              <p>Drag and drop a prescription image, or click to browse.</p>
              <input type="file" ref={fileInputRef} onChange={handleFileChange} accept="image/*" />
            </div>
          ) : (
            <div className="compare-container">
              <img 
                src={showEnhanced && result ? result.enhanced_image_base64 : imagePreview} 
                alt="Prescription" 
                className="compare-image"
                onLoad={handleImageLoad}
              />
              
              {/* Confidence Heatmap Overlays */}
              {result && result.data.medicines.map((med, idx) => {
                if (!med.bounding_box || med.bounding_box.length < 4) return null;
                const pts = med.bounding_box;
                const minX = Math.min(pts[0][0], pts[1][0], pts[2][0], pts[3][0]);
                const maxX = Math.max(pts[0][0], pts[1][0], pts[2][0], pts[3][0]);
                const minY = Math.min(pts[0][1], pts[1][1], pts[2][1], pts[3][1]);
                const maxY = Math.max(pts[0][1], pts[1][1], pts[2][1], pts[3][1]);
                
                const left = (minX / imgSize.w) * 100;
                const top = (minY / imgSize.h) * 100;
                const width = ((maxX - minX) / imgSize.w) * 100;
                const height = ((maxY - minY) / imgSize.h) * 100;
                
                const confColor = getColor(med.final_confidence);
                
                return (
                  <div 
                    key={idx}
                    className={`bbox ${selectedMedIdx === idx ? 'selected' : ''}`}
                    style={{ left: `${left}%`, top: `${top}%`, width: `${width}%`, height: `${height}%`, borderColor: confColor }}
                    onClick={() => setSelectedMedIdx(idx)}
                  >
                    <div className="bbox-label" style={{ backgroundColor: confColor }}>
                      {med.medicine_name} {Math.round(med.final_confidence * 100)}%
                    </div>
                  </div>
                );
              })}
            </div>
          )}
          
          {file && loadingState !== 'DONE' && (
             <button className="btn" onClick={processPrescription} disabled={loadingState !== ''} style={{ width: '100%', marginTop: '1rem' }}>
               {loadingState === '' ? 'Run Medical Pipeline' : 'Processing...'}
             </button>
          )}

          {/* Timeline Stepper */}
          {loadingState !== '' && (
            <div className="timeline">
              <div className={`timeline-step ${['CV','OCR','NLP','DONE'].includes(loadingState) ? 'active' : ''} ${['OCR','NLP','DONE'].includes(loadingState) ? 'done' : ''}`}>1. CV Pipeline</div>
              <div className={`timeline-step ${['OCR','NLP','DONE'].includes(loadingState) ? 'active' : ''} ${['NLP','DONE'].includes(loadingState) ? 'done' : ''}`}>2. PaddleOCR</div>
              <div className={`timeline-step ${['NLP','DONE'].includes(loadingState) ? 'active' : ''} ${loadingState === 'DONE' ? 'done' : ''}`}>3. RapidFuzz & XAI</div>
            </div>
          )}
        </section>

        {/* RIGHT PANEL: XAI & Safety View */}
        <section className="panel">
          <h2>2. Explainable AI & Clinical Safety</h2>
          {!result ? (
            <div style={{ color: 'var(--text-muted)', textAlign: 'center', padding: '3rem 0' }}>
              Upload and process an image. Then click on a bounding box in the heatmap to view its AI decision pathway.
            </div>
          ) : selectedMedIdx === null ? (
            <div style={{ color: 'var(--text-muted)', textAlign: 'center', padding: '3rem 0' }}>
              Pipeline Finished! <br/><br/> Select a bounding box on the image to inspect the Medical Information Extraction logic.
            </div>
          ) : (
            (() => {
              const med = result.data.medicines[selectedMedIdx];
              const cv = med.clinical_validation?.dose_validation;
              return (
                <div className="xai-panel">
                  {/* Entity Information */}
                  <div className="xai-card">
                    <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                      <h3 style={{ color: getColor(med.final_confidence) }}>{med.validated_name || med.medicine_name}</h3>
                      <span className={`badge ${med.requires_manual_review ? 'yellow' : 'green'}`}>
                        {med.requires_manual_review ? 'Requires Review' : 'Verified'}
                      </span>
                    </div>
                    <div style={{ marginTop: '0.5rem', display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
                      <div><small style={{ color: 'var(--text-muted)' }}>Strength:</small> <b>{med.strength || 'N/A'}</b></div>
                      <div><small style={{ color: 'var(--text-muted)' }}>Dosage:</small> <b>{med.dosage || 'N/A'}</b></div>
                      <div><small style={{ color: 'var(--text-muted)' }}>Frequency:</small> <b>{med.frequency || 'N/A'}</b></div>
                      <div><small style={{ color: 'var(--text-muted)' }}>Duration:</small> <b>{med.duration || 'N/A'}</b></div>
                    </div>
                  </div>

                  {/* Explainable Decision Flow */}
                  <div className="xai-card">
                    <h3>Decision Pathway</h3>
                    <div className="xai-flow">
                      <div className="xai-node">
                        <small>Raw OCR</small><br/>
                        <span style={{textDecoration: 'line-through'}}>{med.explanation?.original_ocr}</span>
                      </div>
                      <span className="xai-arrow">➔</span>
                      <div className="xai-node">
                        <small>Token Stripping</small><br/>
                        {med.explanation?.extracted_candidate}
                      </div>
                      <span className="xai-arrow">➔</span>
                      <div className="xai-node">
                        <small>RapidFuzz</small><br/>
                        <b>{med.explanation?.rapidfuzz_match}</b>
                      </div>
                    </div>
                    <p style={{ marginTop: '1rem', fontSize: '0.85rem', color: 'var(--text-muted)', textAlign: 'center' }}>
                      Reason: {med.explanation?.reason}
                    </p>
                  </div>

                  {/* Confidence Breakdown */}
                  <div className="xai-card">
                    <h3>Confidence Breakdown</h3>
                    <div className="metrics-grid">
                      <div className="metric-box">
                        <div className="metric-val">{Math.round(med.ocr_confidence*100)}%</div>
                        <div className="metric-label">OCR Native</div>
                      </div>
                      <div className="metric-box">
                        <div className="metric-val">{Math.round(med.parser_confidence*100)}%</div>
                        <div className="metric-label">Parser Integrity</div>
                      </div>
                      <div className="metric-box">
                        <div className="metric-val">{Math.round(med.validation_confidence*100)}%</div>
                        <div className="metric-label">Fuzzy Match</div>
                      </div>
                      <div className="metric-box" style={{ borderColor: getColor(med.final_confidence) }}>
                        <div className="metric-val" style={{ color: getColor(med.final_confidence) }}>{Math.round(med.final_confidence*100)}%</div>
                        <div className="metric-label">Final Blended</div>
                      </div>
                    </div>
                  </div>

                  {/* Clinical Dose Safety */}
                  {cv && (
                    <div className="xai-card">
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <h3>Clinical Plausibility Check</h3>
                        <span className={`badge ${cv.severity === 'SAFE' ? 'green' : cv.severity === 'WARNING' ? 'yellow' : cv.severity === 'CRITICAL' ? 'red' : ''}`}>
                          {cv.severity}
                        </span>
                      </div>
                      <div className={`alert-box ${cv.severity}`}>
                        <div style={{ marginBottom: '0.5rem' }}><b>Detected Dose:</b> {cv.detected_dose} | <b>Expected Range:</b> {cv.expected_range}</div>
                        <div style={{ marginBottom: '0.5rem' }}><b>Reason:</b> {cv.reason}</div>
                        <div><b>Recommendation:</b> {cv.recommendation}</div>
                      </div>
                    </div>
                  )}
                </div>
              );
            })()
          )}
        </section>
      </main>
      
      {/* BOTTOM PANEL: Digital Prescription */}
      {result && loadingState === 'DONE' && (
        <section className="panel" style={{ marginTop: '2rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <h2>3. Digital Prescription</h2>
            <button className="btn" onClick={exportPDF}>Export to PDF</button>
          </div>
          
          <table className="prescription-table">
            <thead>
              <tr>
                <th>Medicine Name</th>
                <th>Strength</th>
                <th>Dosage</th>
                <th>Frequency</th>
                <th>Duration</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {result.data.medicines.map((med, idx) => {
                if (!med.is_plausible) return null;
                return (
                <tr 
                  key={idx} 
                  className={selectedMedIdx === idx ? 'selected-row' : ''} 
                  onClick={() => setSelectedMedIdx(idx)}
                >
                  <td style={{ color: getColor(med.final_confidence) }}><strong>{med.validated_name || med.medicine_name}</strong></td>
                  <td>{med.strength || '-'}</td>
                  <td>{med.dosage || '-'}</td>
                  <td>{med.frequency || '-'}</td>
                  <td>{med.duration || '-'}</td>
                  <td>
                    <span className={`badge ${med.requires_manual_review ? 'yellow' : 'green'}`}>
                      {med.requires_manual_review ? 'Review' : 'Verified'}
                    </span>
                  </td>
                </tr>
                );
              })}
            </tbody>
          </table>
        </section>
      )}
    </div>
  );
}

export default App;
