"use client";

import { useState, useRef } from "react";
import { motion } from "framer-motion";
import { ShieldCheck, FileText, Activity, AlertTriangle, CheckCircle, FileSignature, UploadCloud, X } from "lucide-react";

export default function Home() {
  const [contractText, setContractText] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<any>(null);
  const [error, setError] = useState("");
  
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      if (file.type === "application/pdf") {
        setSelectedFile(file);
        setContractText(""); // Clear text if they upload a file
        setError("");
      } else {
        setError("Please upload a valid PDF file.");
      }
    }
  };

  const clearFile = () => {
    setSelectedFile(null);
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  const handleAudit = async () => {
    if (!contractText.trim() && !selectedFile) {
      setError("Please paste a contract or upload a PDF to audit.");
      return;
    }

    setLoading(true);
    setError("");
    setResults(null);

    try {
      let body: any;
      let headers: HeadersInit = {};

      // If we have a file, send it as FormData
      if (selectedFile) {
        const formData = new FormData();
        formData.append("file", selectedFile);
        body = formData;
        // Do NOT set Content-Type for FormData; the browser handles the boundary automatically
      } else {
        // Otherwise, send the pasted text as JSON
        headers = { "Content-Type": "application/json" };
        body = JSON.stringify({ contract_text: contractText });
      }

      const response = await fetch("http://127.0.0.1:5000/api/audit", {
        method: "POST",
        headers,
        body,
      });

      const data = await response.json();

      if (!response.ok) throw new Error(data.error || "Failed to process contract");
      
      setResults(data);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="h-screen bg-[#0a0f1c] text-slate-300 font-sans flex flex-col overflow-hidden">
      
      {/* Header */}
      <header className="flex items-center space-x-3 border-b border-slate-800 px-6 py-4 bg-[#0d1424]">
        <ShieldCheck className="w-6 h-6 text-emerald-500" />
        <div>
          <h1 className="text-lg font-bold text-white leading-tight">AI Enterprise Contract Auditor</h1>
          <p className="text-xs text-slate-400">Powered by 6-Agent LangGraph Architecture</p>
        </div>
      </header>

      {/* Main Workspace */}
      <main className="flex-1 grid grid-cols-1 lg:grid-cols-2 gap-6 p-6 min-h-0">
        
        {/* Left Column: Input Area */}
        <div className="flex flex-col h-full space-y-4">
          
          {/* File Upload Zone */}
          <div className="border-2 border-dashed border-slate-700 rounded-lg bg-slate-900/50 p-6 flex flex-col items-center justify-center text-center transition-colors hover:border-blue-500/50">
            <input 
              type="file" 
              accept=".pdf" 
              className="hidden" 
              ref={fileInputRef} 
              onChange={handleFileChange}
            />
            
            {selectedFile ? (
              <div className="flex flex-col items-center space-y-2">
                <FileSignature className="w-8 h-8 text-blue-400" />
                <span className="text-sm font-medium text-slate-200">{selectedFile.name}</span>
                <button onClick={clearFile} className="text-xs text-red-400 hover:text-red-300 flex items-center gap-1">
                  <X className="w-3 h-3" /> Remove File
                </button>
              </div>
            ) : (
              <>
                <UploadCloud className="w-8 h-8 text-slate-500 mb-2" />
                <p className="text-sm text-slate-300 mb-1">Upload a PDF contract</p>
                <button 
                  onClick={() => fileInputRef.current?.click()} 
                  className="px-4 py-1.5 bg-slate-800 hover:bg-slate-700 text-xs font-medium rounded transition-colors text-slate-200 border border-slate-600"
                >
                  Browse Files
                </button>
              </>
            )}
          </div>

          <div className="flex items-center gap-4 text-xs text-slate-500">
            <div className="flex-1 border-t border-slate-800"></div>
            <span>OR PASTE TEXT</span>
            <div className="flex-1 border-t border-slate-800"></div>
          </div>
          
          {/* Text Area */}
          <textarea
            disabled={!!selectedFile}
            className="flex-1 w-full p-4 bg-slate-900/50 border border-slate-700 rounded-lg focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none resize-none text-sm text-slate-300 leading-relaxed disabled:opacity-50 disabled:cursor-not-allowed"
            placeholder="Paste vendor agreement here..."
            value={contractText}
            onChange={(e) => setContractText(e.target.value)}
          />
          
          <button
            onClick={handleAudit}
            disabled={loading}
            className="w-full py-2.5 bg-blue-600 hover:bg-blue-700 disabled:bg-slate-800 disabled:text-slate-500 disabled:cursor-not-allowed text-white text-sm font-medium rounded-lg transition-colors flex justify-center items-center gap-2"
          >
            {loading ? (
              <>
                <Activity className="w-4 h-4 animate-spin" />
                Running Multi-Agent Audit...
              </>
            ) : (
              <>
                <ShieldCheck className="w-4 h-4" />
                Run AI Audit
              </>
            )}
          </button>
          {error && <p className="text-red-400 text-xs text-center">{error}</p>}
        </div>

        {/* Right Column: Results Area (Unchanged logic, just maintaining the sleek UI) */}
        <div className="bg-slate-900/50 border border-slate-800 rounded-lg p-5 h-full overflow-y-auto flex flex-col">
          {!results && !loading && (
            <div className="flex-1 flex flex-col items-center justify-center text-slate-500 space-y-3">
              <ShieldCheck className="w-10 h-10 opacity-20" />
              <p className="text-sm">Upload a document to begin the audit.</p>
            </div>
          )}

          {loading && (
            <div className="flex-1 flex flex-col items-center justify-center space-y-4">
              <motion.div animate={{ scale: [1, 1.1, 1], opacity: [0.5, 1, 0.5] }} transition={{ repeat: Infinity, duration: 2 }}>
                <ShieldCheck className="w-12 h-12 text-blue-500 opacity-50" />
              </motion.div>
              <div className="text-center space-y-1">
                <p className="text-blue-400 text-sm font-medium animate-pulse">Reading document & checking policies...</p>
                <p className="text-slate-500 text-xs">Agents are debating compliance risks.</p>
              </div>
            </div>
          )}

          {results && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6 text-sm">
              <div className="flex items-center justify-between bg-[#0a0f1c] p-3 rounded border border-slate-800">
                <span className="font-medium text-slate-300">Final Approval Status</span>
                <span className={`px-3 py-1 rounded text-xs font-bold flex items-center gap-1.5 ${
                  results.approval_status === "APPROVED" ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20" : "bg-red-500/10 text-red-400 border border-red-500/20"
                }`}>
                  <CheckCircle className="w-3.5 h-3.5" /> {results.approval_status}
                </span>
              </div>

              <div className="space-y-2">
                <h3 className="font-semibold flex items-center gap-2 text-red-400">
                  <AlertTriangle className="w-4 h-4" /> Identified Risks
                </h3>
                <div className="bg-[#0a0f1c] p-4 rounded border border-red-900/20 text-slate-300 whitespace-pre-wrap leading-relaxed">
                  {results.risk_assessment}
                </div>
              </div>

              <div className="space-y-2">
                <h3 className="font-semibold flex items-center gap-2 text-emerald-400">
                  <FileSignature className="w-4 h-4" /> AI Drafted Solutions
                </h3>
                <div className="bg-[#0a0f1c] p-4 rounded border border-emerald-900/20 text-slate-300 whitespace-pre-wrap leading-relaxed">
                  {results.remediated_clauses}
                </div>
              </div>
            </motion.div>
          )}
        </div>
      </main>
    </div>
  );
}