"use client";

import { useState, useRef, useEffect } from "react";
import { Send, Loader2, Menu, Plus, Trash2, X } from "lucide-react";

type Message = {
  role: "user" | "bot";
  content: string;
  sources?: string[];
};

type ChatSession = {
  id: string;
  title: string;
  messages: Message[];
  timestamp: Date;
};

export default function Home() {
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [chatSessions, setChatSessions] = useState<ChatSession[]>([]);
  const [currentChatId, setCurrentChatId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const startNewChat = () => {
    const newChatId = Date.now().toString();
    setCurrentChatId(newChatId);
    setMessages([]);
    setInput("");
  };

  const loadChatSession = (chatId: string) => {
    const session = chatSessions.find((s) => s.id === chatId);
    if (session) {
      setCurrentChatId(chatId);
      setMessages(session.messages);
    }
  };

  const deleteChat = (chatId: string) => {
    setChatSessions((prev) => prev.filter((s) => s.id !== chatId));
    if (currentChatId === chatId) {
      startNewChat();
    }
  };

  const saveChatSession = () => {
    if (messages.length === 0) return;

    const existingSession = chatSessions.find((s) => s.id === currentChatId);

    if (existingSession) {
      setChatSessions((prev) =>
        prev.map((s) =>
          s.id === currentChatId ? { ...s, messages } : s
        )
      );
    } else if (currentChatId) {
      const firstUserMessage = messages.find((m) => m.role === "user");
      const title =
        firstUserMessage?.content.slice(0, 30) || "New Chat";

      setChatSessions((prev) => [
        ...prev,
        {
          id: currentChatId,
          title,
          messages,
          timestamp: new Date(),
        },
      ]);
    }
  };

  const sendMessage = async () => {
    if (!input.trim()) return;

    const userMessage: Message = { role: "user", content: input };
    const updatedMessages = [...messages, userMessage];
    setMessages(updatedMessages);
    setInput("");
    setLoading(true);

    try {
      const res = await fetch("http://localhost:8000/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: input }),
      });

      const data = await res.json();

      const botMessage: Message = {
        role: "bot",
        content: data.answer,
        sources: data.sources,
      };

      const finalMessages = [...updatedMessages, botMessage];
      setMessages(finalMessages);

      // Save chat session after receiving response
      if (currentChatId) {
        const existingSession = chatSessions.find(
          (s) => s.id === currentChatId
        );
        if (existingSession) {
          setChatSessions((prev) =>
            prev.map((s) =>
              s.id === currentChatId
                ? { ...s, messages: finalMessages }
                : s
            )
          );
        } else {
          const firstMessage = updatedMessages[0];
          const title =
            firstMessage?.content.slice(0, 30) || "New Chat";

          setChatSessions((prev) => [
            ...prev,
            {
              id: currentChatId,
              title,
              messages: finalMessages,
              timestamp: new Date(),
            },
          ]);
        }
      }
    } catch (err) {
      const errorMessage: Message = {
        role: "bot",
        content: "Something went wrong. Make sure the backend server is running.",
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div className="min-h-screen bg-background flex">
      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 w-64 bg-card border-r border-border/50 transition-transform duration-300 ease-in-out flex flex-col ${
          sidebarOpen ? "translate-x-0" : "-translate-x-full"
        } lg:static lg:translate-x-0`}
      >
        {/* Sidebar Header */}
        <div className="border-b border-border/50 p-4 flex items-center justify-between">
          <h2 className="font-semibold text-foreground">Chat History</h2>
          <button
            onClick={() => setSidebarOpen(false)}
            className="lg:hidden p-1 hover:bg-muted rounded-lg transition-colors"
            aria-label="Close sidebar"
          >
            <X className="w-5 h-5 text-muted-foreground" />
          </button>
        </div>

        {/* New Chat Button */}
        <div className="p-4 border-b border-border/50">
          <button
            onClick={startNewChat}
            className="w-full flex items-center justify-center gap-2 px-4 py-3 rounded-lg bg-primary text-primary-foreground font-medium hover:bg-primary/90 transition-colors"
          >
            <Plus className="w-5 h-5" />
            New Chat
          </button>
        </div>

        {/* Chat Sessions List */}
        <div className="flex-1 overflow-y-auto p-4 space-y-2">
          {chatSessions.length === 0 ? (
            <p className="text-sm text-muted-foreground text-center py-8">
              No chats yet. Start a new conversation!
            </p>
          ) : (
            chatSessions
              .sort((a, b) => b.timestamp.getTime() - a.timestamp.getTime())
              .map((session) => (
                <div
                  key={session.id}
                  className={`group flex items-center gap-2 p-3 rounded-lg cursor-pointer transition-colors ${
                    currentChatId === session.id
                      ? "bg-primary/10 border border-primary/20"
                      : "hover:bg-muted border border-transparent"
                  }`}
                >
                  <button
                    onClick={() => loadChatSession(session.id)}
                    className="flex-1 text-left min-w-0"
                  >
                    <p className="text-sm font-medium text-foreground truncate">
                      {session.title}
                    </p>
                    <p className="text-xs text-muted-foreground">
                      {session.timestamp.toLocaleDateString([], {
                        month: "short",
                        day: "numeric",
                        hour: "2-digit",
                        minute: "2-digit",
                      })}
                    </p>
                  </button>
                  <button
                    onClick={() => deleteChat(session.id)}
                    className="p-1 opacity-0 group-hover:opacity-100 hover:bg-destructive/10 rounded transition-all"
                    aria-label="Delete chat"
                  >
                    <Trash2 className="w-4 h-4 text-destructive" />
                  </button>
                </div>
              ))
          )}
        </div>
      </aside>

      {/* Overlay for mobile */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 bg-black/50 z-30 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Main Content */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <header className="border-b border-border/50 bg-card/50 backdrop-blur-sm sticky top-0 z-10">
          <div className="max-w-4xl mx-auto px-4 py-6 sm:px-6 w-full">
            <div className="flex items-center gap-4">
              <button
                onClick={() => setSidebarOpen(!sidebarOpen)}
                className="lg:hidden p-2 hover:bg-muted rounded-lg transition-colors"
                aria-label="Toggle sidebar"
              >
                <Menu className="w-6 h-6 text-foreground" />
              </button>
              <div>
                <h1 className="text-3xl font-bold text-foreground tracking-tight">
                  ChatWeb
                </h1>
                <p className="text-sm text-muted-foreground mt-1">
                  Ask questions about the indexed website
                </p>
              </div>
            </div>
          </div>
        </header>

        {/* Main Chat Area */}
        <main className="flex-1 flex flex-col max-w-4xl mx-auto w-full px-4 sm:px-6 py-8">
          {/* Messages Container */}
          <div className="flex-1 overflow-y-auto mb-6">
            {messages.length === 0 && (
              <div className="flex items-center justify-center h-full min-h-96">
                <div className="text-center">
                  <div className="mb-4">
                    <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-accent/10">
                      <svg
                        className="w-8 h-8 text-accent"
                        fill="none"
                        stroke="currentColor"
                        viewBox="0 0 24 24"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"
                        />
                      </svg>
                    </div>
                  </div>
                  <h2 className="text-xl font-semibold text-foreground mb-2">
                    Start a conversation
                  </h2>
                  <p className="text-muted-foreground max-w-xs">
                    Ask me anything about the indexed website and I&apos;ll help you find the
                    information you need.
                  </p>
                </div>
              </div>
            )}

            {messages.map((msg, i) => (
              <div
                key={i}
                className={`mb-6 flex ${
                  msg.role === "user" ? "justify-end" : "justify-start"
                }`}
              >
                <div
                  className={`max-w-xl lg:max-w-2xl ${
                    msg.role === "user"
                      ? "bg-primary text-primary-foreground"
                      : "bg-card border border-border/50 text-foreground"
                  } rounded-2xl px-5 py-4 shadow-sm`}
                >
                  <p className="text-sm sm:text-base leading-relaxed">
                    {msg.content}
                  </p>

                  {msg.sources && msg.sources.length > 0 && (
                    <div className="mt-4 pt-4 border-t border-current border-opacity-20">
                      <p
                        className={`text-xs font-medium mb-2 ${
                          msg.role === "user"
                            ? "opacity-75"
                            : "text-muted-foreground"
                        }`}
                      >
                        Sources
                      </p>
                      <div className="space-y-2">
                        {msg.sources.map((src, j) => (
                          <a
                            key={j}
                            href={src}
                            target="_blank"
                            rel="noopener noreferrer"
                            className={`block text-xs underline break-words ${
                              msg.role === "user"
                                ? "opacity-80 hover:opacity-100"
                                : "text-accent hover:text-accent/80"
                            } transition-opacity`}
                          >
                            {src}
                          </a>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            ))}

            {loading && (
              <div className="mb-6 flex justify-start">
                <div className="bg-card border border-border/50 text-foreground rounded-2xl px-5 py-4 shadow-sm">
                  <div className="flex items-center gap-2">
                    <Loader2 className="w-4 h-4 animate-spin text-accent" />
                    <span className="text-sm">Thinking...</span>
                  </div>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Input Area */}
          <div className="border-t border-border/50 pt-6 -mx-4 sm:-mx-6 px-4 sm:px-6 pb-6">
            <div className="max-w-4xl mx-auto flex gap-3">
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Ask something about the site..."
                disabled={loading}
                className="flex-1 px-4 py-3 rounded-full border border-border/50 bg-card text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2 focus:ring-offset-background disabled:opacity-50 transition-all text-sm sm:text-base"
              />
              <button
                onClick={sendMessage}
                disabled={loading || !input.trim()}
                className="inline-flex items-center justify-center px-6 py-3 rounded-full bg-primary text-primary-foreground font-medium text-sm hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed transition-colors shadow-sm hover:shadow-md"
              >
                <Send className="w-5 h-5" />
                <span className="sr-only">Send message</span>
              </button>
            </div>
            <p className="text-xs text-muted-foreground mt-3 text-center">
              Press Enter to send • Shift+Enter for new line
            </p>
          </div>
        </main>
      </div>
    </div>
  );
}
