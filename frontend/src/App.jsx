import { useState } from 'react'
import axios from 'axios'

export default function App() {
  const [file, setFile] = useState(null)
  const [jd, setJd] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setResult(null)
    if (!file || !jd.trim()) return setError('Please upload a PDF resume and paste a job description.')

    const formData = new FormData()
    formData.append('resume', file)
    formData.append('job_description', jd)

    try {
      setLoading(true)
      const { data } = await axios.post('http://127.0.0.1:8000/api/analyze/', formData)
      setResult(data)
    } catch (err) {
      setError(err.response?.data?.error || 'Server error. Is the Django backend running?')
    } finally {
      setLoading(false)
    }
  }

  const scoreColor = result ? (result.match_score >= 70 ? '#16a34a' : result.match_score >= 40 ? '#d97706' : '#dc2626') : '#000'

  return (
    <div className="container">
      <h1>AI Resume Analyzer</h1>
      <p className="sub">Upload your resume and a job description to see your match score and missing skills.</p>

      <form className="card" onSubmit={handleSubmit}>
        <label>Resume (PDF)</label>
        <input type="file" accept=".pdf" onChange={(e) => setFile(e.target.files[0])} />
        <label>Job description</label>
        <textarea rows="8" placeholder="Paste the job description here..." value={jd} onChange={(e) => setJd(e.target.value)} />
        <button type="submit" disabled={loading}>{loading ? 'Analyzing...' : 'Analyze'}</button>
        {error && <p className="error">{error}</p>}
      </form>

      {result && (
        <div className="card">
          <div className="score" style={{ color: scoreColor }}>{result.match_score}%</div>
          <p className="center">Overall match &middot; Skills {result.skill_match_percent}% &middot; Text similarity {result.text_similarity_percent}%</p>

          <h3>Matched skills</h3>
          <div className="tags">
            {result.matched_skills.length ? result.matched_skills.map((s) => <span key={s} className="tag green">{s}</span>) : <em>None</em>}
          </div>

          <h3>Missing skills</h3>
          <div className="tags">
            {result.missing_skills.length ? result.missing_skills.map((s) => <span key={s} className="tag red">{s}</span>) : <em>None - great!</em>}
          </div>

          <h3>Suggestions</h3>
          <p className="suggest">{result.suggestions}</p>
        </div>
      )}
    </div>
  )
}
