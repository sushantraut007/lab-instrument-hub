import { useEffect, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { instrumentsApi, alertsApi, createWebSocket } from '../services/api'
import { 
  Server, 
  Activity, 
  AlertTriangle,
  Wifi,
  WifiOff,
  TrendingUp,
  RefreshCw
} from 'lucide-react'
import { LineChart, Line, XAxis, YAxis, ResponsiveContainer, Tooltip } from 'recharts'

interface LiveData {
  total_instruments: number
  online_instruments: number
  offline_instruments: number
  active_alerts: number
  critical_alerts: number
  readings_last_hour: number
}

export default function Dashboard() {
  const [liveData, setLiveData] = useState<LiveData | null>(null)
  const [wsConnected, setWsConnected] = useState(false)

  const { data: instruments } = useQuery({
    queryKey: ['instruments'],
    queryFn: () => instrumentsApi.list().then(r => r.data)
  })

  const { data: alerts } = useQuery({
    queryKey: ['active-alerts'],
    queryFn: () => alertsApi.getActive().then(r => r.data)
  })

  useEffect(() => {
    const ws = createWebSocket()
    
    ws.onopen = () => setWsConnected(true)
    ws.onclose = () => setWsConnected(false)
    ws.onerror = () => setWsConnected(false)
    
    ws.onmessage = (event) => {
      const message = JSON.parse(event.data)
      if (message.type === 'summary') {
        setLiveData(message.data)
      }
    }
    
    return () => ws.close()
  }, [])

  const stats = [
    {
      name: 'Total Instruments',
      value: liveData?.total_instruments || instruments?.total || 0,
      icon: Server,
      color: 'bg-blue-500',
    },
    {
      name: 'Online',
      value: liveData?.online_instruments || instruments?.online_count || 0,
      icon: Wifi,
      color: 'bg-green-500',
    },
    {
      name: 'Offline',
      value: liveData?.offline_instruments || instruments?.offline_count || 0,
      icon: WifiOff,
      color: 'bg-slate-500',
    },
    {
      name: 'Active Alerts',
      value: liveData?.active_alerts || alerts?.count || 0,
      icon: AlertTriangle,
      color: liveData?.critical_alerts ? 'bg-red-500' : 'bg-yellow-500',
    },
  ]

  // Simulate chart data
  const chartData = Array.from({ length: 24 }, (_, i) => ({
    time: `${i}:00`,
    readings: Math.floor(Math.random() * 500) + 100,
  }))

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Dashboard</h1>
          <p className="text-slate-400">Real-time instrument monitoring</p>
        </div>
        <div className="flex items-center gap-2">
          {wsConnected ? (
            <span className="flex items-center gap-2 text-green-400 text-sm">
              <RefreshCw className="h-4 w-4 animate-spin" />
              Live
            </span>
          ) : (
            <span className="text-slate-400 text-sm">Connecting...</span>
          )}
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat) => (
          <div key={stat.name} className="card">
            <div className="flex items-center gap-4">
              <div className={`${stat.color} p-3 rounded-lg`}>
                <stat.icon className="h-6 w-6 text-white" />
              </div>
              <div>
                <p className="text-sm text-slate-400">{stat.name}</p>
                <p className="text-2xl font-bold text-white">{stat.value}</p>
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Chart */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-white">Readings (24h)</h2>
            <TrendingUp className="h-5 w-5 text-primary-500" />
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData}>
                <XAxis dataKey="time" stroke="#64748b" fontSize={12} />
                <YAxis stroke="#64748b" fontSize={12} />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#1e293b', 
                    border: '1px solid #334155',
                    borderRadius: '8px'
                  }}
                />
                <Line 
                  type="monotone" 
                  dataKey="readings" 
                  stroke="#22c55e" 
                  strokeWidth={2}
                  dot={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Recent Alerts */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-white">Active Alerts</h2>
            <Link to="/alerts" className="text-primary-500 hover:text-primary-400 text-sm">
              View all →
            </Link>
          </div>
          {alerts?.alerts?.length ? (
            <div className="space-y-3">
              {alerts.alerts.slice(0, 5).map((alert: Record<string, unknown>) => (
                <div 
                  key={alert.id as string}
                  className={`p-3 rounded-lg border ${
                    alert.severity === 'critical' 
                      ? 'bg-red-500/10 border-red-500/50' 
                      : 'bg-yellow-500/10 border-yellow-500/50'
                  }`}
                >
                  <div className="flex items-start gap-3">
                    <AlertTriangle className={`h-5 w-5 mt-0.5 ${
                      alert.severity === 'critical' ? 'text-red-400' : 'text-yellow-400'
                    }`} />
                    <div className="flex-1 min-w-0">
                      <p className="text-white font-medium">{alert.title as string}</p>
                      <p className="text-sm text-slate-400 truncate">{alert.instrument_name as string}</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center py-8 text-slate-400">
              <Activity className="h-12 w-12 mb-3 opacity-50" />
              <p>No active alerts</p>
            </div>
          )}
        </div>
      </div>

      {/* Instruments Overview */}
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-white">Instruments</h2>
          <Link to="/instruments" className="text-primary-500 hover:text-primary-400 text-sm">
            Manage →
          </Link>
        </div>
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4">
          {instruments?.items?.slice(0, 6).map((inst: Record<string, unknown>) => (
            <Link
              key={inst.id as string}
              to={`/instruments/${inst.instrument_id}`}
              className="p-4 bg-slate-700/50 rounded-lg hover:bg-slate-700 transition-colors text-center"
            >
              <div className={`w-3 h-3 rounded-full mx-auto mb-2 ${
                inst.status === 'running' || inst.status === 'online'
                  ? 'bg-green-500'
                  : inst.status === 'error'
                  ? 'bg-red-500'
                  : 'bg-slate-500'
              }`} />
              <p className="text-white text-sm font-medium truncate">{inst.name as string}</p>
              <p className="text-xs text-slate-400">{(inst.instrument_type as string)?.replace('_', ' ')}</p>
            </Link>
          ))}
        </div>
      </div>
    </div>
  )
}
