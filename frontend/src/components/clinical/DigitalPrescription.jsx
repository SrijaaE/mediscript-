import React, { useState } from 'react';
import PropTypes from 'prop-types';
import { Pill, CheckCircle2, AlertCircle, Filter } from 'lucide-react';
import MedicineCard from './MedicineCard';
import SectionHeader from '../shared/SectionHeader';
import { EmptyState } from '../shared/StateIndicators';

export default function DigitalPrescription({ result, selectedMedIdx, onMedSelect, onVerify }) {
  const [expandedIdx, setExpandedIdx] = useState(null);
  const [filterMode, setFilterMode] = useState('ALL'); // 'ALL' | 'NEEDS_REVIEW'

  if (!result || !result.data || !result.data.medicines || result.data.medicines.length === 0) {
    return (
      <div className="flex flex-col">
        <SectionHeader title="Medication Review Queue" />
        <EmptyState 
          icon={Pill}
          title="No Medications Extracted"
          description="The OCR pipeline could not identify any valid medications in this prescription."
        />
      </div>
    );
  }

  const medicines = result.data.medicines;
  const verifiedCount = medicines.filter(m => !m.requires_manual_review && m.status === 'SAFE').length;
  const reviewCount = medicines.length - verifiedCount;

  const filteredMedicines = filterMode === 'NEEDS_REVIEW' 
    ? medicines.map((m, originalIdx) => ({ m, originalIdx })).filter(({ m }) => m.requires_manual_review || m.status !== 'SAFE')
    : medicines.map((m, originalIdx) => ({ m, originalIdx }));

  return (
    <div className="flex flex-col">
      {/* Primary Section Header */}
      <div className="flex items-center justify-between border-b border-slate-200 pb-2.5 mb-3">
        <div className="flex items-center gap-2.5">
          <h3 className="font-bold text-sm text-slate-900 uppercase tracking-wider flex items-center gap-1.5">
            <Pill size={16} className="text-[var(--primary)]" />
            <span>Medication Review Queue ({medicines.length})</span>
          </h3>
          <span className="text-xs px-2 py-0.5 rounded bg-slate-100 text-slate-600 font-mono">
            {verifiedCount}/{medicines.length} Verified
          </span>
        </div>

        {/* Filter Pill */}
        <div className="flex items-center gap-1 bg-slate-100 p-0.5 rounded border border-slate-200 text-xs">
          <button 
            onClick={() => setFilterMode('ALL')}
            className={`px-2 py-0.5 rounded font-medium transition-colors ${
              filterMode === 'ALL' 
                ? 'bg-white text-slate-900 shadow-xs font-semibold' 
                : 'text-slate-500 hover:text-slate-800'
            }`}
          >
            All ({medicines.length})
          </button>
          <button 
            onClick={() => setFilterMode('NEEDS_REVIEW')}
            className={`px-2 py-0.5 rounded font-medium transition-colors ${
              filterMode === 'NEEDS_REVIEW' 
                ? 'bg-white text-slate-900 shadow-xs font-semibold' 
                : 'text-slate-500 hover:text-slate-800'
            }`}
          >
            Needs Review ({reviewCount})
          </button>
        </div>
      </div>

      {/* Medication Cards List */}
      <div className="flex flex-col">
        {filteredMedicines.map(({ m: med, originalIdx }) => (
          <MedicineCard 
            key={originalIdx} 
            med={med} 
            index={originalIdx}
            isSelected={selectedMedIdx === originalIdx}
            onClick={() => onMedSelect(originalIdx === selectedMedIdx ? null : originalIdx)}
            isExpanded={expandedIdx === originalIdx}
            onToggleExpand={() => setExpandedIdx(expandedIdx === originalIdx ? null : originalIdx)}
            onVerify={() => onVerify && onVerify(originalIdx)}
          />
        ))}

        {filteredMedicines.length === 0 && (
          <div className="p-6 text-center text-xs text-slate-500 bg-slate-50 rounded border border-dashed border-slate-200">
            All medications have been verified!
          </div>
        )}
      </div>
    </div>
  );
}

DigitalPrescription.propTypes = {
  result: PropTypes.shape({
    patient_name: PropTypes.string,
    data: PropTypes.shape({
      medicines: PropTypes.array
    })
  }),
  selectedMedIdx: PropTypes.number,
  onMedSelect: PropTypes.func.isRequired,
  onVerify: PropTypes.func.isRequired,
};
