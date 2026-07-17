import React, { useState } from 'react';
import PropTypes from 'prop-types';
import { motion, AnimatePresence } from 'framer-motion';
import { ImageOff } from 'lucide-react';
import GlassCard from '../shared/GlassCard';
import StatusBadge, { BadgeVariant } from '../shared/StatusBadge';
import { EmptyState } from '../shared/StateIndicators';
import { AppState } from '../../constants/AppStates';

export default function PrescriptionHeatmap({ imageSrc, result, selectedMedIdx, appState }) {
  const [imgSize, setImgSize] = useState({ w: 1, h: 1 });

  if (!imageSrc) {
    return (
      <EmptyState 
        icon={ImageOff} 
        title="No Prescription Uploaded" 
        description="Upload a handwritten prescription scan to initialize the CV extraction pipeline." 
      />
    );
  }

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
    <GlassCard className="p-4 flex flex-col items-center relative overflow-hidden">
      
      <div className="w-full flex justify-between items-center mb-4">
        <h3 className="font-semibold text-lg flex items-center gap-2">
          Prescription Heatmap
        </h3>
        {result && (
          <StatusBadge variant={BadgeVariant.INFO}>
            CV Normalization Applied
          </StatusBadge>
        )}
      </div>

      <div className="relative w-full rounded-sm overflow-hidden bg-black">
        <img 
          src={imageSrc} 
          alt="Prescription Scan" 
          className={`w-full block transition-opacity duration-300 ${result ? 'opacity-80' : 'opacity-100'}`}
          onLoad={handleImageLoad}
        />

        <AnimatePresence>
          {result && appState === AppState.RESULT && result.data?.medicines?.map((med, idx) => {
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
    </GlassCard>
  );
}

PrescriptionHeatmap.propTypes = {
  imageSrc: PropTypes.string,
  result: PropTypes.shape({
    data: PropTypes.shape({
      medicines: PropTypes.array
    })
  }),
  selectedMedIdx: PropTypes.number,
  appState: PropTypes.string,
};
