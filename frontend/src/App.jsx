import { useState } from 'react'
import './App.css'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const initialControls = {
  resizePreset: '256',
  normalization: 'minus_one_to_one',
  interpolation: 'bilinear',
  applySigmoid: true,
  threshold: 0.5,
}

const resizePresets = [
  { label: '256 x 256', value: '256' },
  { label: '512 x 512', value: '512' },
  { label: '1024 x 1024', value: '1024' },
  { label: '2048 x 2048', value: '2048' },
]

function App() {
  const [sourceImage, setSourceImage] = useState(null)
  const [controls, setControls] = useState(initialControls)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)

  const onControlChange = (event) => {
    const { name, value, type, checked } = event.target
    const nextValue = type === 'checkbox' ? checked : value
    setControls((prev) => ({ ...prev, [name]: nextValue }))
  }

  const runInference = async (event) => {
    event.preventDefault()
    setError('')

    if (!sourceImage) {
      setError('Please upload a source image.')
      return
    }

    const formData = new FormData()
    formData.append('source_image', sourceImage)
    formData.append('resize_width', controls.resizePreset)
    formData.append('resize_height', controls.resizePreset)
    formData.append('normalization', controls.normalization)
    formData.append('interpolation', controls.interpolation)

    setLoading(true)
    setResult(null)

    try {
      const response = await fetch(`${API_BASE}/predict`, {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        const payload = await response.json().catch(() => ({ detail: 'Unknown API error' }))
        throw new Error(payload.detail || 'Inference request failed')
      }

      const payload = await response.json()
      setResult(payload)
    } catch (requestError) {
      setError(requestError.message || 'Failed to call backend API')
    } finally {
      setLoading(false)
    }
  }

  const summary = result?.summary
  const generatedImageUrl = result?.generated_image_base64
    ? `data:image/png;base64,${result.generated_image_base64}`
    : null

  return (
    <main className="app-shell">
      <header className="hero-header">
        <p className="eyebrow">Surgical Scene Inpainting</p>
        <h1>Surgical Generator Playground</h1>
        <p>
          Upload a source image, tune preprocessing, and generate the model output in real time.
        </p>
      </header>

      <form className="panel" onSubmit={runInference}>
        <section className="upload-grid">
          <label className="upload-card">
            <span>Source Image</span>
            <input
              type="file"
              accept="image/*"
              onChange={(event) => setSourceImage(event.target.files?.[0] || null)}
            />
            <small>{sourceImage ? sourceImage.name : 'No file selected'}</small>
          </label>
        </section>

        <section className="controls-grid">
          <label>
            <span>Resize Size</span>
            <select name="resizePreset" value={controls.resizePreset} onChange={onControlChange}>
              {resizePresets.map((preset) => (
                <option key={preset.value} value={preset.value}>
                  {preset.label}
                </option>
              ))}
            </select>
          </label>

          <label>
            <span>Normalization</span>
            <select
              name="normalization"
              value={controls.normalization}
              onChange={onControlChange}
            >
              <option value="minus_one_to_one">[-1, 1] (Notebook Default)</option>
              <option value="zero_to_one">[0, 1]</option>
              <option value="none">No Normalization</option>
            </select>
          </label>

          <label>
            <span>Interpolation</span>
            <select
              name="interpolation"
              value={controls.interpolation}
              onChange={onControlChange}
            >
              <option value="bilinear">Bilinear</option>
              <option value="bicubic">Bicubic</option>
              <option value="nearest">Nearest</option>
              <option value="lanczos">Lanczos</option>
            </select>
          </label>

        </section>

        <div className="action-row">
          <button type="submit" disabled={loading}>
            {loading ? 'Running...' : 'Run Generator'}
          </button>
          <p className="api-hint">API: {API_BASE}</p>
        </div>

        {error ? <p className="error-box">{error}</p> : null}
      </form>

      <section className="panel result-panel">
        <h2>Generator Output</h2>
        {!summary ? (
          <p className="empty-state">Run inference to view generated output and summary metrics.</p>
        ) : (
          <>
            <div className="metric-grid">
              <article>
                <h3>Pixel Mean</h3>
                <strong>{summary.pixel_mean.toFixed(2)}</strong>
              </article>
              <article>
                <h3>Std Dev</h3>
                <strong>{summary.pixel_std.toFixed(2)}</strong>
              </article>
              <article>
                <h3>Min/Max</h3>
                <strong>
                  {summary.pixel_min} / {summary.pixel_max}
                </strong>
              </article>
            </div>

            {generatedImageUrl ? (
              <img className="generated-preview" src={generatedImageUrl} alt="Generated output" />
            ) : null}

            <p className="map-caption">
              Output shape: {summary.output_shape[0]}x{summary.output_shape[1]}x
              {summary.output_shape[2]}
            </p>
          </>
        )}
      </section>
    </main>
  )
}

export default App
