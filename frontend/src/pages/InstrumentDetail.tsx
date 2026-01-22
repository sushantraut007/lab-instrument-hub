import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { instrumentsApi, readingsApi, createWebSocket } from '../services/api'
import { ArrowLeft, Activity, Clock, MapPin } from 'lucide-react'
import { LineChart, Line, XAxis, YAxis, ResponsiveContainer, Tooltip } from 'recharts'

interface Reading {
  timestamp: string
  value: number
  unit: string
}

export default function InstrumentDetail() {
  const { id } = useParams<{ id: string }>()
  const [liveReadings, setLiveReadings] = useState<Reading[]>([])

  const { data: instrument, isLoading } = useQuery({
    queryKey: ['instrument', id],
    queryFn: () => instrumentsApi.get(id!).then(r => r.data)
  })

  const { data: history } = useQuery({
    queryKey: ['reading-history', id],
    queryFn: () => readingsApi.getHistory(id!, 24).then(r => r.data),
    enabled: !!id
  })

  useEffect(() => {
    if (!id) return

    const ws = createWebSocket()
    
    ws.onopen = () => {
      ws.send(JSON.stringify({ type: 'subscribe', instrument_id: id }))
    }
    
    ws.onmessage = (event) => {
      const message = JSON.parse(event.data)
      if (message.type === 'reading' && message.instrument_id === id) {
        setLiveReadings(prev => [...prev.slice(-50), {
          timestamp: message.data.timestamp,
          value: message.data.value,
          unit: message.data.unit,
        }])
      }
    }
    
    return () => ws.close()
  }, [id])

  if (isLoading) {
    return <div className="text-center py-12 text-slate-400">Loading...</div>
  }

  if (!instrument) {
    return <div className="text-center py-12 text-slate-400">Instrument not found</div>
  }

  const chartData = history?.data || liveReadings

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Link to="/instruments" className="p-2 hover:bg-slate-700 rounded-lg">
          <ArrowLeft className="h-5 w-5 text-white" />
        </Link>
        <div className="flex-1">
          <h1 className="text-2xl font-bold text-white">{instrument.name}</h1>
          <p className="text-slate-400">{instrument.instrument_id}</p>
        </div>
        <span className={`px-3 py-1 rounded-full text-sm border ${
          instrument.status === 'running' || instrument.status === 'online'
            ? 'status-online'
            : instrument.status === 'error'
            ? 'status-error'
            : 'status-offline'
        }`}>
          {instrument.status}
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="card">
          <div className="flex items-center gap-3 mb-2">
            <Activity className="h-5 w-5 text-primary-500" />
            <span className="text-slate-400">Type</span>
          </div>
          <p className="text-xl font-semibold text-white">
            {instrument.instrument_type?.replace('_', ' ')}
          </p>
        </div>
        <div className="card">
          <div className="flex items-center gap-3 mb-2">
            <MapPin className="h-5 w-5 text-primary-500" />
            <span className="text-slate-400">Location</span>
          </div>
          <p className="text-xl font-semibold text-white">
            {instrument.location || 'Not set'}
          </p>
        </div>
        <div className="card">
          <div className="flex items-center gap-3 mb-2">
            <Clock className="h-5 w-5 text-primary-500" />
            <span className="text-slate-400">Last Reading</span>
          </div>
          <p className="text-xl font-semibold text-white">
            {instrument.latest_reading
              ? `${instrument.latest_reading.value} ${instrument.latest_reading.unit}`
              : 'No data'}
          </p>
        </div>
      </div>

      {/* Live Chart */}
      <div className="card">
        <h2 className="text-lg font-semibold text-white mb-4">Reading History (24h)</h2>
        <div className="h-80">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData}>
              <XAxis 
                dataKey="timestamp" 
                stroke="#64748b" 
                fontSize={12}
                tickFormatter={(v) => new Date(v).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
              />
              <YAxis stroke="#64748b" fontSize={12} />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: '#1e293b', 
                  border: '1px solid #334155',
                  borderRadius: '8px'
                }}
                labelFormatter={(v) => new Date(v).toLocaleString()}
              />
              <Line 
                type="monotone" 
                dataKey="value" 
                stroke="#22c55e" 
                strokeWidth={2}
                dot={false}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Details */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="card">
          <h2 className="text-lg font-semibold text-white mb-4">Details</h2>
          <div className="space-y-3 text-sm">
            <div className="flex justify-between">
              <span className="text-slate-400">Manufacturer</span>
              <span className="text-white">{instrument.manufacturer || '-'}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Model</span>
              <span className="text-white">{instrument.model || '-'}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Serial Number</span>
              <span className="text-white">{instrument.serial_number || '-'}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Department</span>
              <span className="text-white">{instrument.department || '-'}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Connection</span>
              <span className="text-white">{instrument.connection_type}</span>
            </div>
          </div>
        </div>

        <div className="card">
          <h2 className="text-lg font-semibold text-white mb-4">Thresholds</h2>
          {instrument.alert_thresholds ? (
            <div className="space-y-3 text-sm">
              {Object.entries(instrument.alert_thresholds).map(([key, val]) => (
                <div key={key} className="flex justify-between">
                  <span className="text-slate-400">{key}</span>
                  <span className="text-white">
                    {(val as { min?: number; max?: number }).min !== undefined && `Min: ${(val as { min: number }).min}`}
                    {(val as { min?: number; max?: number }).min !== undefined && (val as { min?: number; max?: number }).max !== undefined && ' / '}
                    {(val as { min?: number; max?: number }).max !== undefined && `Max: ${(val as { max: number }).max}`}
                  </span>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-slate-400">No thresholds configured</p>
          )}
        </div>
      </div>
    </div>
  )
}
