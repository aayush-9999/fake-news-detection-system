import { useState, useRef } from "react";

const API_BASE = "http://127.0.0.1:8000";

const TABS = [
  { id: "text", label: "Direct Text", icon: "✦" },
  { id: "url", label: "News Article URL", icon: "⬡" },
  { id: "twitter", label: "Twitter / X", icon: "𝕏" },
];

const TWITTER_MODES = [
  { id: "url", label: "Tweet URL" },
  { id: "username", label: "@Username" },
  { id: "search", label: "Search / Hashtag" },
];

function ShieldIcon({ size = 48 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 48 48" fill="none">
      <path d="M24 4L6 12v14c0 10.5 7.7 20.3 18 22.6C35.3 46.3 42 36.5 42 26V12L24 4z" fill="#1a1a2e" stroke="#00d4aa" strokeWidth="2"/>
      <path d="M18 24l4 4 8-8" stroke="#00d4aa" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
  );
}

function ResultCard({ result, onReset }) {
  const isFake = result.prediction === "Fake News";
  const confidence = Math.round(result.confidence * 100);
  const barColor = isFake
    ? `hsl(${Math.round((1 - result.confidence) * 60)}, 90%, 55%)`
    : `hsl(${Math.round(140 + result.confidence * 20)}, 75%, 45%)`;

  return (
    <div style={{
      background: "rgba(255,255,255,0.04)",
      border: `1.5px solid ${isFake ? "rgba(255,80,80,0.4)" : "rgba(0,212,170,0.4)"}`,
      borderRadius: 20,
      padding: "2rem",
      marginTop: "1.5rem",
      animation: "fadeSlideUp 0.4s ease",
    }}>
      <div style={{ display: "flex", alignItems: "center", gap: 16, marginBottom: "1.5rem" }}>
        <div style={{
          width: 56, height: 56, borderRadius: "50%",
          background: isFake ? "rgba(255,80,80,0.15)" : "rgba(0,212,170,0.15)",
          display: "flex", alignItems: "center", justifyContent: "center",
          fontSize: 26,
          border: `1.5px solid ${isFake ? "rgba(255,80,80,0.5)" : "rgba(0,212,170,0.5)"}`,
        }}>
          {isFake ? "⚠" : "✓"}
        </div>
        <div>
          <div style={{
            fontSize: 22, fontWeight: 700,
            color: isFake ? "#ff6b6b" : "#00d4aa",
            letterSpacing: "-0.5px",
          }}>
            {isFake ? "FAKE NEWS DETECTED" : "REAL NEWS"}
          </div>
          <div style={{ fontSize: 13, color: "rgba(255,255,255,0.5)", marginTop: 2 }}>
            {isFake ? "This content appears to be misinformation" : "This content appears to be credible"}
          </div>
        </div>
      </div>

      <div style={{ marginBottom: "1.5rem" }}>
        <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 8 }}>
          <span style={{ fontSize: 12, color: "rgba(255,255,255,0.5)", letterSpacing: 1, textTransform: "uppercase" }}>Confidence Score</span>
          <span style={{ fontSize: 13, fontWeight: 600, color: "rgba(255,255,255,0.9)" }}>{confidence}%</span>
        </div>
        <div style={{ height: 8, background: "rgba(255,255,255,0.08)", borderRadius: 99, overflow: "hidden" }}>
          <div style={{
            height: "100%", width: `${confidence}%`,
            background: barColor,
            borderRadius: 99,
            transition: "width 0.8s cubic-bezier(0.16,1,0.3,1)",
          }} />
        </div>
      </div>

      {result.text_preview && (
        <div style={{
          background: "rgba(255,255,255,0.04)",
          border: "0.5px solid rgba(255,255,255,0.1)",
          borderRadius: 12,
          padding: "0.875rem 1rem",
          marginBottom: "1.5rem",
        }}>
          <div style={{ fontSize: 11, color: "rgba(255,255,255,0.4)", letterSpacing: 1, textTransform: "uppercase", marginBottom: 6 }}>Analyzed Content</div>
          <div style={{ fontSize: 13, color: "rgba(255,255,255,0.65)", lineHeight: 1.6 }}>
            {result.text_preview}
          </div>
        </div>
      )}

      <button onClick={onReset} style={{
        width: "100%", padding: "0.75rem",
        background: "transparent",
        border: "1px solid rgba(255,255,255,0.15)",
        borderRadius: 12, color: "rgba(255,255,255,0.7)",
        fontSize: 14, cursor: "pointer", letterSpacing: 0.3,
        transition: "all 0.2s",
      }}
        onMouseEnter={e => e.target.style.borderColor = "rgba(255,255,255,0.35)"}
        onMouseLeave={e => e.target.style.borderColor = "rgba(255,255,255,0.15)"}
      >
        ← Analyze Another
      </button>
    </div>
  );
}

function LoadingDots() {
  return (
    <span style={{ display: "inline-flex", gap: 4, alignItems: "center" }}>
      {[0, 1, 2].map(i => (
        <span key={i} style={{
          width: 6, height: 6, borderRadius: "50%",
          background: "#00d4aa",
          animation: `bounce 1.2s ease-in-out ${i * 0.2}s infinite`,
          display: "inline-block",
        }} />
      ))}
    </span>
  );
}

export default function App() {
  const [activeTab, setActiveTab] = useState("text");
  const [text, setText] = useState("");
  const [url, setUrl] = useState("");
  const [twitterMode, setTwitterMode] = useState("url");
  const [twitterInput, setTwitterInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const getPlaceholder = () => {
    if (twitterMode === "url") return "https://x.com/user/status/1234567890";
    if (twitterMode === "username") return "@narendramodi";
    return "#FakeNews or india pakistan ceasefire";
  };

  const getTwitterValue = () => {
    if (twitterMode === "username" && !twitterInput.startsWith("@") && twitterInput) {
      return "@" + twitterInput;
    }
    return twitterInput;
  };

  const handleSubmit = async () => {
    setError("");
    setResult(null);
    setLoading(true);

    try {
      let endpoint = "";
      let body = {};

      if (activeTab === "text") {
        if (!text.trim() || text.trim().length < 20) {
          setError("Please enter at least 20 characters of news text.");
          setLoading(false);
          return;
        }
        endpoint = "/predict-text";
        body = { text };
      } else if (activeTab === "url") {
        if (!url.trim()) {
          setError("Please enter a news article URL.");
          setLoading(false);
          return;
        }
        endpoint = "/predict-url";
        body = { url };
      } else {
        const val = getTwitterValue();
        if (!val.trim()) {
          setError("Please enter a tweet URL, username, or search query.");
          setLoading(false);
          return;
        }
        endpoint = "/predict-twitter";
        body = { input: val };
      }

      const res = await fetch(`${API_BASE}${endpoint}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });

      const data = await res.json();

      if (!res.ok) {
        setError(data.detail || "Something went wrong. Please try again.");
      } else {
        setResult(data);
      }
    } catch {
      setError("Cannot connect to the API. Make sure FastAPI is running at localhost:8000.");
    }

    setLoading(false);
  };

  const resetResult = () => {
    setResult(null);
    setError("");
    setText("");
    setUrl("");
    setTwitterInput("");
  };

  return (
    <>
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
          min-height: 100vh;
          background: #0a0a14;
          font-family: 'DM Sans', sans-serif;
          color: #fff;
        }
        @keyframes fadeSlideUp {
          from { opacity: 0; transform: translateY(16px); }
          to { opacity: 1; transform: translateY(0); }
        }
        @keyframes bounce {
          0%, 80%, 100% { transform: scale(0.6); opacity: 0.4; }
          40% { transform: scale(1); opacity: 1; }
        }
        @keyframes pulse {
          0%, 100% { opacity: 0.6; }
          50% { opacity: 1; }
        }
        textarea:focus, input:focus { outline: none; }
        ::placeholder { color: rgba(255,255,255,0.25); }
        ::-webkit-scrollbar { width: 4px; }
        ::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 4px; }
      `}</style>

      <div style={{
        minHeight: "100vh",
        background: "radial-gradient(ellipse 80% 60% at 50% -10%, rgba(0,212,170,0.08) 0%, transparent 70%), #0a0a14",
        padding: "2rem 1rem",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
      }}>

        <div style={{ maxWidth: 660, width: "100%", animation: "fadeSlideUp 0.5s ease" }}>

          {/* Header */}
          <div style={{ textAlign: "center", marginBottom: "2.5rem" }}>
            <div style={{ display: "flex", justifyContent: "center", marginBottom: "1rem" }}>
              <ShieldIcon size={52} />
            </div>
            <h1 style={{
              fontFamily: "Syne, sans-serif",
              fontSize: "clamp(28px, 5vw, 42px)",
              fontWeight: 800,
              letterSpacing: "-1.5px",
              background: "linear-gradient(135deg, #fff 30%, #00d4aa 100%)",
              WebkitBackgroundClip: "text",
              WebkitTextFillColor: "transparent",
              marginBottom: "0.5rem",
            }}>
              Fake News Detector
            </h1>
            <p style={{ color: "rgba(255,255,255,0.45)", fontSize: 15, letterSpacing: 0.2 }}>
              AI-powered misinformation detection — text, articles & tweets
            </p>
          </div>

          {/* Stats Bar */}
          <div style={{
            display: "grid", gridTemplateColumns: "repeat(3,1fr)",
            gap: 12, marginBottom: "2rem",
          }}>
            {[
              { label: "Model", value: "DistilBERT" },
              { label: "Accuracy", value: "94.2%" },
              { label: "Sources", value: "97K+" },
            ].map(s => (
              <div key={s.label} style={{
                background: "rgba(255,255,255,0.04)",
                border: "0.5px solid rgba(255,255,255,0.08)",
                borderRadius: 12, padding: "0.75rem 1rem", textAlign: "center",
              }}>
                <div style={{ fontSize: 16, fontWeight: 600, color: "#00d4aa", fontFamily: "Syne, sans-serif" }}>{s.value}</div>
                <div style={{ fontSize: 11, color: "rgba(255,255,255,0.4)", marginTop: 2, letterSpacing: 0.5 }}>{s.label}</div>
              </div>
            ))}
          </div>

          {/* Main Card */}
          <div style={{
            background: "rgba(255,255,255,0.04)",
            border: "0.5px solid rgba(255,255,255,0.1)",
            borderRadius: 24,
            padding: "1.75rem",
            backdropFilter: "blur(12px)",
          }}>

            {/* Tabs */}
            <div style={{
              display: "flex", gap: 6,
              background: "rgba(255,255,255,0.05)",
              borderRadius: 14, padding: 5,
              marginBottom: "1.75rem",
            }}>
              {TABS.map(tab => (
                <button key={tab.id} onClick={() => { setActiveTab(tab.id); setResult(null); setError(""); }}
                  style={{
                    flex: 1, padding: "0.6rem 0.5rem",
                    borderRadius: 10, border: "none", cursor: "pointer",
                    fontSize: 13, fontWeight: 500,
                    fontFamily: "DM Sans, sans-serif",
                    transition: "all 0.2s",
                    background: activeTab === tab.id ? "rgba(0,212,170,0.15)" : "transparent",
                    color: activeTab === tab.id ? "#00d4aa" : "rgba(255,255,255,0.45)",
                    borderColor: activeTab === tab.id ? "rgba(0,212,170,0.3)" : "transparent",
                    borderWidth: activeTab === tab.id ? "0.5px" : 0,
                    borderStyle: "solid",
                  }}>
                  <span style={{ marginRight: 5, fontSize: 12 }}>{tab.icon}</span>
                  {tab.label}
                </button>
              ))}
            </div>

            {!result ? (
              <>
                {/* Text Tab */}
                {activeTab === "text" && (
                  <div>
                    <label style={{ fontSize: 12, color: "rgba(255,255,255,0.45)", letterSpacing: 1, textTransform: "uppercase", display: "block", marginBottom: 10 }}>
                      News Text or Headline
                    </label>
                    <textarea
                      value={text}
                      onChange={e => setText(e.target.value)}
                      placeholder="Paste news content, article text, or headline here..."
                      rows={6}
                      style={{
                        width: "100%", background: "rgba(255,255,255,0.05)",
                        border: "0.5px solid rgba(255,255,255,0.12)",
                        borderRadius: 14, padding: "1rem",
                        color: "#fff", fontSize: 14, lineHeight: 1.7,
                        resize: "vertical", fontFamily: "DM Sans, sans-serif",
                        transition: "border-color 0.2s",
                      }}
                      onFocus={e => e.target.style.borderColor = "rgba(0,212,170,0.4)"}
                      onBlur={e => e.target.style.borderColor = "rgba(255,255,255,0.12)"}
                    />
                    <div style={{ display: "flex", justifyContent: "space-between", marginTop: 8 }}>
                      <span style={{ fontSize: 12, color: "rgba(255,255,255,0.3)" }}>
                        Minimum 20 characters required
                      </span>
                      <span style={{ fontSize: 12, color: text.length > 4800 ? "#ff6b6b" : "rgba(255,255,255,0.3)" }}>
                        {text.length} / 5000
                      </span>
                    </div>
                  </div>
                )}

                {/* URL Tab */}
                {activeTab === "url" && (
                  <div>
                    <label style={{ fontSize: 12, color: "rgba(255,255,255,0.45)", letterSpacing: 1, textTransform: "uppercase", display: "block", marginBottom: 10 }}>
                      News Article URL
                    </label>
                    <div style={{ position: "relative" }}>
                      <span style={{
                        position: "absolute", left: 14, top: "50%", transform: "translateY(-50%)",
                        color: "rgba(255,255,255,0.25)", fontSize: 15,
                      }}>⬡</span>
                      <input
                        type="url"
                        value={url}
                        onChange={e => setUrl(e.target.value)}
                        placeholder="https://www.thehindu.com/news/article..."
                        style={{
                          width: "100%",
                          background: "rgba(255,255,255,0.05)",
                          border: "0.5px solid rgba(255,255,255,0.12)",
                          borderRadius: 14, padding: "0.875rem 1rem 0.875rem 2.5rem",
                          color: "#fff", fontSize: 14,
                          fontFamily: "DM Sans, sans-serif",
                          transition: "border-color 0.2s",
                        }}
                        onFocus={e => e.target.style.borderColor = "rgba(0,212,170,0.4)"}
                        onBlur={e => e.target.style.borderColor = "rgba(255,255,255,0.12)"}
                      />
                    </div>
                    <div style={{ marginTop: "1rem" }}>
                      <div style={{ fontSize: 12, color: "rgba(255,255,255,0.35)", marginBottom: 8 }}>Works with:</div>
                      <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                        {["thehindu.com", "aljazeera.com", "bbc.com", "reuters.com", "ndtv.com", "timesofindia.com"].map(site => (
                          <span key={site} style={{
                            fontSize: 11, padding: "3px 8px",
                            background: "rgba(0,212,170,0.08)",
                            border: "0.5px solid rgba(0,212,170,0.2)",
                            borderRadius: 6, color: "rgba(0,212,170,0.8)",
                          }}>{site}</span>
                        ))}
                      </div>
                    </div>
                  </div>
                )}

                {/* Twitter Tab */}
                {activeTab === "twitter" && (
                  <div>
                    {/* Twitter Mode Selector */}
                    <div style={{ display: "flex", gap: 6, marginBottom: "1.25rem" }}>
                      {TWITTER_MODES.map(m => (
                        <button key={m.id} onClick={() => { setTwitterMode(m.id); setTwitterInput(""); }}
                          style={{
                            flex: 1, padding: "0.5rem",
                            borderRadius: 10, border: "0.5px solid",
                            cursor: "pointer", fontSize: 12,
                            fontFamily: "DM Sans, sans-serif",
                            transition: "all 0.2s",
                            background: twitterMode === m.id ? "rgba(29,161,242,0.15)" : "transparent",
                            borderColor: twitterMode === m.id ? "rgba(29,161,242,0.4)" : "rgba(255,255,255,0.1)",
                            color: twitterMode === m.id ? "#1da1f2" : "rgba(255,255,255,0.45)",
                          }}>
                          {m.label}
                        </button>
                      ))}
                    </div>

                    <label style={{ fontSize: 12, color: "rgba(255,255,255,0.45)", letterSpacing: 1, textTransform: "uppercase", display: "block", marginBottom: 10 }}>
                      {twitterMode === "url" ? "Tweet URL" : twitterMode === "username" ? "Twitter Username" : "Search Query or Hashtag"}
                    </label>

                    <div style={{ position: "relative" }}>
                      <span style={{
                        position: "absolute", left: 14, top: "50%", transform: "translateY(-50%)",
                        color: "rgba(29,161,242,0.5)", fontSize: 14, fontWeight: 700,
                        fontFamily: "Syne, sans-serif",
                      }}>𝕏</span>
                      <input
                        type="text"
                        value={twitterInput}
                        onChange={e => setTwitterInput(e.target.value)}
                        placeholder={getPlaceholder()}
                        style={{
                          width: "100%",
                          background: "rgba(255,255,255,0.05)",
                          border: "0.5px solid rgba(255,255,255,0.12)",
                          borderRadius: 14, padding: "0.875rem 1rem 0.875rem 2.5rem",
                          color: "#fff", fontSize: 14,
                          fontFamily: "DM Sans, sans-serif",
                          transition: "border-color 0.2s",
                        }}
                        onFocus={e => e.target.style.borderColor = "rgba(29,161,242,0.4)"}
                        onBlur={e => e.target.style.borderColor = "rgba(255,255,255,0.12)"}
                      />
                    </div>

                    <div style={{
                      marginTop: "1rem",
                      background: "rgba(29,161,242,0.06)",
                      border: "0.5px solid rgba(29,161,242,0.15)",
                      borderRadius: 10, padding: "0.75rem 1rem",
                    }}>
                      <div style={{ fontSize: 12, color: "rgba(29,161,242,0.8)", marginBottom: 4, fontWeight: 500 }}>
                        {twitterMode === "url" && "Paste the full tweet URL from x.com or twitter.com"}
                        {twitterMode === "username" && "Enter username with or without @ — fetches latest 20 tweets"}
                        {twitterMode === "search" && "Supports hashtags, keywords, and advanced operators"}
                      </div>
                      <div style={{ fontSize: 11, color: "rgba(255,255,255,0.3)" }}>
                        {twitterMode === "url" && "Example: https://x.com/elonmusk/status/1234567890"}
                        {twitterMode === "username" && "Example: @narendramodi or narendramodi"}
                        {twitterMode === "search" && "Example: #FakeNews OR india pakistan ceasefire"}
                      </div>
                    </div>
                  </div>
                )}

                {/* Error */}
                {error && (
                  <div style={{
                    marginTop: "1rem",
                    background: "rgba(255,80,80,0.08)",
                    border: "0.5px solid rgba(255,80,80,0.3)",
                    borderRadius: 10, padding: "0.75rem 1rem",
                    fontSize: 13, color: "#ff8080",
                  }}>
                    ⚠ {error}
                  </div>
                )}

                {/* Submit Button */}
                <button
                  onClick={handleSubmit}
                  disabled={loading}
                  style={{
                    width: "100%", marginTop: "1.25rem",
                    padding: "0.9rem",
                    background: loading ? "rgba(0,212,170,0.1)" : "rgba(0,212,170,0.15)",
                    border: "1px solid rgba(0,212,170,0.4)",
                    borderRadius: 14, color: "#00d4aa",
                    fontSize: 15, fontWeight: 600,
                    fontFamily: "Syne, sans-serif",
                    cursor: loading ? "not-allowed" : "pointer",
                    letterSpacing: 0.5,
                    transition: "all 0.2s",
                    display: "flex", alignItems: "center", justifyContent: "center", gap: 10,
                  }}
                  onMouseEnter={e => { if (!loading) e.target.style.background = "rgba(0,212,170,0.25)"; }}
                  onMouseLeave={e => { if (!loading) e.target.style.background = "rgba(0,212,170,0.15)"; }}
                >
                  {loading ? (
                    <><LoadingDots /><span>Analyzing...</span></>
                  ) : (
                    <>
                      <span>Analyze Now</span>
                      <span style={{ fontSize: 16 }}>→</span>
                    </>
                  )}
                </button>
              </>
            ) : (
              <ResultCard result={result} onReset={resetResult} />
            )}
          </div>

          {/* Footer */}
          <div style={{ textAlign: "center", marginTop: "2rem" }}>
            <p style={{ fontSize: 12, color: "rgba(255,255,255,0.2)", letterSpacing: 0.5 }}>
              Powered by DistilBERT · FastAPI · React
            </p>
          </div>
        </div>
      </div>
    </>
  );
}