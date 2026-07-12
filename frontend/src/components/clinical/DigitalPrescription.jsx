import React, { useState } from 'react';
import MedicineCard from './MedicineCard';

export default function DigitalPrescription({ result, selectedMedIdx, onMedSelect, onVerify }) {
  const [expandedIdx, setExpandedIdx] = useState(null);

  if (!result || !result.data || !result.data.medicines) return null;

  return (
    <div style={{ display: 'flex', flexDirection: 'column' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
        <h3 className="font-semibold text-lg">Digital Prescription</h3>
        <span className="text-xs text-muted font-mono">Patient: {result.patient_name || 'UNKNOWN'}</span>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column' }}>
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
