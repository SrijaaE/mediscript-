import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

export default function PrescriptionHeatmap({ imageSrc, result, selectedMedIdx, appState }) {
  const [imgSize, setImgSize] = useState({ w: 1, h: 1 });

  const handleImageLoad = (e) => {
    setImgSize({ w: e.target.naturalWidth, h: e.target.naturalHeight });
  };

  const getConfColor = (conf) => {
    if (conf >= 0.85) return 'var(--safe)';
    if (conf >= 0.60) return 'var(--review)';
    return 'var(--critical)';
  };
  
  const getGlow = (conf) => {
    if (conf >= 0.85) return 'var(--safe-glow)';
    if (conf >= 0.60) return 'var(--review-glow)';
    return 'var(--critical-glow)';
  };

  return (
    <div className="glass-panel" style={{ padding: '1rem', position: 'relative', overflow: 'hidden', display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
      <div style={{ width: '100%', display: 'flex', justifyContent: 'space-between', marginBottom: '1rem' }}>
        <h3 className="font-semibold text-lg flex items-center gap-2">
          Prescription Heatmap
        </h3>
        {result && <span className="badge badge-info">CV Normalization Applied</span>}
      </div>

      <div style={{ position: 'relative', width: '100%', borderRadius: 'var(--radius-sm)', overflow: 'hidden', background: '#000' }}>
        <img 
          src={imageSrc} 
          alt="Prescription Scan" 
          style={{ width: '100%', display: 'block', opacity: result ? 0.8 : 1 }}
          onLoad={handleImageLoad}
        />

        <AnimatePresence>
          {result && appState === 'RESULT' && result.data.medicines.map((med, idx) => {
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
            
            const color = getConfColor(med.final_confidence);
            const glow = getGlow(med.final_confidence);
            const isSelected = selectedMedIdx === idx;
            
            return (
              <motion.div 
                key={idx}
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: isSelected ? 1 : 0.6, scale: 1 }}
                exit={{ opacity: 0 }}
                transition={{ duration: 0.2 }}
                style={{
                  position: 'absolute',
                  left: `${left}%`, top: `${top}%`, width: `${width}%`, height: `${height}%`,
                  border: `2px solid ${color}`,
                  background: isSelected ? glow : 'transparent',
                  boxShadow: isSelected ? `0 0 15px ${glow}` : 'none',
                  pointerEvents: 'none',
                  zIndex: isSelected ? 10 : 1,
                  borderRadius: '4px'
                }}
              />
            );
          })}
        </AnimatePresence>
      </div>
    </div>
  );
}
