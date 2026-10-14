import { describe, it, expect } from 'vitest';
import React from 'react';
import { renderToString } from 'react-dom/server';

import MedicineCard from '../components/clinical/MedicineCard';
import PrescriptionIntelligenceReport from '../components/clinical/PrescriptionIntelligenceReport';
import PDFPreviewPanel from '../components/export/PDFPreviewPanel';
import EvidenceChain from '../components/pipeline/EvidenceChain';

describe('Frontend Clinical Safety & Contract Compliance', () => {
  
  // 1. A REVIEW_REQUIRED medicine displays the correct warning
  it('displays Review Required badge and real backend review reasons for unverified medicine', () => {
    const med = {
      medicine_name: 'Amoxciln',
      validated_name: 'Amoxicillin',
      status: 'REVIEW_REQUIRED',
      strength: '500mg',
      requires_manual_review: true,
      review_reasons: [
        'Identity match confidence (78.2%) is below clinical review threshold (85%).',
        'DOSE UNVERIFIED: Reference limits unestablished in formulary.'
      ],
      final_confidence: 0.782
    };

    const html = renderToString(<MedicineCard med={med} index={0} />);
    
    expect(html).toContain('Review Required');
    expect(html).toContain('Clinical Safety Notice');
    expect(html).toContain('Identity match confidence (78.2%) is below clinical review threshold (85%).');
    expect(html).toContain('DOSE UNVERIFIED: Reference limits unestablished in formulary.');
  });

  // 2. CRITICAL dose validation displays critical alert
  it('displays Critical Alert badge and critical styling when status is CRITICAL', () => {
    const med = {
      medicine_name: 'Amoxicillin 5000mg',
      validated_name: 'Amoxicillin',
      status: 'CRITICAL',
      strength: '5000mg',
      requires_manual_review: true,
      review_reasons: [
        'CRITICAL DOSE ALERT: Prescribed dose (5000 mg) exceeds maximum established reference dose (2000 mg).'
      ],
      clinical_validation: {
        severity: 'CRITICAL',
        message: 'Prescribed dose exceeds maximum established ceiling.'
      },
      final_confidence: 0.99
    };

    const html = renderToString(<MedicineCard med={med} index={0} />);
    
    expect(html).toContain('Critical Alert');
    expect(html).toContain('CRITICAL DOSE ALERT');
    expect(html).not.toContain('Clinically Safe');
  });

  // 3. Missing confidence values are handled honestly
  it('displays NOT ASSESSED and never 0.0% when final_confidence is null or undefined', () => {
    const med = {
      medicine_name: 'TestDrug',
      validated_name: 'TestDrug',
      status: 'NOT_ASSESSED',
      strength: '10mg',
      requires_manual_review: true,
      final_confidence: null,
      confidence_metrics: null
    };

    const html = renderToString(<MedicineCard med={med} index={0} />);
    
    expect(html).toContain('NOT ASSESSED');
    expect(html).not.toContain('0.0%');
  });

  // 4. Real backend warnings appear in the clinical report
  it('displays real critical alerts, warnings, and honest dose/interaction status in clinical report', () => {
    const result = {
      data: {
        medicines: [
          {
            medicine_name: 'Amoxicillin 5000mg',
            validated_name: 'Amoxicillin',
            status: 'CRITICAL',
            strength: '5000mg',
            requires_manual_review: true,
            clinical_validation: {
              severity: 'CRITICAL',
              message: 'Dose exceeds 2000mg limit'
            }
          }
        ],
        clinical_decision_report: {
          overall_status: 'CRITICAL',
          critical_alerts: [
            {
              severity: 'CRITICAL',
              medicine: 'Amoxicillin',
              message: 'Dose exceeds safe limit of 2000mg.',
              action_required: 'Do NOT dispense. Consult prescriber.'
            }
          ],
          warnings: [
            {
              severity: 'WARNING',
              medicine: 'Amoxicillin',
              message: 'Unverified posology duration.',
              action_required: 'Review duration.'
            }
          ]
        }
      }
    };

    const html = renderToString(<PrescriptionIntelligenceReport result={result} />);
    
    expect(html).toContain('CRITICAL SAFETY HAZARD DETECTED');
    expect(html).toContain('CRITICAL OVERDOSE');
    expect(html).toContain('NOT ASSESSED'); // Interaction status
    expect(html).toContain('Dose exceeds safe limit of 2000mg.');
    expect(html).toContain('Do NOT dispense. Consult prescriber.');
    expect(html).toContain('Unverified posology duration.');
  });

  // 5. PDF never prints literal None as a medicine name
  it('never prints literal None as medicine name in PDF preview or MedicineCard', () => {
    const medNull = {
      medicine_name: null,
      validated_name: null,
      raw_ocr_text: null,
      status: 'NOT_ASSESSED'
    };

    const medStringNone = {
      medicine_name: 'None',
      validated_name: 'None',
      raw_ocr_text: 'Amox 500mg',
      status: 'REVIEW_REQUIRED'
    };

    const htmlNull = renderToString(<MedicineCard med={medNull} index={0} />);
    expect(htmlNull).toContain('Unidentified Medication');
    expect(htmlNull).not.toContain('>None<');

    const htmlString = renderToString(<MedicineCard med={medStringNone} index={0} />);
    expect(htmlString).toContain('Unidentified Medication');
    expect(htmlString).not.toContain('>None<');
  });

  // 6. Unreviewed prescriptions cannot be represented as verified exports
  it('PDF preview labels unverified records as draft and disables verified export', () => {
    const result = {
      patient_name: 'Jane Doe',
      doctor_name: 'Dr. Smith',
      data: {
        medicines: [
          {
            medicine_name: 'Amoxicillin',
            validated_name: 'Amoxicillin',
            status: 'REVIEW_REQUIRED',
            requires_manual_review: true,
            review_reasons: ['Pending review']
          }
        ]
      }
    };

    const html = renderToString(<PDFPreviewPanel result={result} onExport={() => {}} />);
    
    expect(html).toContain('Prescription contains unreviewed entries');
    expect(html).toContain('Export Transcription Draft');
    // Button styling or disabled attribute check
    expect(html).toContain('Export Clinician Verified PDF');
    expect(html).toContain('cursor:not-allowed');
  });

  // 7. Evidence chain does not default to Verified
  it('EvidenceChain displays accurate clinical decision status and not fake Verified', () => {
    const result = {
      data: {
        medicines: [
          {
            medicine_name: 'Amoxicillin 5000mg',
            validated_name: 'Amoxicillin',
            status: 'CRITICAL',
            requires_manual_review: true,
            clinical_validation: { severity: 'CRITICAL', message: 'Overdose hazard' }
          }
        ]
      }
    };

    const html = renderToString(<EvidenceChain result={result} isProcessing={false} />);
    expect(html).toContain('CRITICAL OVERDOSE');
    expect(html).not.toContain('Verified');
  });

});
