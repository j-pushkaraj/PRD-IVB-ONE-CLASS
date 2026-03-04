import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Camera,
  Database,
  Brain,
  ScanLine,
  Wifi,
  Box
} from 'lucide-react'
import { API_BASE } from '../config'

export default function Home() {
  const navigate = useNavigate()

  const [sysStats, setSysStats] = useState({ cpu: 0, memory: 0, temp: 0 })
  const [status, setStatus] = useState({
    backend: 'Checking...',
    camera: 'Unknown',
    model: 'Not Trained'
  })

  // 📈 Real-time System Monitoring
  useEffect(() => {
    const poll = async () => {
      try {
        const res = await fetch(`${API_BASE}/api/system_stats`)
        const data = await res.json()
        setSysStats(data)
      } catch (e) {
        console.error("Stats poll failed", e)
      }
    }
    const interval = setInterval(poll, 2000)
    poll()
    return () => clearInterval(interval)
  }, [])

  // 🔁 Backend health check
  useEffect(() => {
    fetch(`${API_BASE}/api/status`)
      .then(res => res.json())
      .then(data => {
        setStatus({
          backend: data.backend ? 'Online' : 'Offline',
          camera: data.camera ? 'Connected' : 'Not Connected',
          model: data.model_ready ? 'Ready' : 'Not Trained'
        })
      })
      .catch(() => {
        setStatus({
          backend: 'Offline',
          camera: 'Unknown',
          model: 'Not Trained'
        })
      })
  }, [])

  const features = [
    {
      icon: Camera,
      title: 'Camera Acquisition',
      description: 'Capture product images with automated or manual control',
      action: () => navigate('/camera')
    },
    {
      icon: Database,
      title: 'Dataset Management',
      description: 'Review and manage captured images',
      action: () => navigate('/dataset')
    },
    {
      icon: Brain,
      title: 'Model Training',
      description: 'Train inspection models (Laptop only)',
      disabled: true
    },
    {
      icon: ScanLine,
      title: 'Inspection',
      description: 'Automated real-time inspection',
      action: () => navigate('/inspection')
    }
  ]

  return (
    <div className="min-h-screen bg-black pt-32 pb-20">
      <div className="max-w-7xl mx-auto px-6">

        {/* HEADER */}
        <div className="mb-24">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-blue-500/10 border border-blue-500/20 mb-8">
            <Box className="w-4 h-4 text-blue-400" />
            <span className="text-sm text-blue-400 font-medium">
              Industrial Vision System
            </span>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-14 items-center">
            <div>
              <h1 className="text-6xl font-bold mb-6">PRD-IVB</h1>

              <p className="text-2xl text-gray-300 mb-4">
                Automated Vision-Based Product Inspection System
              </p>

              <p className="text-gray-400 max-w-xl mb-10">
                Capture, manage, and prepare datasets on Raspberry Pi.
                Training and inspection run on the laptop.
              </p>

              <div className="flex gap-4">
                <button
                  onClick={() => navigate('/camera')}
                  className="px-8 py-4 bg-gradient-to-r from-blue-600 to-cyan-600 rounded-lg font-semibold hover:from-blue-700 hover:to-cyan-700"
                >
                  Start Inspection Workflow
                </button>

                <a href="#system-status"
                  className="px-8 py-4 bg-[#0f0f0f] border border-[#222] rounded-lg hover:bg-[#1a1a1a]">
                  View System Status
                </a>
              </div>
            </div>

            {/* IMAGE */}
            <div className="rounded-2xl overflow-hidden border border-[#1f1f1f]">
              <img
                src="https://img.freepik.com/free-vector/store-staff-check-number-products-that-must-be-delivered-customers-day_1150-51079.jpg?w=740"
                alt="Inspection"
              />
            </div>
          </div>
        </div>

        {/* FEATURES */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-16">
          {features.map((f, i) => (
            <button
              key={i}
              onClick={!f.disabled ? f.action : undefined}
              disabled={f.disabled}
              className={`bg-[#0f0f0f] border border-[#1f1f1f] rounded-xl p-6 text-left
                ${f.disabled
                  ? 'opacity-40 cursor-not-allowed'
                  : 'hover:bg-[#141414] hover:border-[#2a2a2a]'}`}
            >
              <div className="w-12 h-12 mb-4 bg-blue-500/20 rounded-lg flex items-center justify-center">
                <f.icon className="text-blue-400" />
              </div>
              <h3 className="text-lg font-semibold">{f.title}</h3>
              <p className="text-sm text-gray-400">{f.description}</p>
            </button>
          ))}
        </div>

        {/* SYSTEM STATUS */}
        <div id="system-status" className="bg-[#0b0b0b] border border-[#1f1f1f] rounded-xl p-8">
          <h2 className="text-2xl font-bold mb-6">System Status</h2>

          <div className="grid md:grid-cols-3 gap-6 mb-8">
            <StatusCard icon={Camera} label="Camera" value={status.camera} />
            <StatusCard icon={Wifi} label="Backend" value={status.backend} />
            <StatusCard icon={Brain} label="Model" value={status.model} />
          </div>

          <div className="border-t border-[#1f1f1f] pt-8 mt-8">
            <h3 className="text-lg font-semibold mb-6 flex items-center gap-2">
              <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse" />
              Real-time Resource Monitor
            </h3>

            <div className="grid md:grid-cols-3 gap-8">
              {/* CPU */}
              <div>
                <div className="flex justify-between text-sm mb-2">
                  <span className="text-gray-400">CPU Usage</span>
                  <span className={`${sysStats.cpu > 80 ? 'text-red-400' : 'text-blue-400'} font-mono`}>{sysStats.cpu}%</span>
                </div>
                <div className="w-full h-2 bg-[#1a1a1a] rounded-full overflow-hidden">
                  <div
                    className={`h-full transition-all duration-500 rounded-full ${sysStats.cpu > 80 ? 'bg-red-500' : 'bg-blue-500'}`}
                    style={{ width: `${sysStats.cpu}%` }}
                  />
                </div>
              </div>

              {/* Memory */}
              <div>
                <div className="flex justify-between text-sm mb-2">
                  <span className="text-gray-400">Memory Usage</span>
                  <span className="text-cyan-400 font-mono">{sysStats.memory}%</span>
                </div>
                <div className="w-full h-2 bg-[#1a1a1a] rounded-full overflow-hidden">
                  <div
                    className="h-full bg-cyan-500 transition-all duration-500 rounded-full"
                    style={{ width: `${sysStats.memory}%` }}
                  />
                </div>
              </div>

              {/* Temp */}
              <div>
                <div className="flex justify-between text-sm mb-2">
                  <span className="text-gray-400">Core Temp</span>
                  <span className={`${sysStats.temp > 70 ? 'text-orange-400' : 'text-green-400'} font-mono`}>{sysStats.temp}°C</span>
                </div>
                <div className="w-full h-2 bg-[#1a1a1a] rounded-full overflow-hidden">
                  <div
                    className={`h-full transition-all duration-500 rounded-full ${sysStats.temp > 70 ? 'bg-orange-500' : 'bg-green-500'}`}
                    style={{ width: `${Math.min(100, (sysStats.temp / 100) * 100)}%` }}
                  />
                </div>
              </div>
            </div>
          </div>
        </div>

      </div>
    </div>
  )
}

function StatusCard({ icon: Icon, label, value }) {
  const isOk = value === 'Online' || value === 'Connected' || value === 'Ready'

  return (
    <div className="flex items-center gap-4 bg-black p-4 rounded-lg border border-[#1f1f1f]">
      <div className={`w-10 h-10 rounded-lg flex items-center justify-center ${isOk ? 'bg-green-500/20' : 'bg-yellow-500/20'
        }`}>
        <Icon className={isOk ? 'text-green-400' : 'text-yellow-400'} />
      </div>
      <div>
        <p className="text-sm text-gray-400">{label}</p>
        <p className={`text-lg font-semibold ${isOk ? 'text-green-400' : 'text-yellow-400'
          }`}>
          {value}
        </p>
      </div>
    </div>
  )
}
