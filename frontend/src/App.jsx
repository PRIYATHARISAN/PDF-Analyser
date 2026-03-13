import { useState } from 'react';
import Header from './components/Header';
import FileUpload from './components/FileUpload';
import ChatInterface from './components/ChatInterface';
import './App.css';

function App() {
  const [pdfLoaded, setPdfLoaded] = useState(false);
  const [pdfInfo, setPdfInfo] = useState(null);

  return (
    <div className="app">
      <Header />
      <main className="main">
        <div className="container">
          <div className="layout">
            <aside className="sidebar">
              <FileUpload
                onPdfProcessed={(info) => {
                  setPdfInfo(info);
                  setPdfLoaded(true);
                }}
                pdfInfo={pdfInfo}
              />
            </aside>
            <section className="chat-area">
              <ChatInterface pdfLoaded={pdfLoaded} />
            </section>
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;
