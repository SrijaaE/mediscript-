import React, { useState } from 'react';
import PropTypes from 'prop-types';
import { Database } from 'lucide-react';
import MedicineCard from './MedicineCard';
import SectionHeader from '../shared/SectionHeader';
import { EmptyState } from '../shared/StateIndicators';

export default function DigitalPrescription({ result, selectedMedIdx, onMedSelect, onVerify }) {
  const [expandedIdx, setExpandedIdx] = useState(null);

  if (!result || !result.data || !result.data.medicines || result.data.medicines.length === 0) {
    return (
      <div className="flex flex-col mt-4">
        <SectionHeader title="Digital Prescription" />
        <EmptyState 
          icon={Database}
          title="No Medications Extracted"
          description="The OCR pipeline could not identify any valid medications in this prescription."
        />
      </div>
    );
  }

  return (
    <div className="flex flex-col mt-4">
      
      <div className="flex justify-between items-end mb-4 border-b border-panel-border pb-4">
        <h3 className="font-bold text-lg text-main">Digital Prescription</h3>
        <span className="text-xs text-muted font-mono">Patient: {result.patient_name || 'UNKNOWN'}</span>
      </div>

      <div className="flex flex-col gap-4">
        {result.data.medicines.map((med, idx) => (
          <MedicineCard 
            key={idx} 
            med={med} 
            index={idx}
            isSelected={selectedMedIdx === idx}
            onClick={() => onMedSelect(idx === selectedMedIdx ? null : idx)}
            isExpanded={expandedIdx === idx}
            onToggleExpand={() => setExpandedIdx(expandedIdx === idx ? null : idx)}
            onVerify={() => onVerify && onVerify(idx)}
          />
        ))}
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
