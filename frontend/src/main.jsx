import React, { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Brain,
  FileText,
  FileUp,
  Loader2,
  MessageSquare,
  Plus,
  Search,
  Send,
  Sparkles,
  TextQuote,
} from "lucide-react";
import ReactMarkdown from "react-markdown";
import "./styles.css";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:5000/api";

function loadIndexedDocuments() {
  try {
    const savedDocuments = localStorage.getItem("indexedDocuments");
    return savedDocuments ? JSON.parse(savedDocuments) : [];
  } catch {
    return [];
  }
}

function loadAuthUser() {
  try {
    const savedUser = localStorage.getItem("authUser");
    return savedUser ? JSON.parse(savedUser) : null;
  } catch {
    return null;
  }
}

function getSourceUrl(source) {
  const staticBaseUrl = API_URL.replace(/\/api$/, "");
  const fileUrl = source.file_url
    ? `${staticBaseUrl}${source.file_url}`
    : `${staticBaseUrl}/static/uploads/${encodeURIComponent(source.source)}`;
  if (source.source?.toLowerCase().endsWith(".pdf") && source.page_number) {
    return `${fileUrl}#page=${source.page_number}`;
  }
  return fileUrl;
}

function LandingPage() {
  return (
    <main className="landing-page">
      <section className="landing-hero">
        <div className="landing-hero-inner">
          <p className="landing-eyebrow">Local AI knowledge search</p>
          <h1>AI Enterprise Knowledge Assistant</h1>
          <p className="landing-subtitle">
            Upload documents, ask questions, get instant answers
          </p>
          <a className="primary-link" href="/login">
            Get Started
          </a>
        </div>
      </section>

      <section className="landing-features" aria-label="Features">
        <div className="section-heading">
          <p className="landing-eyebrow">Features</p>
          <h2>Everything needed for grounded document Q&A</h2>
        </div>
        <div className="feature-grid">
          <article className="feature-card">
            <FileText size={28} />
            <h3>Document upload</h3>
            <p>Index PDF, TXT, and DOCX files into a searchable local knowledge base.</p>
          </article>
          <article className="feature-card">
            <Search size={28} />
            <h3>Semantic search</h3>
            <p>Retrieve the most relevant chunks using embeddings and ChromaDB.</p>
          </article>
          <article className="feature-card">
            <Sparkles size={28} />
            <h3>AI-powered answers</h3>
            <p>Generate concise answers from your documents with a local Ollama model.</p>
          </article>
          <article className="feature-card">
            <TextQuote size={28} />
            <h3>Source citations</h3>
            <p>Inspect source snippets behind every answer for quick verification.</p>
          </article>
        </div>
      </section>

      <footer className="landing-footer">
        <Brain size={18} />
        <span>AI Enterprise Knowledge Assistant</span>
      </footer>
    </main>
  );
}

function LoginPage({ onLogin }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  function submitLogin(event) {
    event.preventDefault();
    const user = { email, name: email.split("@")[0] || "User" };
    localStorage.setItem("authUser", JSON.stringify(user));
    onLogin(user);
    window.location.href = "/app";
  }

  return (
    <main className="auth-page">
      <section className="auth-panel">
        <p className="landing-eyebrow">Welcome back</p>
        <h1>Login</h1>
        <form className="auth-form" onSubmit={submitLogin}>
          <label>
            Email
            <input
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              required
            />
          </label>
          <label>
            Password
            <input
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              required
            />
          </label>
          <button type="submit">Login</button>
        </form>
        <p className="auth-link">
          Don't have an account? <a href="/signup">Sign up</a>
        </p>
      </section>
    </main>
  );
}

function SignupPage({ onLogin }) {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  function submitSignup(event) {
    event.preventDefault();
    const user = { name, email };
    localStorage.setItem("authUser", JSON.stringify(user));
    onLogin(user);
    window.location.href = "/app";
  }

  return (
    <main className="auth-page">
      <section className="auth-panel">
        <p className="landing-eyebrow">Create access</p>
        <h1>Sign up</h1>
        <form className="auth-form" onSubmit={submitSignup}>
          <label>
            Name
            <input
              type="text"
              value={name}
              onChange={(event) => setName(event.target.value)}
              required
            />
          </label>
          <label>
            Email
            <input
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              required
            />
          </label>
          <label>
            Password
            <input
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              required
            />
          </label>
          <button type="submit">Register</button>
        </form>
        <p className="auth-link">
          Already have an account? <a href="/login">Login</a>
        </p>
      </section>
    </main>
  );
}

function ChatApp() {
  const [file, setFile] = useState(null);
  const [uploadStatus, setUploadStatus] = useState("");
  const [question, setQuestion] = useState("");
  const [topK, setTopK] = useState(3);
  const [documents, setDocuments] = useState(loadIndexedDocuments);
  const [conversations, setConversations] = useState([]);
  const [activeConversationId, setActiveConversationId] = useState(null);
  const [messagesByConversation, setMessagesByConversation] = useState({});
  const [selectedDocumentsByConversation, setSelectedDocumentsByConversation] = useState({});
  const [messages, setMessages] = useState([]);
  const [isUploading, setIsUploading] = useState(false);
  const [isAnswering, setIsAnswering] = useState(false);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    loadConversations();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isAnswering]);

  async function loadConversations() {
    try {
      const response = await fetch(`${API_URL}/conversations`);
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Could not load conversations");
      setConversations(data.conversations || []);
      if (data.conversations?.length > 0) {
        await switchConversation(data.conversations[0].id);
      } else {
        await createNewConversation();
      }
    } catch (error) {
      setMessages([{ role: "assistant", content: error.message, sources: [] }]);
    }
  }

  async function createNewConversation() {
    const response = await fetch(`${API_URL}/conversations`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
    });
    const createdConversation = await response.json();
    if (!response.ok) {
      throw new Error(createdConversation.error || "Could not create conversation");
    }

      const conversation = {
      id: createdConversation.id,
      title: "New Conversation",
      messages: [],
      selected_document: null,
    };
    setConversations((current) => [conversation, ...current]);
    setActiveConversationId(conversation.id);
    setMessagesByConversation((current) => ({
      ...current,
      [conversation.id]: [],
    }));
    setSelectedDocumentsByConversation((current) => ({
      ...current,
      [conversation.id]: "",
    }));
    setMessages([]);
    return conversation;
  }

  async function switchConversation(conversationId) {
    const response = await fetch(`${API_URL}/conversations/${conversationId}`);
    const conversation = await response.json();
    if (!response.ok) throw new Error(conversation.error || "Could not load conversation");
    const cachedMessages = messagesByConversation[conversation.id];
    const nextMessages = cachedMessages || conversation.messages || [];
    setActiveConversationId(conversation.id);
    setMessages(nextMessages);
    setMessagesByConversation((current) => ({
      ...current,
      [conversation.id]: nextMessages,
    }));
    setSelectedDocumentsByConversation((current) => ({
      ...current,
      [conversation.id]: conversation.selected_document || "",
    }));
  }

  function syncConversationList(updatedConversation) {
    setConversations((current) => {
      const summary = {
        id: updatedConversation.conversation_id,
        title: updatedConversation.title,
        selected_document: updatedConversation.selected_document || null,
      };
      const others = current.filter(
        (conversation) => conversation.id !== updatedConversation.conversation_id,
      );
      return [summary, ...others];
    });
  }

  function saveConversationMessages(conversationId, nextMessages) {
    setMessagesByConversation((current) => {
      return {
        ...current,
        [conversationId]: nextMessages,
      };
    });
    setMessages(nextMessages);
  }

  function rememberDocument(source) {
    setDocuments((current) => {
      const nextDocuments = current.includes(source) ? current : [...current, source];
      localStorage.setItem("indexedDocuments", JSON.stringify(nextDocuments));
      return nextDocuments;
    });
    if (activeConversationId) {
      updateConversationDocument(source);
    }
  }

  async function updateConversationDocument(document) {
    if (!activeConversationId) return;

    setSelectedDocumentsByConversation((current) => ({
      ...current,
      [activeConversationId]: document,
    }));

    const response = await fetch(
      `${API_URL}/conversations/${activeConversationId}/set-document`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ document }),
      },
    );
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "Could not update active document");
    }

    setConversations((current) =>
      current.map((conversation) =>
        conversation.id === activeConversationId
          ? { ...conversation, selected_document: data.selected_document }
          : conversation,
      ),
    );
  }

  async function uploadDocument(event) {
    event.preventDefault();
    if (!file) return;

    setIsUploading(true);
    setUploadStatus("");

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch(`${API_URL}/upload`, {
        method: "POST",
        body: formData,
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Upload failed");
      setUploadStatus(`Indexed ${data.chunks} chunks from ${data.source}`);
      rememberDocument(data.source);
      setFile(null);
      event.target.reset();
    } catch (error) {
      setUploadStatus(error.message);
    } finally {
      setIsUploading(false);
    }
  }

  async function askQuestion(event) {
    event.preventDefault();
    const cleanQuestion = question.trim();
    if (!cleanQuestion) return;

    setQuestion("");
    setIsAnswering(true);
    let conversationId = activeConversationId;

    if (!conversationId) {
      const conversation = await createNewConversation();
      conversationId = conversation.id;
    }

    const userMessage = { role: "user", content: cleanQuestion };
    const optimisticMessages = [
      ...(messagesByConversation[conversationId] || messages),
      userMessage,
    ];
    saveConversationMessages(conversationId, optimisticMessages);

    try {
      const response = await fetch(`${API_URL}/conversations/${conversationId}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: cleanQuestion,
          top_k: topK,
        }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Chat request failed");
      const assistantMessage = {
        role: "assistant",
        content: data.response,
        sources: data.sources || [],
      };
      saveConversationMessages(conversationId, [
        ...optimisticMessages,
        assistantMessage,
      ]);
      syncConversationList(data);
    } catch (error) {
      saveConversationMessages(conversationId, [
        ...optimisticMessages,
        { role: "assistant", content: error.message, sources: [] },
      ]);
    } finally {
      setIsAnswering(false);
    }
  }

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <div>
          <p className="eyebrow">Local RAG</p>
          <h1>Enterprise Knowledge Assistant</h1>
        </div>

        <section className="chat-history">
          <button className="new-chat-button" type="button" onClick={createNewConversation}>
            <Plus size={18} />
            New Chat
          </button>
          <div className="conversation-list">
            {conversations.map((conversation) => (
              <button
                className={`conversation-item ${
                  conversation.id === activeConversationId ? "active" : ""
                }`}
                key={conversation.id}
                type="button"
                onClick={() => switchConversation(conversation.id)}
              >
                <MessageSquare size={16} />
                <span>{conversation.title}</span>
              </button>
            ))}
          </div>
        </section>

        <form className="upload-panel" onSubmit={uploadDocument}>
          <label htmlFor="file-upload">Upload knowledge</label>
          <input
            id="file-upload"
            type="file"
            accept=".pdf,.txt,.docx"
            onChange={(event) => setFile(event.target.files?.[0] || null)}
          />
          <button type="submit" disabled={!file || isUploading}>
            {isUploading ? <Loader2 className="spin" size={18} /> : <FileUp size={18} />}
            Index document
          </button>
          {uploadStatus && <p className="status">{uploadStatus}</p>}
        </form>

        <label className="document-control">
          Active document
          <select
            value={selectedDocumentsByConversation[activeConversationId] || ""}
            onChange={(event) => updateConversationDocument(event.target.value)}
          >
            <option value="">All documents</option>
            {documents.map((document) => (
              <option key={document} value={document}>
                {document}
              </option>
            ))}
          </select>
        </label>

        <label className="top-k-control">
          Retrieved chunks
          <input
            type="number"
            min="1"
            max="10"
            value={topK}
            onChange={(event) => setTopK(Number(event.target.value))}
          />
        </label>
      </aside>

      <section className="chat-panel">
        <div className="messages">
          {messages.length === 0 && (
            <div className="empty-state">
              Upload documents, then ask a question grounded in your indexed knowledge base.
            </div>
          )}

          {messages.map((message, index) => (
            <article key={index} className={`message ${message.role}`}>
              {message.role === "assistant" ? (
                <div className="markdown-content">
                  <ReactMarkdown>{message.content}</ReactMarkdown>
                </div>
              ) : (
                <p>{message.content}</p>
              )}
              {message.sources?.length > 0 && (
                <div className="sources">
                  <h2>Sources</h2>
                  {message.sources.map((source, sourceIndex) => (
                    <a
                      className="source-card"
                      href={getSourceUrl(source)}
                      key={`${source.source}-${source.chunk_index}-${sourceIndex}`}
                      rel="noreferrer"
                      target="_blank"
                    >
                      <div className="source-card-header">
                        <span className="source-filename">{source.source}</span>
                        <span className="source-meta">
                          {source.page_number ? `Page ${source.page_number}` : "Document"}
                          {` - Chunk ${source.chunk_index}`}
                        </span>
                      </div>
                      <p>{source.snippet}</p>
                    </a>
                  ))}
                </div>
              )}
            </article>
          ))}
          {isAnswering && (
            <article className="message assistant loading">
              <Loader2 className="spin" size={18} />
              Thinking with local context...
            </article>
          )}
          <div ref={messagesEndRef} />
        </div>

        <form className="composer" onSubmit={askQuestion}>
          <input
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            placeholder="Ask about the uploaded documents..."
          />
          <button type="submit" disabled={!question.trim() || isAnswering}>
            <Send size={18} />
            Send
          </button>
        </form>
      </section>
    </main>
  );
}

function App() {
  const [authUser, setAuthUser] = useState(loadAuthUser);
  const path = window.location.pathname;

  if (path === "/login") {
    return <LoginPage onLogin={setAuthUser} />;
  }

  if (path === "/signup") {
    return <SignupPage onLogin={setAuthUser} />;
  }

  if (path === "/app") {
    if (!authUser) {
      window.location.replace("/login");
      return null;
    }
    return <ChatApp />;
  }

  return <LandingPage />;
}

createRoot(document.getElementById("root")).render(<App />);
