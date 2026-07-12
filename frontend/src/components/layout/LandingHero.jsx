import React from 'react';
import { motion } from 'framer-motion';
import { FileText, ShieldCheck, Activity, BrainCircuit } from 'lucide-react';

export default function LandingHero({ onStartUpload, onStartDemo }) {
  return (
    <div className="landing-container" style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: '2rem' }}>
      
      <motion.div 
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        style={{ textAlign: 'center', maxWidth: '800px' }}
      >
        <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.5rem', background: 'rgba(59, 130, 246, 0.1)', border: '1px solid var(--primary)', borderRadius: '999px', padding: '0.5rem 1rem', marginBottom: '2rem' }}>
          <BrainCircuit size={18} className="text-primary" />
          <span className="text-primary font-semibold text-sm">Powered by PaddleOCR & RapidFuzz</span>
        </div>

        <h1 style={{ fontSize: '3.5rem', fontWeight: 800, marginBottom: '1rem', lineHeight: 1.2 }}>
          Clinical-Grade <span style={{ color: 'var(--primary)' }}>Prescription Digitization</span> via Explainable AI
        </h1>
        
        <p className="text-muted text-lg" style={{ marginBottom: '3rem', maxWidth: '600px', margin: '0 auto 3rem auto' }}>
          A zero-hallucination platform designed to digitize handwritten medical prescriptions with absolute clinical safety and transparency.
        </p>
      </motion.div>

      <motion.div 
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.2 }}
        style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap', justifyContent: 'center', marginBottom: '4rem' }}
      >
        <button className="btn-primary" onClick={onStartUpload} style={{ fontSize: '1.1rem', padding: '1rem 2rem' }}>
          <FileText size={20} />
          Upload Prescription
        </button>
        <button className="btn-outline" onClick={onStartDemo} style={{ fontSize: '1.1rem', padding: '1rem 2rem' }}>
          <Activity size={20} />
          1-Click Demo Mode
        </button>
      </motion.div>

      <motion.div 
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 0.5, delay: 0.4 }}
        style={{ display: 'flex', gap: '2rem', flexWrap: 'wrap', justifyContent: 'center' }}
      >
        <div className="glass-panel" style={{ padding: '1.5rem', width: '250px', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
          <ShieldCheck size={28} className="text-safe" />
          <h3 className="font-semibold text-lg">Zero Hallucinations</h3>
          <p className="text-muted text-sm">Deterministic fuzzy matching prevents unsafe AI predictions.</p>
        </div>
        <div className="glass-panel" style={{ padding: '1.5rem', width: '250px', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
          <BrainCircuit size={28} className="text-primary" />
          <h3 className="font-semibold text-lg">Explainable Logic</h3>
          <p className="text-muted text-sm">Every OCR bounding box and candidate match is completely transparent.</p>
        </div>
        <div className="glass-panel" style={{ padding: '1.5rem', width: '250px', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
          <Activity size={28} className="text-review" />
          <h3 className="font-semibold text-lg">Human-in-the-Loop</h3>
          <p className="text-muted text-sm">Uncertain extractions are explicitly flagged for pharmacist review.</p>
        </div>
      </motion.div>
      
    </div>
  );
}
