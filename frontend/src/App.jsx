import React, { useState } from 'react';
import './styles/global.css';

import { useServerStatus } from './hooks/useServerStatus';
import { useChat }         from './hooks/useChat';
import { useMouseGlow }    from './hooks/useMouseGlow';
import { uploadFile }      from './services/api';

import Background    from './components/Background';
import Navbar        from './components/Navbar';
import WelcomeScreen from './components/WelcomeScreen';
import MessageList   from './components/MessageList';
import ChatInput     from './components/ChatInput';

export default function App() {
  const { serverStatus, loadedFile, modelName, refreshStatus } = useServerStatus();
  const { messages, loading, bottomRef, inputRef, send } = useChat();
  const { x: mouseX, y: mouseY } = useMouseGlow();
  const [isUploading, setIsUploading] = useState(false);

  const isReady = serverStatus === 'ok' && loadedFile;

  const handleUpload = async (file) => {
    setIsUploading(true);
    try {
      await uploadFile(file);
      // Refresh server status to get the new loaded file
      await refreshStatus();
    } catch (err) {
      console.error('Upload failed:', err);
      throw err;
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <>
      <Background mouseX={mouseX} mouseY={mouseY}/>

      <div className="shell">

        <Navbar
          serverStatus={serverStatus}
          loadedFile={loadedFile}
          modelName={modelName}
        />

        <main className="feed">
          {messages.length === 0 ? (
            <WelcomeScreen
              isReady={isReady}
              loadedFile={loadedFile}
              onSend={send}
              onUpload={handleUpload}
              isUploading={isUploading}
            />
          ) : (
            <MessageList
              messages={messages}
              loading={loading}
              modelName={modelName}
              bottomRef={bottomRef}
            />
          )}
        </main>

        <ChatInput
          isReady={isReady}
          loading={loading}
          onSend={send}
          inputRef={inputRef}
        />

      </div>
    </>
  );  
}