import { useState, useRef } from 'react';
import axios from 'axios';

function FileUpload({ onPdfProcessed, pdfInfo }) {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState(null);
  const [dragOver, setDragOver] = useState(false);
  const inputRef = useRef(null);

  const handleFile = (f) => {
    if (f && f.type === 'application/pdf') {
      setFile(f);
      setStatus(null);
    } else if (f) {
      setStatus({ type: 'error', text: 'Please select a PDF file.' });
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    const droppedFile = e.dataTransfer.files[0];
    handleFile(droppedFile);
  };

  const handleProcess = async () => {
    if (!file) return;
    setLoading(true);
    setStatus(null);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await axios.post('/api/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setStatus({ type: 'success', text: res.data.message });
      onPdfProcessed({ pages: res.data.pages, chunks: res.data.chunks });
    } catch (err) {
      const detail = err.response?.data?.detail || 'Failed to process PDF.';
      setStatus({ type: 'error', text: detail });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="upload-card">
      <h2>📁 Upload PDF</h2>

      <div
        className={`dropzone ${dragOver ? 'drag-over' : ''}`}
        onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
        onClick={() => inputRef.current?.click()}
      >
        <div className="dropzone-icon">📄</div>
        <p>
          Drag & drop a PDF here<br />
          or <span className="browse-text">browse files</span>
        </p>
        <input
          ref={inputRef}
          type="file"
          accept=".pdf"
          style={{ display: 'none' }}
          onChange={(e) => handleFile(e.target.files[0])}
        />
      </div>

      {file && (
        <div className="file-info">
          📎 {file.name}
        </div>
      )}

      <button
        className={`process-btn ${loading ? 'loading' : ''}`}
        onClick={handleProcess}
        disabled={!file || loading}
      >
        {loading ? '⏳ Processing...' : '🚀 Process PDF'}
      </button>

      {status && (
        <div className={`status-box ${status.type}`}>
          {status.type === 'success' ? '✅' : '❌'} {status.text}
        </div>
      )}

      {pdfInfo && (
        <div className="pdf-stats">
          <div className="stat-box">
            <div className="stat-num">{pdfInfo.pages}</div>
            <div className="stat-label">Pages</div>
          </div>
          <div className="stat-box">
            <div className="stat-num">{pdfInfo.chunks}</div>
            <div className="stat-label">Chunks</div>
          </div>
        </div>
      )}
    </div>
  );
}

export default FileUpload;
