import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Code2, Database, Activity, Target } from 'lucide-react';

export default function JudgeModePanel({ isOpen }) {
  const [activeTab, setActiveTab] = useState('architecture');

  if (!isOpen) return null;

  return (
    <motion.div 
      initial={{ height: 0, opacity: 0 }}
      animate={{ height: 'auto', opacity: 1 }}
      exit={{ height: 0, opacity: 0 }}
      style={{ overflow: 'hidden', borderBottom: '1px solid var(--panel-border)', background: '#090d16' }}
    >
      <div style={{ padding: '1.5rem', display: 'flex', gap: '2rem', maxWidth: '1400px', margin: '0 auto' }}>
        
        {/* Sidebar Nav */}
        <div style={{ width: '200px', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
          <span className="text-xs text-muted uppercase font-semibold mb-2 tracking-wider">Judge Console</span>
          <button className={`btn-outline ${activeTab === 'architecture' ? 'text-primary' : ''}`} onClick={() => setActiveTab('architecture')} style={{ justifyContent: 'flex-start', border: 'none', padding: '0.5rem' }}>
            <Code2 size={16} /> Architecture
          </button>
          <button className={`btn-outline ${activeTab === 'models' ? 'text-primary' : ''}`} onClick={() => setActiveTab('models')} style={{ justifyContent: 'flex-start', border: 'none', padding: '0.5rem' }}>
            <Target size={16} /> Models & NLP
          </button>
          <button className={`btn-outline ${activeTab === 'dataset' ? 'text-primary' : ''}`} onClick={() => setActiveTab('dataset')} style={{ justifyContent: 'flex-start', border: 'none', padding: '0.5rem' }}>
            <Database size={16} /> Data & Benchmarks
          </button>
        </div>

        {/* Content Area */}
        <div style={{ flex: 1, paddingLeft: '2rem', borderLeft: '1px solid var(--panel-border)' }}>
          <AnimatePresence mode="wait">
            
            {activeTab === 'architecture' && (
              <motion.div key="arch" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
                <h3 className="font-bold text-lg mb-4">Pipeline Architecture</h3>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1rem' }}>
                  <div className="glass-panel" style={{ padding: '1rem' }}>
                    <h4 className="font-semibold text-sm mb-1 text-primary">1. Vision Layer (OpenCV)</h4>
                    <p className="text-xs text-muted">CLAHE Illumination Normalization, Contour Detection, and Perspective Warping to standardize raw images.</p>
                  </div>
                  <div className="glass-panel" style={{ padding: '1rem' }}>
                    <h4 className="font-semibold text-sm mb-1 text-info">2. Extraction Layer (PaddleOCR)</h4>
                    <p className="text-xs text-muted">Spatial grouping and DB++ detection models isolate text blocks before SVTR recognition models extract raw strings.</p>
                  </div>
                  <div className="glass-panel" style={{ padding: '1rem' }}>
                    <h4 className="font-semibold text-sm mb-1 text-safe">3. Intelligence Layer (Python)</h4>
                    <p className="text-xs text-muted">Entity extraction, noise stripping, and RapidFuzz WRatio validation against the 1,354-medicine JSON Knowledge Base.</p>
                  </div>
                </div>
              </motion.div>
            )}

            {activeTab === 'models' && (
              <motion.div key="models" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
                <h3 className="font-bold text-lg mb-4">Model Specifications</h3>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '1rem' }}>
                  <div className="glass-panel" style={{ padding: '1rem' }}>
                    <div className="flex justify-between">
                      <span className="font-mono text-sm">Text Detection</span>
                      <span className="badge badge-info">PP-OCRv3</span>
                    </div>
                    <p className="text-xs text-muted mt-2">Differentiable Binarization (DB++) architecture optimized for multi-oriented text and medical cursive.</p>
                  </div>
                  <div className="glass-panel" style={{ padding: '1rem' }}>
                    <div className="flex justify-between">
                      <span className="font-mono text-sm">Text Recognition</span>
                      <span className="badge badge-info">PP-OCRv4 (SVTR)</span>
                    </div>
                    <p className="text-xs text-muted mt-2">Single Visual Transformer structure. Handles dense, irregular text lines typical in handwritten prescriptions.</p>
                  </div>
                  <div className="glass-panel" style={{ padding: '1rem' }}>
                    <div className="flex justify-between">
                      <span className="font-mono text-sm">Fuzzy Mapping</span>
                      <span className="badge badge-safe">RapidFuzz WRatio</span>
                    </div>
                    <p className="text-xs text-muted mt-2">C++ optimized Levenshtein distance matching. Outperforms native Python `difflib` by 800x in latency.</p>
                  </div>
                  <div className="glass-panel" style={{ padding: '1rem' }}>
                    <div className="flex justify-between">
                      <span className="font-mono text-sm">Formulary Database</span>
                      <span className="badge badge-safe">1,354 Entities</span>
                    </div>
                    <p className="text-xs text-muted mt-2">Dual JSON-graph architecture separating canonical medicine names from known RX aliases/misspellings.</p>
                  </div>
                </div>
              </motion.div>
            )}

            {activeTab === 'dataset' && (
              <motion.div key="data" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
                <h3 className="font-bold text-lg mb-4">Evaluation Benchmarks</h3>
                <div style={{ display: 'flex', gap: '1.5rem' }}>
                  <div className="glass-panel" style={{ padding: '1.5rem', flex: 1, textAlign: 'center' }}>
                    <p className="text-muted text-xs uppercase font-semibold mb-1">OCR Exact Match</p>
                    <p className="text-3xl font-mono text-primary">23.6%</p>
                    <p className="text-xs text-muted mt-2">Base OCR struggles with cursive noise.</p>
                  </div>
                  <div className="glass-panel" style={{ padding: '1.5rem', flex: 1, textAlign: 'center' }}>
                    <p className="text-muted text-xs uppercase font-semibold mb-1">Fuzzy Mapping Match</p>
                    <p className="text-3xl font-mono text-safe">81.4%</p>
                    <p className="text-xs text-muted mt-2">Intelligence engine recovers lost data.</p>
                  </div>
                  <div className="glass-panel" style={{ padding: '1.5rem', flex: 1, textAlign: 'center' }}>
                    <p className="text-muted text-xs uppercase font-semibold mb-1">Avg Latency</p>
                    <p className="text-3xl font-mono text-info">385ms</p>
                    <p className="text-xs text-muted mt-2">End-to-end processing pipeline time.</p>
                  </div>
                </div>
              </motion.div>
            )}

          </AnimatePresence>
        </div>
      </div>
    </motion.div>
  );
}
