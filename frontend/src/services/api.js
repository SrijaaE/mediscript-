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
    throw new Error("Failed to export PDF");
  }
  
  const blob = await res.blob();
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = "MediScript_Verified_Rx.pdf";
  document.body.appendChild(a);
  a.click();
  window.URL.revokeObjectURL(url);
};
