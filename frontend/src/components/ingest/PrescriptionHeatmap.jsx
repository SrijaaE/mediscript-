import React, { useState, useRef } from 'react';
import PropTypes from 'prop-types';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  FileImage, 
  ZoomIn, 
  ZoomOut, 
  Maximize2, 
  Eye, 
  EyeOff, 
  Layers, 
  AlertOctagon, 
  AlertTriangle, 
  CheckCircle2, 
  HelpCircle,
  Loader2
} from 'lucide-react';
import GlassCard from '../shared/GlassCard';
import StatusBadge, { BadgeVariant } from '../shared/StatusBadge';
import { AppState } from '../../constants/AppStates';

export default function PrescriptionHeatmap({ 
  imageSrc, 
  result, 
  selectedMedIdx, 
  onMedSelect,
  appState 
}) {
  const [imgSize, setImgSize] = useState({ w: 0, h: 0 });
  const [zoom, setZoom] = useState(1.0);
  const [showOverlays, setShowOverlays] = useState(true);
  const [hoveredIdx, setHoveredIdx] = useState(null);
  const imageRef = useRef(null);

  const isProcessing = appState === AppState.PROCESSING;

  const handleImageLoad = (e) => {
    setImgSize({ w: e.target.naturalWidth, h: e.target.naturalHeight });
  };

  const handleZoomIn = () => setZoom(prev => Math.min(prev + 0.25, 2.5));
  const handleZoomOut = () => setZoom(prev => Math.max(prev - 0.25, 0.6));
  const handleResetZoom = () => setZoom(1.0);

  // Collect valid medicines with bounding boxes
  const medicines = result?.data?.medicines || [];
  const validBoundingBoxes = medicines.map((med, idx) => {
    const pts = (med.bounding_box && med.bounding_box.length >= 4)
      ? med.bounding_box
      : (med.ocr_metadata?.bounding_box && med.ocr_metadata.bounding_box.length >= 4)
        ? med.ocr_metadata.bounding_box
        : null;
    return { med, pts, idx };
  }).filter(item => item.pts !== null);

  const getRegionStyles = (med, isSelected, isHovered) => {
    const status = med.status || 'NOT_ASSESSED';
    const isCritical = status === 'CRITICAL' || med.clinical_validation?.severity === 'CRITICAL';
    const isReview = status === 'REVIEW_REQUIRED' || med.requires_manual_review;
    const isSafe = status === 'SAFE';

    if (isCritical) {
      return {
        borderColor: '#BE123C',
        backgroundColor: isSelected ? 'rgba(190, 18, 60, 0.2)' : isHovered ? 'rgba(190, 18, 60, 0.12)' : 'rgba(190, 18, 60, 0.05)',
        badgeBg: '#BE123C',
        badgeText: '#FFFFFF',
        textColor: '#BE123C',
        ringClass: isSelected ? 'ring-2 ring-rose-500' : ''
      };
    }
    if (isReview) {
      return {
        borderColor: '#B45309',
        backgroundColor: isSelected ? 'rgba(180, 83, 9, 0.18)' : isHovered ? 'rgba(180, 83, 9, 0.10)' : 'rgba(180, 83, 9, 0.04)',
        badgeBg: '#B45309',
        badgeText: '#FFFFFF',
        textColor: '#B45309',
        ringClass: isSelected ? 'ring-2 ring-amber-500' : ''
      };
    }
    if (isSafe) {
      return {
        borderColor: '#047857',
        backgroundColor: isSelected ? 'rgba(4, 120, 87, 0.18)' : isHovered ? 'rgba(4, 120, 87, 0.10)' : 'rgba(4, 120, 87, 0.04)',
        badgeBg: '#047857',
        badgeText: '#FFFFFF',
        textColor: '#047857',
        ringClass: isSelected ? 'ring-2 ring-emerald-500' : ''
      };
    }
    return {
      borderColor: '#64748B',
      backgroundColor: isSelected ? 'rgba(100, 116, 139, 0.16)' : isHovered ? 'rgba(100, 116, 139, 0.08)' : 'rgba(100, 116, 139, 0.03)',
      badgeBg: '#64748B',
      badgeText: '#FFFFFF',
      textColor: '#475569',
      ringClass: isSelected ? 'ring-2 ring-slate-400' : ''
    };
  };

  return (
    <GlassCard className="flex flex-col h-full overflow-hidden border border-slate-200 bg-white">
      {/* 1. Clinical Document Toolbar */}
      <div className="flex items-center justify-between px-4 py-2.5 bg-slate-50 border-b border-slate-200">
        <div className="flex items-center gap-2">
          <FileImage size={16} className="text-slate-600" />
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">Prescription Viewer</h3>
          {imgSize.w > 0 && (
            <span className="text-[0.6875rem] font-mono text-slate-400 bg-white px-1.5 py-0.5 rounded border border-slate-200">
              {imgSize.w} × {imgSize.h}px
            </span>
          )}
        </div>

        {/* View Controls */}
        <div className="flex items-center gap-1.5">
          {validBoundingBoxes.length > 0 && (
            <button
              onClick={() => setShowOverlays(!showOverlays)}
              className={`px-2 py-1 text-xs font-medium rounded flex items-center gap-1 border transition-colors ${
                showOverlays 
                  ? 'bg-slate-200 text-slate-800 border-slate-300' 
                  : 'bg-white text-slate-500 border-slate-200 hover:bg-slate-100'
              }`}
              title="Toggle OCR bounding box overlays"
            >
              {showOverlays ? <Eye size={13} /> : <EyeOff size={13} />}
              <span>Overlay ({validBoundingBoxes.length})</span>
            </button>
          )}

          <div className="flex items-center bg-white border border-slate-200 rounded">
            <button 
              onClick={handleZoomOut} 
              disabled={zoom <= 0.6 || !imageSrc}
              className="p-1 text-slate-600 hover:text-slate-900 hover:bg-slate-50 disabled:opacity-30 transition-colors"
              title="Zoom out"
            >
              <ZoomOut size={14} />
            </button>
            <span className="text-[0.6875rem] font-mono text-slate-600 px-1.5 select-none min-w-[38px] text-center">
              {Math.round(zoom * 100)}%
            </span>
            <button 
              onClick={handleZoomIn} 
              disabled={zoom >= 2.5 || !imageSrc}
              className="p-1 text-slate-600 hover:text-slate-900 hover:bg-slate-50 disabled:opacity-30 transition-colors"
              title="Zoom in"
            >
              <ZoomIn size={14} />
            </button>
            <button 
              onClick={handleResetZoom} 
              disabled={zoom === 1.0 || !imageSrc}
              className="p-1 text-slate-600 hover:text-slate-900 hover:bg-slate-50 border-l border-slate-100 disabled:opacity-30 transition-colors"
              title="Fit to view (100%)"
            >
              <Maximize2 size={13} />
            </button>
          </div>
        </div>
      </div>

      {/* 2. Document Stage Canvas */}
      <div 
        className="relative flex-1 overflow-auto bg-[#EEF2F6] flex items-center justify-center p-4 min-h-[380px] lg:min-h-[520px]"
        style={{
          backgroundImage: 'radial-gradient(#CBD5E1 0.75px, transparent 0.75px)',
          backgroundSize: '16px 16px'
        }}
      >
        {/* Empty State */}
        {!imageSrc && (
          <div className="flex flex-col items-center justify-center text-center p-8 max-w-sm">
            <div className="w-12 h-12 rounded-full bg-white border border-slate-200 flex items-center justify-center text-slate-400 mb-3 shadow-sm">
              <FileImage size={24} strokeWidth={1.5} />
            </div>
            <h4 className="text-sm font-bold text-slate-700 mb-1">No Document Loaded</h4>
            <p className="text-xs text-slate-500 leading-relaxed">
              Upload a prescription scan or launch the live demo to inspect detected bounding boxes and clinical posology.
            </p>
          </div>
        )}

        {/* Loading Overlay */}
        {isProcessing && (
          <div className="absolute inset-0 bg-white/80 backdrop-blur-[1px] z-30 flex flex-col items-center justify-center gap-3">
            <Loader2 size={32} className="animate-spin text-[var(--primary)]" />
            <div className="text-center">
              <p className="text-xs font-bold text-slate-800">Analyzing Document Geometry</p>
              <p className="text-[0.6875rem] text-slate-500">Detecting text regions and matching formulary...</p>
            </div>
          </div>
        )}

        {/* Active Document Canvas */}
        {imageSrc && (
          <div 
            className="relative transition-transform duration-150 origin-center shadow-md border border-slate-300 bg-white rounded-sm"
            style={{ 
              transform: `scale(${zoom})`,
              maxWidth: '100%'
            }}
          >
            <img 
              ref={imageRef}
              src={imageSrc} 
              alt="Handwritten Prescription" 
              className="block max-w-full max-h-[70vh] object-contain rounded-sm select-none"
              onLoad={handleImageLoad}
            />

            {/* Actual Bounding Boxes Overlay */}
            {showOverlays && imgSize.w > 0 && validBoundingBoxes.map(({ med, pts, idx }) => {
              const minX = Math.min(pts[0][0], pts[1][0], pts[2][0], pts[3][0]);
              const maxX = Math.max(pts[0][0], pts[1][0], pts[2][0], pts[3][0]);
              const minY = Math.min(pts[0][1], pts[1][1], pts[2][1], pts[3][1]);
              const maxY = Math.max(pts[0][1], pts[1][1], pts[2][1], pts[3][1]);

              const left = (minX / imgSize.w) * 100;
              const top = (minY / imgSize.h) * 100;
              const width = Math.max(((maxX - minX) / imgSize.w) * 100, 2);
              const height = Math.max(((maxY - minY) / imgSize.h) * 100, 2);

              const isSelected = selectedMedIdx === idx;
              const isHovered = hoveredIdx === idx;
              const style = getRegionStyles(med, isSelected, isHovered);

              const displayName = med.validated_name || med.medicine_name || med.raw_ocr_text || `Item ${idx+1}`;

              return (
                <div
                  key={idx}
                  onClick={() => onMedSelect && onMedSelect(isSelected ? null : idx)}
                  onMouseEnter={() => setHoveredIdx(idx)}
                  onMouseLeave={() => setHoveredIdx(null)}
                  style={{
                    position: 'absolute',
                    left: `${left}%`,
                    top: `${top}%`,
                    width: `${width}%`,
                    height: `${height}%`,
                    border: `1.75px solid ${style.borderColor}`,
                    backgroundColor: style.backgroundColor,
                    cursor: 'pointer',
                    zIndex: isSelected ? 20 : isHovered ? 15 : 5,
                    borderRadius: '2px',
                    transition: 'all 0.15s ease-out'
                  }}
                  className={`group ${style.ringClass}`}
                  title={`#${idx+1}: ${displayName} (${med.status || 'UNASSESSED'})`}
                >
                  {/* Region Identifier Badge */}
                  <span 
                    style={{
                      position: 'absolute',
                      top: '-9px',
                      left: '-1px',
                      backgroundColor: style.badgeBg,
                      color: style.badgeText,
                      fontSize: '0.625rem',
                      fontWeight: 700,
                      padding: '1px 4px',
                      borderRadius: '2px',
                      lineHeight: 1,
                      pointerEvents: 'none',
                      boxShadow: '0 1px 2px rgba(0,0,0,0.1)'
                    }}
                  >
                    #{idx + 1}
                  </span>

                  {/* Interactive Region Tooltip */}
                  {(isHovered || isSelected) && (
                    <div 
                      style={{
                        position: 'absolute',
                        bottom: '100%',
                        left: '50%',
                        transform: 'translateX(-50%) translateY(-6px)',
                        zIndex: 30,
                        pointerEvents: 'none',
                        minWidth: '160px',
                        maxWidth: '240px'
                      }}
                      className="bg-slate-900 text-white rounded p-2 text-xs shadow-lg flex flex-col gap-1 border border-slate-700"
                    >
                      <div className="flex items-center justify-between gap-2 border-b border-slate-700 pb-1">
                        <span className="font-bold text-white truncate">{displayName}</span>
                        <span className="text-[0.625rem] font-mono text-slate-300">#{idx+1}</span>
                      </div>
                      {med.raw_ocr_text && med.raw_ocr_text !== displayName && (
                        <p className="text-[0.6875rem] text-slate-400 font-mono italic truncate">
                          OCR: "{med.raw_ocr_text}"
                        </p>
                      )}
                      <div className="flex items-center justify-between text-[0.625rem] text-slate-300 pt-0.5">
                        <span>Status:</span>
                        <span className="font-semibold" style={{ color: style.borderColor }}>
                          {med.status || 'UNASSESSED'}
                        </span>
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* 3. Document Footer Legend */}
      <div className="px-4 py-2 bg-slate-50 border-t border-slate-200 flex items-center justify-between text-[0.6875rem] text-slate-500">
        <div className="flex items-center gap-3">
          <span className="font-semibold text-slate-600">Legend:</span>
          <span className="inline-flex items-center gap-1">
            <span className="w-2.5 h-2.5 rounded-sm bg-emerald-100 border border-emerald-600" />
            <span>Safe</span>
          </span>
          <span className="inline-flex items-center gap-1">
            <span className="w-2.5 h-2.5 rounded-sm bg-amber-100 border border-amber-600" />
            <span>Review Required</span>
          </span>
          <span className="inline-flex items-center gap-1">
            <span className="w-2.5 h-2.5 rounded-sm bg-rose-100 border border-rose-600" />
            <span>Critical Alert</span>
          </span>
        </div>
        <span className="hidden sm:inline text-slate-400">
          Click any region to inspect clinical decision
        </span>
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
  onMedSelect: PropTypes.func,
  appState: PropTypes.string,
};
