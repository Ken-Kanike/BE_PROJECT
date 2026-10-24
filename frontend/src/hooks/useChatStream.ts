import { useState, useCallback } from 'react';

export interface ChatMessage {
  id: string;
  sender: 'user' | 'assistant';
  text: string;
  cardType?: string;
  cardData?: any;
  timestamp: string;
}

export interface PipelineTelemetry {
  step: number;
  agent?: string;
  status: string;
  message?: string;
  rawOutput?: string;
  parsedTool?: any;
  elapsedMs?: number;
  isNeural?: boolean;
}

export function useChatStream() {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: 'welcome_1',
      sender: 'assistant',
      text: 'नमस्ते! मैं आपका IRCTC मल्टी-एजेंट AI सहायक हूँ। आप लाइव ट्रेन स्थिति, PNR पूछताछ, समय सारिणी, या टिकट कैंसिलेशन व तत्काल नियमों के बारे में किसी भी भारतीय भाषा में पूछ सकते हैं।\n\n(Hello! I am your IRCTC Multi-Agent AI Assistant. Ask any train status, PNR, search or policy rules in any of 7 Indian languages!)',
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }
  ]);

  const [telemetry, setTelemetry] = useState<PipelineTelemetry>({
    step: 0,
    status: 'READY',
    agent: 'RailwayOrchestratorSupervisor',
    message: 'Multi-Agent Swarm Ready (8 Agents Active)'
  });

  const [isStreaming, setIsStreaming] = useState(false);

  const sendMessage = useCallback(async (query: string, language: string = 'hi') => {
    if (!query.trim() || isStreaming) return;

    const userMsg: ChatMessage = {
      id: `usr_${Date.now()}`,
      sender: 'user',
      text: query,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    setMessages((prev) => [...prev, userMsg]);
    setIsStreaming(true);
    setTelemetry({
      step: 1,
      status: 'MEMORY_RECALL',
      agent: 'RailwayOrchestratorSupervisor',
      message: 'Recalling session memory and travel scratchpad...'
    });

    const backendUrl = typeof window !== 'undefined'
      ? (process.env.NEXT_PUBLIC_BACKEND_URL || `${window.location.protocol}//${window.location.hostname}:8000`)
      : 'http://127.0.0.1:8000';

    try {
      // Direct high-speed connection to FastAPI backend
      const response = await fetch(`${backendUrl}/api/chat?stream=true`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'text/event-stream'
        },
        body: JSON.stringify({
          session_id: 'sess_pwa_client',
          query: query.trim(),
          language: language
        })
      });

      if (!response.ok) {
        throw new Error(`Server returned ${response.status}`);
      }

      const reader = response.body?.getReader();
      const decoder = new TextDecoder();
      if (!reader) throw new Error('Response body unreadable');

      let assistantText = '';
      let cardType: string | undefined = undefined;
      let cardData: any = undefined;

      let buffer = '';
      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          const trimmed = line.trim();
          if (trimmed.startsWith('data:')) {
            try {
              const jsonStr = trimmed.replace(/^data:\s*/, '');
              const eventData = JSON.parse(jsonStr);

              setTelemetry({
                step: eventData.step || 0,
                agent: eventData.agent,
                status: eventData.status,
                message: eventData.message,
                rawOutput: eventData.raw_output,
                parsedTool: eventData.parsed_tool,
                elapsedMs: eventData.elapsed_ms,
                isNeural: eventData.is_neural
              });

              if (eventData.status === 'COMPLETED') {
                assistantText = eventData.text_response || '';
                cardType = eventData.card_type;
                cardData = eventData.card_data;
              }
            } catch (err) {
              console.warn('SSE Parse warning:', err);
            }
          }
        }
      }

      if (assistantText) {
        const assistantMsg: ChatMessage = {
          id: `asst_${Date.now()}`,
          sender: 'assistant',
          text: assistantText,
          cardType,
          cardData,
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        };
        setMessages((prev) => [...prev, assistantMsg]);
      }
    } catch (err: any) {
      console.warn('Direct stream attempt failed, attempting direct JSON fallback:', err);
      // Failover to synchronous JSON endpoint
      try {
        const fallbackRes = await fetch(`${backendUrl}/api/chat?stream=false`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            session_id: 'sess_pwa_client',
            query: query.trim(),
            language: language
          })
        });
        const fallbackData = await fallbackRes.json();
        const assistantMsg: ChatMessage = {
          id: `asst_${Date.now()}`,
          sender: 'assistant',
          text: fallbackData.text_response || 'ट्रेन विवरण प्राप्त हुआ।',
          cardType: fallbackData.card_type,
          cardData: fallbackData.card_data,
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        };
        setMessages((prev) => [...prev, assistantMsg]);
        setTelemetry({
          step: 5,
          status: 'COMPLETED',
          agent: 'MultilingualSynthesizerAgent',
          elapsedMs: fallbackData.elapsed_ms,
          parsedTool: fallbackData.parsed_tool
        });
      } catch (fallbackErr) {
        const errMsg: ChatMessage = {
          id: `err_${Date.now()}`,
          sender: 'assistant',
          text: 'सर्वर से कनेक्ट करने में कठिनाई हुई। कृपया सुनिश्चित करें कि बैकएंड पोर्ट 8000 पर चल रहा है।',
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        };
        setMessages((prev) => [...prev, errMsg]);
      }
    } finally {
      setIsStreaming(false);
    }
  }, [isStreaming]);

  return { messages, telemetry, isStreaming, sendMessage };
}
