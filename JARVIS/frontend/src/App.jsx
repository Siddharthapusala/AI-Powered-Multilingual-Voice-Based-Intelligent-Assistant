import React, { useState, useRef, useEffect } from 'react';
import { Mic, Image as ImageIcon, Settings2, User, Bot, Loader2, Send } from 'lucide-react';
import './App.css';

const BACKEND_URL = "http://localhost:8000/api";

function App() {
  const [language, setLanguage] = useState("English");
  const [mode, setMode] = useState("Intermediate");
  const [sessionId, setSessionId] = useState("");
  const [history, setHistory] = useState([]);
  
  const [isRecording, setIsRecording] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [selectedImage, setSelectedImage] = useState(null);
  const [imagePrompt, setImagePrompt] = useState("");
  
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [history]);

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorderRef.current = new MediaRecorder(stream);
      audioChunksRef.current = [];

      mediaRecorderRef.current.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      mediaRecorderRef.current.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
        await sendAudioToBackend(audioBlob);
      };

      mediaRecorderRef.current.start();
      setIsRecording(true);
    } catch (err) {
      console.error("Error accessing microphone:", err);
      alert("Could not access microphone.");
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      // Stop all tracks to release mic
      mediaRecorderRef.current.stream.getTracks().forEach(track => track.stop());
    }
  };

  const handleMicClick = () => {
    if (isRecording) {
      stopRecording();
    } else {
      startRecording();
    }
  };

  const sendAudioToBackend = async (audioBlob) => {
    setIsLoading(true);
    // Add temporary user message
    setHistory(prev => [...prev, { role: 'user', content: '🎤 [Voice Item]' }]);
    
    const formData = new FormData();
    formData.append("audio_file", audioBlob, "recording.wav");
    formData.append("session_id", sessionId);
    formData.append("language", language);
    formData.append("mode", mode);

    try {
      const res = await fetch(`${BACKEND_URL}/chat`, {
        method: "POST",
        body: formData
      });
      
      const data = await res.json();
      if (res.ok) {
        setSessionId(data.session_id);
        
        // Update history
        setHistory(prev => {
          const newHistory = [...prev];
          newHistory[newHistory.length - 1].content = data.user_transcript;
          newHistory.push({
            role: 'assistant',
            content: data.ai_response,
            audio: data.audio_base64
          });
          return newHistory;
        });

      } else {
        console.error(data);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleImageUpload = (e) => {
    if (e.target.files && e.target.files[0]) {
      setSelectedImage(e.target.files[0]);
    }
  };

  const sendImageToBackend = async () => {
    if (!selectedImage) return;
    
    setIsLoading(true);
    setHistory(prev => [...prev, { role: 'user', content: `[Image Sent] ${imagePrompt}` }]);
    
    const formData = new FormData();
    formData.append("image_file", selectedImage);
    formData.append("prompt", imagePrompt || "Explain what is in this image.");
    formData.append("language", language);
    formData.append("mode", mode);

    try {
      const res = await fetch(`${BACKEND_URL}/vision`, {
        method: "POST",
        body: formData
      });
      const data = await res.json();
      if (res.ok) {
        setSessionId(data.session_id);
        setHistory(prev => [
          ...prev, 
          {
            role: 'assistant',
            content: data.ai_response,
            audio: data.audio_base64
          }
        ]);
        setSelectedImage(null);
        setImagePrompt("");
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="app-container">
      {/* Sidebar */}
      <aside className="sidebar">
        <div className="brand">
          <Bot size={28} color="var(--primary-color)" />
          JARVIS
        </div>
        
        <div className="settings-group">
          <label><Settings2 size={14} style={{ display: 'inline', marginRight: 4 }}/> Language</label>
          <select className="glass-select" value={language} onChange={e => setLanguage(e.target.value)}>
            <option>English</option>
            <option>Telugu</option>
            <option>Hindi</option>
          </select>
        </div>

        <div className="settings-group">
          <label>Mode</label>
          <select className="glass-select" value={mode} onChange={e => setMode(e.target.value)}>
            <option>Beginner</option>
            <option>Intermediate</option>
            <option>Advanced</option>
          </select>
        </div>

        <div className="status-indicator">
          <div className="dot"></div> System Online
        </div>
      </aside>

      {/* Main Chat Area */}
      <main className="chat-container">
        
        <div className="messages-area">
          {history.length === 0 && (
            <div style={{ margin: 'auto', textAlign: 'center', opacity: 0.5 }}>
              <Bot size={64} style={{ marginBottom: 16 }} />
              <h2>Hello, I am JARVIS.</h2>
              <p>Speak to me, or show me an image to begin.</p>
            </div>
          )}

          {history.map((msg, idx) => (
            <div key={idx} className={`message ${msg.role}`}>
              <div style={{ fontSize: '0.8rem', opacity: 0.7, marginBottom: 4, display: 'flex', alignItems: 'center', gap: 6, justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start' }}>
                {msg.role === 'user' ? <><User size={14}/> You</> : <><Bot size={14}/> JARVIS</>}
              </div>
              <div className="message-bubble">
                {msg.content}
              </div>
              {msg.audio && (
                <audio 
                  className="audio-player" 
                  autoPlay={idx === history.length - 1} 
                  controls 
                  src={`data:audio/mpeg;base64,${msg.audio}`} 
                />
              )}
            </div>
          ))}
          {isLoading && (
            <div className="message assistant">
               <div className="message-bubble" style={{width: 'auto'}}>
                 <span className="loading-dots">Analyzing</span>
               </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <div className="input-area">
          {selectedImage && (
            <div className="image-preview-container">
              <img src={URL.createObjectURL(selectedImage)} alt="Preview" />
              <div style={{ flex: 1 }}>
                <input 
                  type="text" 
                  className="chat-input" 
                  style={{ width: '100%', padding: '0', fontSize: '0.9rem' }} 
                  placeholder="Ask a question about this image..."
                  value={imagePrompt}
                  onChange={e => setImagePrompt(e.target.value)}
                  onKeyDown={e => e.key === 'Enter' && sendImageToBackend()}
                />
              </div>
              <button className="icon-btn" onClick={sendImageToBackend} style={{ background: 'var(--primary-color)', color: 'white' }}>
                 <Send size={18} />
              </button>
              <button className="icon-btn" onClick={() => setSelectedImage(null)}>
                 &times;
              </button>
            </div>
          )}

          <div className="input-glass-panel">
            <button 
              className={`icon-btn record-btn ${isRecording ? 'recording' : ''}`}
              onClick={handleMicClick}
              title={isRecording ? "Stop Recording" : "Start Recording"}
            >
              <Mic size={20} />
            </button>
            
            <div style={{ flex: 1, padding: '0 12px', color: 'var(--text-muted)' }}>
              {isRecording ? "Listening..." : "Tap the microphone to speak, or upload an image."}
            </div>

            <label className="icon-btn" style={{ cursor: 'pointer' }} title="Upload Image">
              <ImageIcon size={20} />
              <input type="file" accept="image/*" style={{ display: 'none' }} onChange={handleImageUpload} />
            </label>
          </div>
        </div>

      </main>
    </div>
  );
}

export default App;
