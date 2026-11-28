/**
 * Voice Assistant Component for recording and transcribing farmer statements
 */
import { useState, useEffect } from 'react';
import { Mic, Square, X, Volume2, Loader2 } from 'lucide-react';
import { useRecorder } from '../../hooks/useRecorder';
import { apiClient } from '../../api/client';

interface VoiceAssistantProps {
  incidentId: number;
  onTranscriptReceived: (transcript: string, conversationId: number) => void;
  onExtractionComplete: (extraction: any) => void;
  language?: string;
}

export function VoiceAssistant({
  incidentId,
  onTranscriptReceived,
  onExtractionComplete,
  language = 'hi',
}: VoiceAssistantProps) {
  const {
    recordingState,
    audioBlob,
    error: recorderError,
    duration,
    startRecording,
    stopRecording,
    cancelRecording,
    clearRecording,
  } = useRecorder();

  const [transcript, setTranscript] = useState<string>('');
  const [aiResponse, setAiResponse] = useState<string>('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [processingError, setProcessingError] = useState<string | null>(null);
  const [isSpeaking, setIsSpeaking] = useState(false);

  // Process audio when recording stops
  useEffect(() => {
    if (audioBlob && recordingState === 'processing') {
      processAudio();
    }
  }, [audioBlob, recordingState]);

  const processAudio = async () => {
    if (!audioBlob) return;

    setIsProcessing(true);
    setProcessingError(null);

    try {
      // Step 1: Transcribe audio
      const transcriptionResult = await apiClient.transcribeAudio(
        incidentId,
        audioBlob,
        language
      );

      setTranscript(transcriptionResult.transcript);
      onTranscriptReceived(transcriptionResult.transcript, transcriptionResult.conversation_id);

      // Step 2: Process conversation with AI
      const conversationResult = await apiClient.processConversation(
        incidentId,
        transcriptionResult.transcript,
        language
      );

      if (conversationResult.next_question) {
        setAiResponse(conversationResult.next_question);
        onExtractionComplete(conversationResult.extraction_result);
      } else {
        setAiResponse('धन्यवाद! सभी जानकारी मिल गई है। (Thank you! All information received.)');
        onExtractionComplete(conversationResult.extraction_result);
      }

    } catch (err: any) {
      console.error('Processing failed:', err);
      setProcessingError(err.message || 'Failed to process audio');
    } finally {
      setIsProcessing(false);
    }
  };

  const speakText = (text: string) => {
    if ('speechSynthesis' in window) {
      // Cancel any ongoing speech
      window.speechSynthesis.cancel();

      const utterance = new SpeechSynthesisUtterance(text);
      utterance.lang = language === 'hi' ? 'hi-IN' : 'en-US';
      utterance.rate = 0.9;
      utterance.pitch = 1.0;

      utterance.onstart = () => setIsSpeaking(true);
      utterance.onend = () => setIsSpeaking(false);
      utterance.onerror = () => setIsSpeaking(false);

      window.speechSynthesis.speak(utterance);
    }
  };

  const handleStartRecording = () => {
    setTranscript('');
    setAiResponse('');
    setProcessingError(null);
    startRecording();
  };

  const handleCancel = () => {
    cancelRecording();
    setTranscript('');
    setAiResponse('');
    setProcessingError(null);
  };

  const handleRetry = () => {
    clearRecording();
    setTranscript('');
    setAiResponse('');
    setProcessingError(null);
  };

  const formatDuration = (seconds: number): string => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className="bg-white rounded-xl shadow-lg p-6 max-w-2xl mx-auto">
      {/* Header */}
      <div className="text-center mb-6">
        <h2 className="text-2xl font-bold text-forest-green mb-2">
          {language === 'hi' ? 'अपनी बात बताएं' : 'Tell Your Story'}
        </h2>
        <p className="text-gray-600 text-sm">
          {language === 'hi' 
            ? 'फसल के नुकसान के बारे में बताएं'
            : 'Describe the crop damage'}
        </p>
      </div>

      {/* Recording Interface */}
      <div className="flex flex-col items-center space-y-6">
        
        {/* Microphone Button */}
        {recordingState === 'idle' && !transcript && (
          <button
            onClick={handleStartRecording}
            className="w-32 h-32 bg-leaf-green hover:bg-forest-green text-white rounded-full flex items-center justify-center transition-all hover:scale-110 shadow-lg"
          >
            <Mic className="w-16 h-16" />
          </button>
        )}

        {/* Recording State */}
        {recordingState === 'recording' && (
          <div className="flex flex-col items-center space-y-4">
            <div className="w-32 h-32 bg-red-500 rounded-full flex items-center justify-center animate-pulse">
              <Mic className="w-16 h-16 text-white" />
            </div>
            <div className="text-2xl font-mono text-red-500">
              {formatDuration(duration)}
            </div>
            <div className="text-sm text-gray-600">
              {language === 'hi' ? 'रिकॉर्डिंग...' : 'Recording...'}
            </div>
            <div className="flex space-x-4">
              <button
                onClick={stopRecording}
                className="bg-forest-green text-white px-6 py-2 rounded-lg flex items-center space-x-2 hover:bg-opacity-90"
              >
                <Square className="w-4 h-4" />
                <span>{language === 'hi' ? 'रोकें' : 'Stop'}</span>
              </button>
              <button
                onClick={handleCancel}
                className="bg-gray-300 text-gray-700 px-6 py-2 rounded-lg flex items-center space-x-2 hover:bg-gray-400"
              >
                <X className="w-4 h-4" />
                <span>{language === 'hi' ? 'रद्द करें' : 'Cancel'}</span>
              </button>
            </div>
          </div>
        )}

        {/* Processing State */}
        {(recordingState === 'processing' || isProcessing) && !processingError && (
          <div className="flex flex-col items-center space-y-4">
            <Loader2 className="w-16 h-16 text-leaf-green animate-spin" />
            <div className="text-gray-600">
              {language === 'hi' ? 'प्रोसेस हो रहा है...' : 'Processing...'}
            </div>
          </div>
        )}

        {/* Error State */}
        {(recorderError || processingError) && (
          <div className="w-full">
            <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-4">
              <p className="text-red-700 text-sm">
                {recorderError || processingError}
              </p>
            </div>
            <button
              onClick={handleRetry}
              className="w-full bg-leaf-green text-white py-2 rounded-lg hover:bg-forest-green"
            >
              {language === 'hi' ? 'फिर से कोशिश करें' : 'Try Again'}
            </button>
          </div>
        )}

        {/* Transcript Display */}
        {transcript && !isProcessing && (
          <div className="w-full space-y-4">
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <h3 className="font-semibold text-blue-900 mb-2">
                {language === 'hi' ? 'आपने कहा:' : 'You said:'}
              </h3>
              <p className="text-gray-700">{transcript}</p>
            </div>

            {/* AI Response */}
            {aiResponse && (
              <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                <div className="flex items-start justify-between mb-2">
                  <h3 className="font-semibold text-green-900">
                    {language === 'hi' ? 'एग्रीक्लेम:' : 'AgriClaim:'}
                  </h3>
                  <button
                    onClick={() => speakText(aiResponse)}
                    disabled={isSpeaking}
                    className="text-green-700 hover:text-green-900 disabled:opacity-50"
                  >
                    <Volume2 className={`w-5 h-5 ${isSpeaking ? 'animate-pulse' : ''}`} />
                  </button>
                </div>
                <p className="text-gray-700">{aiResponse}</p>
              </div>
            )}

            {/* Action Buttons */}
            <div className="flex space-x-4">
              <button
                onClick={handleStartRecording}
                className="flex-1 bg-leaf-green text-white py-3 rounded-lg hover:bg-forest-green flex items-center justify-center space-x-2"
              >
                <Mic className="w-5 h-5" />
                <span>{language === 'hi' ? 'फिर से बोलें' : 'Speak Again'}</span>
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Instructions */}
      {recordingState === 'idle' && !transcript && (
        <div className="mt-6 bg-amber-50 border border-amber-200 rounded-lg p-4">
          <h4 className="font-semibold text-amber-900 mb-2">
            {language === 'hi' ? '💡 सुझाव:' : '💡 Tips:'}
          </h4>
          <ul className="text-sm text-amber-800 space-y-1">
            <li>• {language === 'hi' ? 'माइक्रोफोन बटन दबाएं' : 'Press the microphone button'}</li>
            <li>• {language === 'hi' ? 'फसल के नुकसान के बारे में बताएं' : 'Describe the crop damage'}</li>
            <li>• {language === 'hi' ? 'कौन सी फसल, कब, और कहां' : 'Which crop, when, and where'}</li>
            <li>• {language === 'hi' ? 'एग्रीक्लेम सवाल पूछेगा अगर जानकारी चाहिए' : 'AgriClaim will ask if more info needed'}</li>
          </ul>
        </div>
      )}
    </div>
  );
}
