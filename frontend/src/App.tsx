import { useState } from 'react'
import { Welcome } from './pages/Welcome'

function App() {
  const [currentView, setCurrentView] = useState<'welcome' | 'incident'>('welcome')
  const [currentIncidentId, setCurrentIncidentId] = useState<number | null>(null)

  const handleDemoStart = (incidentId: number) => {
    setCurrentIncidentId(incidentId)
    setCurrentView('incident')
  }

  const handleNewIncident = () => {
    // Will implement incident creation
    alert('New incident creation coming soon!')
  }

  return (
    <>
      {currentView === 'welcome' && (
        <Welcome 
          onDemoStart={handleDemoStart}
          onNewIncident={handleNewIncident}
        />
      )}
      {currentView === 'incident' && (
        <div className="min-h-screen bg-warm-off-white flex items-center justify-center">
          <div className="text-center">
            <h1 className="text-3xl font-bold text-forest-green mb-4">
              Incident #{currentIncidentId}
            </h1>
            <p className="text-gray-600">Incident details view coming soon...</p>
            <button
              onClick={() => setCurrentView('welcome')}
              className="mt-6 bg-leaf-green text-white px-6 py-2 rounded-lg hover:bg-forest-green"
            >
              Back to Home
            </button>
          </div>
        </div>
      )}
    </>
  )
}

export default App
