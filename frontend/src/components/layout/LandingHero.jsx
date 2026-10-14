import React from 'react';
import { motion } from 'framer-motion';
import { Activity, ShieldCheck, Database, SearchCode, ArrowRight } from 'lucide-react';

export default function LandingHero({ onStartDemo, onStartUpload }) {
  return (
    <div style={{ minHeight: 'calc(100vh - 64px)', display: 'flex', flexDirection: 'column', backgroundColor: 'var(--bg-color)', color: 'var(--text-main)' }}>
      
      {/* Hero Section */}
      <main style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: '4rem 2rem', textAlign: 'center' }}>
        
        <motion.div initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4 }}>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-teal-50 border border-teal-200 text-teal-800 text-xs font-bold uppercase tracking-wider mb-6">
            <span className="w-2 h-2 rounded-full bg-teal-600 animate-pulse"></span>
            Deterministic Clinical Document Intelligence
          </div>
          
          <h1 style={{ fontSize: '3.75rem', fontWeight: 800, letterSpacing: '-0.03em', lineHeight: 1.15, marginBottom: '1.25rem', color: 'var(--text-main)' }}>
            Clinical Document <br/>
            <span style={{ color: 'var(--primary)' }}>Intelligence Workstation</span>
          </h1>
          <p className="text-muted" style={{ fontSize: '1.2rem', maxWidth: '620px', margin: '0 auto 2.5rem auto', lineHeight: 1.6 }}>
            A deterministic computer vision and pharmacovigilance pipeline engineered to extract handwritten prescriptions with zero hallucinations. Built for clinical accuracy and human verification.
          </p>
        </motion.div>

        <motion.div initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4, delay: 0.1 }} style={{ display: 'flex', gap: '1rem', justifyContent: 'center', flexWrap: 'wrap' }}>
          <button 
            className="btn-primary" 
            onClick={onStartDemo} 
            style={{ fontSize: '1rem', padding: '0.875rem 1.75rem', borderRadius: '6px', display: 'inline-flex', alignItems: 'center', gap: '0.5rem' }}
          >
            Launch Workstation Demo <ArrowRight size={18} />
          </button>
          
          <button 
            className="btn-outline" 
            onClick={onStartUpload} 
            style={{ fontSize: '1rem', padding: '0.875rem 1.75rem', borderRadius: '6px' }}
          >
            Upload Document Scan
          </button>
        </motion.div>

        {/* The Story / Architecture Blocks */}
        <motion.div 
          initial={{ opacity: 0 }} 
          animate={{ opacity: 1 }} 
          transition={{ duration: 0.5, delay: 0.3 }}
          style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1.5rem', width: '100%', maxWidth: '1050px', marginTop: '4.5rem', textAlign: 'left' }}
        >
          <div className="glass-panel" style={{ padding: '1.75rem' }}>
            <div className="w-10 h-10 rounded-lg bg-teal-50 border border-teal-200 flex items-center justify-center text-primary mb-4">
              <SearchCode size={20} />
            </div>
            <h3 className="font-bold text-slate-900 text-base mb-1.5">Deterministic OCR Extraction</h3>
            <p className="text-muted text-sm leading-relaxed">PaddleOCR DB++ & SVTR recognition models coupled with adaptive contrast enhancement to isolate prescription tokens from cursive handwriting.</p>
          </div>

          <div className="glass-panel" style={{ padding: '1.75rem' }}>
            <div className="w-10 h-10 rounded-lg bg-sky-50 border border-sky-200 flex items-center justify-center text-info mb-4">
              <Database size={20} />
            </div>
            <h3 className="font-bold text-slate-900 text-base mb-1.5">Formulary Entity Verification</h3>
            <p className="text-muted text-sm leading-relaxed">Extracted tokens are cross-referenced against a structured 1,354-medicine formulary using RapidFuzz WRatio and prefix normalization.</p>
          </div>

          <div className="glass-panel" style={{ padding: '1.75rem' }}>
            <div className="w-10 h-10 rounded-lg bg-emerald-50 border border-emerald-200 flex items-center justify-center text-safe mb-4">
              <ShieldCheck size={20} />
            </div>
            <h3 className="font-bold text-slate-900 text-base mb-1.5">Clinician Verification Guardrails</h3>
            <p className="text-muted text-sm leading-relaxed">Unreviewed records and confidence scores below safety thresholds are flagged with required pharmacist verification before final dispensing export.</p>
          </div>
        </motion.div>

      </main>
    </div>
  );
}
