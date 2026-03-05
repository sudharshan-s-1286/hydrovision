import { useState, useRef, useCallback, useEffect } from 'react';
import axios from 'axios';
import './index.css';

const API_URL = 'http://localhost:5000';

/* ============================================
   Header
   ============================================ */
function Header() {
  return (
    <header className="header">
      <span className="header__icon">🔬</span>
      <h1 className="header__title">HydroVision</h1>
      <p className="header__subtitle">AI-Based Microplastic Detection System</p>
    </header>
  );
}

/* ============================================
   Image Upload
   ============================================ */
function ImageUpload({ file, setFile, previewUrl, setPreviewUrl, result, overlayReady }) {
  const inputRef = useRef(null);
  const [dragOver, setDragOver] = useState(false);

  const handleFile = useCallback((f) => {
    if (f && f.type.startsWith('image/')) {
      setFile(f);
      setPreviewUrl(URL.createObjectURL(f));
    }
  }, [setFile, setPreviewUrl]);

  const onDrop = useCallback((e) => {
    e.preventDefault();
    setDragOver(false);
    const f = e.dataTransfer.files[0];
    handleFile(f);
  }, [handleFile]);

  const removeFile = () => {
    setFile(null);
    setPreviewUrl(null);
    if (inputRef.current) inputRef.current.value = '';
  };

  return (
    <div className="upload-card">
      <div
        className={`upload-zone ${dragOver ? 'drag-over' : ''}`}
        onClick={() => inputRef.current?.click()}
        onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onDrop={onDrop}
      >
        <span className="upload-zone__icon">📁</span>
        <p className="upload-zone__text">
          Drag & drop a microscope image here, or <span>browse files</span>
        </p>
        <input
          ref={inputRef}
          type="file"
          accept="image/*"
          onChange={(e) => handleFile(e.target.files[0])}
        />
      </div>

      {previewUrl && (
        <>
          <div className="preview-container" id="preview-container">
            <img src={previewUrl} alt="Water sample preview" />
            {overlayReady && result?.contours && (
              <ContourOverlay
                contours={result.contours}
                imageWidth={result.image_width}
                imageHeight={result.image_height}
              />
            )}
          </div>
          <div className="preview-filename">
            <span>📎 {file?.name}</span>
            <button onClick={removeFile}>✕ Remove</button>
          </div>
        </>
      )}
    </div>
  );
}

/* ============================================
   Contour Overlay – draws circles on detected particles
   ============================================ */
function ContourOverlay({ contours, imageWidth, imageHeight }) {
  const containerEl = document.getElementById('preview-container');
  if (!containerEl || !contours?.length) return null;

  const displayWidth = containerEl.clientWidth;
  const displayHeight = containerEl.clientHeight;
  const scaleX = displayWidth / imageWidth;
  const scaleY = displayHeight / imageHeight;

  return (
    <svg
      className="preview-overlay"
      width={displayWidth}
      height={displayHeight}
      viewBox={`0 0 ${displayWidth} ${displayHeight}`}
    >
      {contours.map((c, i) => (
        <circle
          key={i}
          cx={c.x * scaleX}
          cy={c.y * scaleY}
          r={Math.max(c.radius * Math.min(scaleX, scaleY), 4)}
          fill="rgba(6, 182, 212, 0.25)"
          stroke="#06b6d4"
          strokeWidth="2"
        />
      ))}
    </svg>
  );
}

/* ============================================
   Results Dashboard
   ============================================ */
function ResultsDashboard({ result }) {
  if (!result) return null;

  const contaminationClass =
    result.contamination_level === 'Low' ? 'low' :
      result.contamination_level === 'Moderate' ? 'moderate' : 'high';

  const safetyClass =
    result.water_safety === 'Safe' ? 'safe' :
      result.water_safety === 'Needs Testing' ? 'needs' : 'unsafe';

  const contaminationRange =
    result.contamination_level === 'Low' ? '0 – 10 particles' :
      result.contamination_level === 'Moderate' ? '11 – 25 particles' : '26+ particles';

  return (
    <div className="results">
      <h2 className="results__title">📊 Detection Results</h2>
      <div className="results__grid">
        <div className="result-card result-card--particles">
          <div className="result-card__label">Particles Detected</div>
          <div className="result-card__value result-card__value--particles">
            {result.particles_detected}
          </div>
          <div className="result-card__sub">Contours found</div>
        </div>

        <div className="result-card result-card--contamination">
          <div className="result-card__label">Contamination Level</div>
          <div className={`result-card__value result-card__value--${contaminationClass}`}>
            {result.contamination_level}
          </div>
          <div className="result-card__sub">{contaminationRange}</div>
        </div>

        <div className="result-card result-card--safety">
          <div className="result-card__label">Water Safety Status</div>
          <div className={`result-card__value result-card__value--${safetyClass}`}>
            {result.water_safety}
          </div>
          <div className="result-card__sub">
            {result.water_safety === 'Safe' && '✓ Meets safety standards'}
            {result.water_safety === 'Needs Testing' && '⚠ Further testing recommended'}
            {result.water_safety === 'Unsafe' && '✕ Exceeds contamination limits'}
          </div>
        </div>
      </div>
    </div>
  );
}

/* ============================================
   App
   ============================================ */
export default function App() {
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [overlayReady, setOverlayReady] = useState(false);

  // Re-render overlay after result and image are both ready
  useEffect(() => {
    if (result && previewUrl) {
      const timer = setTimeout(() => setOverlayReady(true), 100);
      return () => clearTimeout(timer);
    }
    setOverlayReady(false);
  }, [result, previewUrl]);

  const handleAnalyze = async () => {
    if (!file) return;
    setLoading(true);
    setResult(null);
    setError(null);
    setOverlayReady(false);

    try {
      const formData = new FormData();
      formData.append('image', file);

      const response = await axios.post(`${API_URL}/analyze`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });

      setResult(response.data);
    } catch (err) {
      setError(
        err.response?.data?.error ||
        'Could not connect to the backend. Make sure Flask is running on port 5000.'
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <Header />

      <main className="main-container">
        <ImageUpload
          file={file}
          setFile={setFile}
          previewUrl={previewUrl}
          setPreviewUrl={(url) => {
            setPreviewUrl(url);
            setResult(null);
            setError(null);
          }}
          result={result}
          overlayReady={overlayReady}
        />

        <button
          className="analyze-btn"
          disabled={!file || loading}
          onClick={handleAnalyze}
          id="analyze-button"
        >
          {loading ? '⏳ Processing…' : '🔬 Analyze Water Sample'}
        </button>

        {loading && (
          <div className="loading">
            <div className="loading__spinner" />
            <p className="loading__text">
              <span>Analyzing water sample…</span>
            </p>
          </div>
        )}

        {error && <div className="error-msg">⚠ {error}</div>}

        <ResultsDashboard result={result} />
      </main>

      <footer className="footer">
        HydroVision &copy; 2026 — AI Microplastic Detection System
      </footer>
    </>
  );
}
