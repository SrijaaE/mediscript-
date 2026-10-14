export const processPrescriptionRequest = async (targetFile) => {
  const formData = new FormData();
  formData.append("file", targetFile);
  
  const res = await fetch("http://localhost:8000/api/process-prescription", { 
    method: "POST", 
    body: formData 
  });
  
  return await res.json();
};

export const exportPDFRequest = async (payload) => {
  const res = await fetch("http://localhost:8000/api/export-pdf", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  
  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(errorData.detail || "Failed to export PDF");
  }
  
  const blob = await res.blob();
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  const isVerified = Boolean(payload.is_verified || payload.verified);
  a.download = isVerified ? "MediScript_Verified_Rx.pdf" : "MediScript_Transcription_Draft.pdf";
  document.body.appendChild(a);
  a.click();
  window.URL.revokeObjectURL(url);
};
