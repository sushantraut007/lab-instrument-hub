import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { instrumentsApi } from '../services/api'
import { Plus, Search, Play, Square, Settings } from 'lucide-react'

const statusColors: Record<string, string> = {
  online: 'status-online',
  running: 'status-online',
  idle: 'status-online',
  offline: 'status-offline',
  error: 'status-error',
  maintenance: 'status-warning',
}

export default function Instruments() {
  const [search, setSearch] = useState('')
  const [showAddModal, setShowAddModal] = useState(false)
  const queryClient = useQueryClient()

  const { data, isLoading } = useQuery({
    queryKey: ['instruments', search],
    queryFn: () => instrumentsApi.list({ search }).then(r => r.data)
  })

  const startMutation = useMutation({
    mutationFn: (id: string) => instrumentsApi.start(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['instruments'] })
  })

  const stopMutation = useMutation({
    mutationFn: (id: string) => instrumentsApi.stop(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['instruments'] })
  })

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Instruments</h1>
          <p className="text-slate-400">{data?.total || 0} instruments registered</p>
        </div>
        <button 
          onClick={() => setShowAddModal(true)}
          className="btn btn-primary flex items-center gap-2"
        >
          <Plus className="h-5 w-5" />
          Add Instrument
        </button>
      </div>

      {/* Search */}
      <div className="relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-slate-400" />
        <input
          type="text"
          placeholder="Search instruments..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="input pl-10"
        />
      </div>

      {/* Stats */}
      <div className="grid grid-cols-3 gap-4">
        <div className="card text-center">
          <p className="text-3xl font-bold text-green-400">{data?.online_count || 0}</p>
          <p className="text-slate-400 text-sm">Online</p>
        </div>
        <div className="card text-center">
          <p className="text-3xl font-bold text-slate-400">{data?.offline_count || 0}</p>
          <p className="text-slate-400 text-sm">Offline</p>
        </div>
        <div className="card text-center">
          <p className="text-3xl font-bold text-red-400">{data?.error_count || 0}</p>
          <p className="text-slate-400 text-sm">Errors</p>
        </div>
      </div>

      {/* Instruments Grid */}
      {isLoading ? (
        <div className="text-center py-12 text-slate-400">Loading...</div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {data?.items?.map((instrument: Record<string, unknown>) => (
            <div key={instrument.id as string} className="card">
              <div className="flex items-start justify-between mb-4">
                <div>
                  <h3 className="text-lg font-semibold text-white">{instrument.name as string}</h3>
                  <p className="text-sm text-slate-400">{instrument.instrument_id as string}</p>
                </div>
                <span className={`px-2 py-1 rounded-full text-xs border ${statusColors[instrument.status as string] || 'status-offline'}`}>
                  {instrument.status as string}
                </span>
              </div>
              
              <div className="space-y-2 text-sm mb-4">
                <div className="flex justify-between">
                  <span className="text-slate-400">Type</span>
                  <span className="text-white">{(instrument.instrument_type as string)?.replace('_', ' ')}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Location</span>
                  <span className="text-white">{(instrument.location as string) || '-'}</span>
                </div>
                {(instrument.latest_reading as Record<string, unknown>) && (
                  <div className="flex justify-between">
                    <span className="text-slate-400">Latest</span>
                    <span className="text-white">
                      {(instrument.latest_reading as Record<string, unknown>).value as number} {(instrument.latest_reading as Record<string, unknown>).unit as string}
                    </span>
                  </div>
                )}
              </div>

              <div className="flex gap-2 pt-4 border-t border-slate-700">
                {instrument.status === 'running' ? (
                  <button
                    onClick={() => stopMutation.mutate(instrument.instrument_id as string)}
                    className="flex-1 btn btn-secondary flex items-center justify-center gap-2"
                  >
                    <Square className="h-4 w-4" />
                    Stop
                  </button>
                ) : (
                  <button
                    onClick={() => startMutation.mutate(instrument.instrument_id as string)}
                    className="flex-1 btn btn-primary flex items-center justify-center gap-2"
                  >
                    <Play className="h-4 w-4" />
                    Start
                  </button>
                )}
                <Link
                  to={`/instruments/${instrument.instrument_id}`}
                  className="btn btn-secondary p-2"
                >
                  <Settings className="h-5 w-5" />
                </Link>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Add Modal - Simplified */}
      {showAddModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="card w-full max-w-md">
            <h2 className="text-xl font-bold text-white mb-4">Add Instrument</h2>
            <form onSubmit={(e) => { e.preventDefault(); setShowAddModal(false); }}>
              <div className="space-y-4">
                <div>
                  <label className="label">Name</label>
                  <input type="text" className="input" placeholder="e.g., Freezer 1" required />
                </div>
                <div>
                  <label className="label">Type</label>
                  <select className="input">
                    <option value="freezer">Freezer</option>
                    <option value="pcr">PCR</option>
                    <option value="balance">Balance</option>
                    <option value="ph_meter">pH Meter</option>
                    <option value="spectrophotometer">Spectrophotometer</option>
                  </select>
                </div>
                <div>
                  <label className="label">Location</label>
                  <input type="text" className="input" placeholder="e.g., Lab Room 101" />
                </div>
              </div>
              <div className="flex gap-3 mt-6">
                <button type="submit" className="btn btn-primary flex-1">Add</button>
                <button type="button" onClick={() => setShowAddModal(false)} className="btn btn-secondary flex-1">
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
