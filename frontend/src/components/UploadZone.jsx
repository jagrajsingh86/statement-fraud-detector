import { useDropzone } from 'react-dropzone'
import { useState } from 'react'

export default function UploadZone({ onSubmit, disabled }) {
  const [meta, setMeta] = useState({ student_name: '', student_id: '', claimed_bank: '', claimed_country: '' })
  const [file, setFile] = useState(null)

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    accept: { 'application/pdf': ['.pdf'] },
    maxFiles: 1,
    maxSize: 20 * 1024 * 1024,
    onDrop: (accepted) => accepted[0] && setFile(accepted[0]),
    disabled,
  })

  const submit = (e) => {
    e.preventDefault()
    if (!file) return
    onSubmit(file, meta)
  }

  return (
    <form onSubmit={submit} className="space-y-4">
      <div className="grid grid-cols-2 gap-3">
        <Field label="Student name" value={meta.student_name}
               onChange={(v) => setMeta({ ...meta, student_name: v })} />
        <Field label="Student ID" value={meta.student_id}
               onChange={(v) => setMeta({ ...meta, student_id: v })} />
        <Field label="Claimed bank (optional)" value={meta.claimed_bank}
               onChange={(v) => setMeta({ ...meta, claimed_bank: v })} />
        <Field label="Claimed country (ISO-2, optional)" value={meta.claimed_country}
               onChange={(v) => setMeta({ ...meta, claimed_country: v.toUpperCase() })} maxLength={2} />
      </div>
      <div {...getRootProps()}
           className={`border-2 border-dashed rounded-lg p-12 text-center cursor-pointer transition
                       ${isDragActive ? 'border-navy bg-blue-50' : 'border-slate-300 bg-white'}
                       ${disabled ? 'opacity-50 pointer-events-none' : ''}`}>
        <input {...getInputProps()} />
        {file ? (
          <div>
            <div className="font-medium text-navy">{file.name}</div>
            <div className="text-xs text-slate-500 mt-1">{(file.size / 1024 / 1024).toFixed(2)} MB</div>
          </div>
        ) : (
          <div>
            <div className="text-slate-600">Drop PDF here or click to upload</div>
            <div className="text-xs text-slate-400 mt-1">PDF only · max 20MB</div>
          </div>
        )}
      </div>
      <button type="submit" disabled={!file || disabled}
              className="w-full py-3 rounded-md bg-navy text-white font-medium hover:bg-navy-light disabled:opacity-50">
        {disabled ? 'Analysing…' : 'Analyse statement'}
      </button>
    </form>
  )
}

function Field({ label, value, onChange, ...rest }) {
  return (
    <label className="block">
      <span className="text-xs uppercase tracking-wider text-slate-500">{label}</span>
      <input value={value} onChange={(e) => onChange(e.target.value)}
             className="mt-1 w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:border-navy"
             {...rest} />
    </label>
  )
}
