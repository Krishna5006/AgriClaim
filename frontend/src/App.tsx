import { useState } from 'react'
import { Welcome } from './pages/Welcome'
import { IncidentDetail } from './pages/IncidentDetail'
import { EvidencePage } from './pages/EvidencePage'
import { apiClient } from './api/client'

type View = 'welcome' | 'incident' | 'evidence';

function App() {
  const [currentView, setCurrentView] = useState<View>('welcome')
  const [currentIncidentId, setCurrentIncidentId] = useState<number | null>(null)
  const [language, setLanguage] = useState<string>('hi')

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

  const handleNavigateToEvidence = () => {
    setCurrentView('evidence')
  }

  const handleBack = () => {
    setCurrentView('welcome')
    setCurrentIncidentId(null)
  }

  const handleBackToIncident = () => {
    setCurrentView('incident')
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
          onNavigateToEvidence={handleNavigateToEvidence}
        />
      )}
      {currentView === 'evidence' && currentIncidentId && (
        <EvidencePage
          incidentId={currentIncidentId}
          onBack={handleBackToIncident}
          language={language}
        />
      )}
    </>
  )
}

export default App
