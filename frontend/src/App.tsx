import { useState } from 'react'
import { Welcome } from './pages/Welcome'
import { IncidentDetail } from './pages/IncidentDetail'
import { apiClient } from './api/client'

function App() {
  const [currentView, setCurrentView] = useState<'welcome' | 'incident'>('welcome')
  const [currentIncidentId, setCurrentIncidentId] = useState<number | null>(null)

  const handleDemoStart = (incidentId: number) => {
    setCurrentIncidentId(incidentId)
    setCurrentView('incident')
  }

  const handleNewIncident = async () => {
    try {
      // Create a new empty incident
      const incident = await apiClient.createIncident({
        workflow_status: 'draft'
      })
      setCurrentIncidentId(incident.id)
      setCurrentView('incident')
    } catch (err) {
      alert('Failed to create incident. Please try again.')
    }
  }

  const handleBack = () => {
    setCurrentView('welcome')
    setCurrentIncidentId(null)
  }

  return (
    <>
      {currentView === 'welcome' && (
        <Welcome 
          onDemoStart={handleDemoStart}
          onNewIncident={handleNewIncident}
        />
      )}
      {currentView === 'incident' && currentIncidentId && (
        <IncidentDetail 
          incidentId={currentIncidentId}
          onBack={handleBack}
        />
      )}
    </>
  )
}

export default App
