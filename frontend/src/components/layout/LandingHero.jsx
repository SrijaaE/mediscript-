import React from 'react';
import { motion } from 'framer-motion';
import { Activity, ShieldCheck, Database, SearchCode, ArrowRight } from 'lucide-react';

export default function LandingHero({ onStartDemo, onStartUpload }) {
  return (
    <div style={{ minHeight: 'calc(100vh - 64px)', display: 'flex', flexDirection: 'column', backgroundColor: 'var(--bg-color)', color: 'var(--text-main)' }}>
      
      {/* Hero Section */}
      <main style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: '4rem 2rem', textAlign: 'center' }}>
        
        <motion.div initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4 }}>
          <h1 style={{ fontSize: '4rem', fontWeight: 800, letterSpacing: '-0.04em', lineHeight: 1.1, marginBottom: '1.5rem' }}>
            Clinical Decision <br/> Intelligence Platform
          </h1>
          <p className="text-muted" style={{ fontSize: '1.25rem', maxWidth: '600px', margin: '0 auto 2.5rem auto', lineHeight: 1.6 }}>
            A deterministic, deterministic AI pipeline engineered to digitize handwritten prescriptions with zero hallucinations. Built for clinical safety.
          </p>
        </motion.div>

        <motion.div initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4, delay: 0.1 }} style={{ display: 'flex', gap: '1rem', justifyContent: 'center' }}>
          <button 
            className="btn-primary" 
            onClick={onStartDemo} 
            style={{ fontSize: '1.1rem', padding: '1rem 2rem', background: '#f8fafc', color: '#0f172a', borderRadius: '4px' }}
          >
            Launch Live Demo <ArrowRight size={18} />
          </button>
          
          <button 
            className="btn-outline" 
            onClick={onStartUpload} 
            style={{ fontSize: '1.1rem', padding: '1rem 2rem', borderRadius: '4px' }}
          >
            Upload Custom Prescription
          </button>
        </motion.div>

        {/* The Story / Architecture Blocks */}
        <motion.div 
          initial={{ opacity: 0 }} 
          animate={{ opacity: 1 }} 
          transition={{ duration: 0.5, delay: 0.3 }}
          style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '1.5rem', width: '100%', maxWidth: '1000px', marginTop: '5rem', textAlign: 'left' }}
        >
          <div className="glass-panel" style={{ padding: '2rem' }}>
            <SearchCode size={24} className="text-primary mb-4" />
            <h3 className="font-semibold text-lg mb-2">Deterministic Extraction</h3>
            <p className="text-muted text-sm">Custom PP-OCRv4 models coupled with dynamic thresholding to isolate prescription blocks from noisy handwriting.</p>
          </div>

          <div className="glass-panel" style={{ padding: '2rem' }}>
            <Database size={24} className="text-info mb-4" />
            <h3 className="font-semibold text-lg mb-2">Knowledge Base Validation</h3>
            <p className="text-muted text-sm">Every extracted string is fuzzy-matched against a strict 1,354-medicine formulary using RapidFuzz WRatio logic.</p>
          </div>

          <div className="glass-panel" style={{ padding: '2rem' }}>
            <ShieldCheck size={24} className="text-safe mb-4" />
            <h3 className="font-semibold text-lg mb-2">Human-in-the-Loop</h3>
            <p className="text-muted text-sm">If Confidence Fusion falls below 85%, the system immediately escalates the record to a pharmacist for clinical review.</p>
          </div>
        </motion.div>

      </main>
    </div>
  );
}
