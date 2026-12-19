import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'
const API_TOKEN = import.meta.env.VITE_API_TOKEN || ''
if (API_TOKEN) axios.defaults.headers.common['X-Peacock-Token'] = API_TOKEN

const starterMessages = [
  {
    id: 'welcome',
    role: 'assistant',
    text:
      'مرحباً بك في Peacock Codex V2. اكتب طلبك وسأتعامل معه كمحادثة أو مشروع أو كود قابل للتعديل داخل مساحة العمل.',
  },
]

function detectCode(text) {
  const match = text.match(/```(?:\w+)?\n([\s\S]*?)```/)
  if (match) return match[1].trim()
  const markers = ['def ', 'class ', 'import ', '<html', '<!doctype', 'function ', 'const ', 'let ']
  return markers.some((marker) => text.toLowerCase().includes(marker)) ? text : ''
}

function App() {
  const [messages, setMessages] = useState(starterMessages)
  const [input, setInput] = useState('')
  const [isSending, setIsSending] = useState(false)
  const [activeModel, setActiveModel] = useState('')
  const [availableModels, setAvailableModels] = useState([])
  const [savedProviders, setSavedProviders] = useState([])
  const [activeSessionId, setActiveSessionId] = useState(() => crypto.randomUUID())
  const [sessions, setSessions] = useState([])
  const [showSessions, setShowSessions] = useState(false)
  const [fileStatus, setFileStatus] = useState('جاهز')
  const [showActions, setShowActions] = useState(false)
  const [providerDraft, setProviderDraft] = useState({
    mediaType: 'image',
    providerId: '',
    endpoint: '',
    responseFormat: 'url_or_base64',
    apiKeyEnv: '',
  })
  const fileInputRef = useRef(null)
  const cameraInputRef = useRef(null)
  const longPressRef = useRef(null)
  const suppressClickRef = useRef(false)

  const loadSessions = useCallback(async () => {
    try {
      const { data } = await axios.get(`${API_URL}/memory/sessions`)
      setSessions(data.sessions || [])
    } catch {
      setSessions((items) => items.length ? items : [{ id: activeSessionId, title: 'محادثة جديدة' }])
    }
  }, [activeSessionId])

  useEffect(() => {
    loadSessions()
  }, [loadSessions])

  useEffect(() => {
    async function loadModels() {
      try {
        const { data } = await axios.get(`${API_URL}/models`)
        const models = data.models || []
        setAvailableModels(models)
        setActiveModel(data.active?.model || models[0] || '')
      } catch {
        setAvailableModels([])
      }
    }
    loadModels()
    loadProviders()
  }, [])

  async function loadProviders() {
    try {
      const { data } = await axios.get(`${API_URL}/media/providers`)
      const providers = data.providers || data || {}
      const rows = []
      for (const [mediaType, group] of Object.entries(providers)) {
        if (group && typeof group === 'object') {
          for (const providerId of Object.keys(group)) rows.push(`${mediaType}: ${providerId}`)
        }
      }
      setSavedProviders(rows)
    } catch {
      setSavedProviders([])
    }
  }

  const latestCode = useMemo(() => {
    for (let index = messages.length - 1; index >= 0; index -= 1) {
      const code = detectCode(messages[index].text)
      if (code) return code
    }
    return ''
  }, [messages])

  async function sendMessage(event) {
    event.preventDefault()
    const text = input.trim()
    if (!text || isSending) return

    const userMessage = { id: crypto.randomUUID(), role: 'user', text }
    setMessages((items) => [...items, userMessage])
    setInput('')
    setIsSending(true)
    upsertLocalSession(activeSessionId, text.slice(0, 38) || 'محادثة')

    try {
      const { data } = await axios.post(`${API_URL}/chat`, {
        message: text,
        session_id: activeSessionId,
        model: activeModel || undefined,
      })
      const reply = data.response || data.error || 'لم يصل رد من الخادم.'
      setMessages((items) => [
        ...items,
        { id: crypto.randomUUID(), role: 'assistant', text: reply, intent: data.intent, result: data.result },
      ])
      loadSessions()
    } catch (error) {
      const details = error?.message || 'تعذر الاتصال بالخادم'
      setMessages((items) => [
        ...items,
        {
          id: crypto.randomUUID(),
          role: 'assistant',
          text: `تعذر الوصول إلى backend على ${API_URL}. شغل FastAPI ثم حاول مرة أخرى.\n\n${details}`,
        },
      ])
    } finally {
      setIsSending(false)
    }
  }

  async function newChat() {
    const id = crypto.randomUUID()
    setActiveSessionId(id)
    upsertLocalSession(id, 'محادثة جديدة')
    setMessages(starterMessages)
    setInput('')
    try {
      await axios.post(`${API_URL}/memory/sessions`, { session_id: id, title: 'محادثة جديدة' })
      loadSessions()
    } catch {
      setFileStatus('تعذر حفظ الجلسة الجديدة في الباكند')
    }
  }

  async function openSession(sessionId) {
    try {
      const { data } = await axios.get(`${API_URL}/memory/sessions/${sessionId}`)
      setActiveSessionId(sessionId)
      const loaded = (data.messages || []).map((message) => ({
        id: crypto.randomUUID(),
        role: message.role === 'user' ? 'user' : 'assistant',
        text: message.content,
      }))
      setMessages(loaded.length ? loaded : starterMessages)
      setShowSessions(false)
    } catch {
      setFileStatus('تعذر تحميل المحادثة')
    }
  }

  async function deleteSession(sessionId) {
    if (!window.confirm('تحذف المحادثة دي نهائيًا؟')) return
    try {
      const { data } = await axios.delete(`${API_URL}/memory/sessions/${sessionId}`)
      if (data && data.success === false) {
        setFileStatus(data.error || 'تعذر حذف المحادثة')
        return
      }
      setSessions((items) => items.filter((session) => session.id !== sessionId))
      if (sessionId === activeSessionId) newChat()
    } catch {
      setFileStatus('تعذر حذف المحادثة')
    }
  }

  function openSessionGuarded(sessionId) {
    // الضغطة اللي بتيجي بعد الضغط المطول ما تفتحش محادثة اتحذفت
    if (suppressClickRef.current) {
      suppressClickRef.current = false
      return
    }
    openSession(sessionId)
  }

  function upsertLocalSession(id, title) {
    setSessions((items) => {
      const existing = items.find((session) => session.id === id)
      if (existing) return items.map((session) => session.id === id ? { ...session, title } : session)
      return [{ id, title }, ...items]
    })
  }

  function startLongPress(sessionId) {
    longPressRef.current = window.setTimeout(() => {
      suppressClickRef.current = true
      deleteSession(sessionId)
    }, 750)
  }

  function cancelLongPress() {
    if (longPressRef.current) window.clearTimeout(longPressRef.current)
  }

  async function uploadFile(file) {
    if (!file) return
    if (file.size > 25 * 1024 * 1024) {
      setFileStatus('الملف أكبر من حد الرفع (25 ميجا)')
      return
    }
    const form = new FormData()
    form.append('file', file)
    form.append('session_id', activeSessionId)
    setFileStatus('جاري الرفع 0%')

    try {
      const { data } = await axios.post(`${API_URL}/files/upload`, form, {
        headers: { 'Content-Type': 'multipart/form-data' },
        onUploadProgress: (event) => {
          if (event.total) setFileStatus(`جاري الرفع ${Math.round((event.loaded / event.total) * 100)}%`)
        },
      })
      const content = data.content ? `\n\n${data.content.slice(0, 1400)}` : ''
      setMessages((items) => [
        ...items,
        {
          id: crypto.randomUUID(),
          role: 'assistant',
          text: `تم رفع وقراءة الملف: ${data.name || file.name}${content}`,
        },
      ])
      setFileStatus(data.message || 'تم رفع الملف')
    } catch (error) {
      setFileStatus('فشل الرفع')
      setMessages((items) => [
        ...items,
        {
          id: crypto.randomUUID(),
          role: 'assistant',
          text: `تعذر رفع الملف إلى backend.\n\n${error?.message || 'خطأ غير معروف'}`,
        },
      ])
    }
  }

  async function createDocument(kind) {
    const content = messages.map((message) => `${message.role}: ${message.text}`).join('\n\n')
    setFileStatus('جاري الإنشاء')
    try {
      const { data } = await axios.post(`${API_URL}/files/create`, {
        kind,
        title: sessions[0]?.name || 'Peacock Codex Document',
        content,
      })
      setFileStatus(data.success ? data.message : data.error)
      setMessages((items) => [
        ...items,
        {
          id: crypto.randomUUID(),
          role: 'assistant',
          text: data.success ? `تم إنشاء الملف:\n${data.path}` : `تعذر إنشاء الملف:\n${data.error}`,
        },
      ])
    } catch (error) {
      setFileStatus('فشل الإنشاء')
      setMessages((items) => [
        ...items,
        {
          id: crypto.randomUUID(),
          role: 'assistant',
          text: `تعذر الاتصال بواجهة الملفات.\n\n${error?.message || 'خطأ غير معروف'}`,
        },
      ])
    }
  }

  async function saveProvider(event) {
    event.preventDefault()
    if (!providerDraft.providerId.trim() || !providerDraft.endpoint.trim()) {
      setFileStatus('اكتب معرف النموذج والرابط')
      return
    }

    const isImage = providerDraft.mediaType === 'image'
    const payloadTemplate = isImage
      ? { prompt: '{{prompt}}', width: '{{width}}', height: '{{height}}', steps: '{{steps}}' }
      : { prompt: '{{prompt}}', seconds: '{{seconds}}' }

    try {
      const { data } = await axios.post(`${API_URL}/media/providers`, {
        media_type: providerDraft.mediaType,
        provider_id: providerDraft.providerId,
        provider: {
          name: providerDraft.providerId,
          endpoint: providerDraft.endpoint,
          method: 'POST',
          headers: providerDraft.apiKeyEnv.trim()
            ? { Authorization: `Bearer env:${providerDraft.apiKeyEnv.trim()}` }
            : {},
          payload_template: payloadTemplate,
          response_format: providerDraft.responseFormat,
        },
      })
      setFileStatus(data.message || 'تم حفظ النموذج')
      loadProviders()
    } catch (error) {
      setFileStatus(error?.message || 'فشل حفظ النموذج')
    }
  }

  function chooseAction(action) {
    setShowActions(false)
    const prefixes = {
      image: 'ولّد صورة: ',
      video: 'ولّد فيديو: ',
      search: 'ابحث تفصيلياً في الانترنت عن: ',
      document: 'أنشئ ملف Word/PDF/README عن: ',
      app: 'اصنع تطبيقاً أو كوداً لـ: ',
    }
    if (action === 'upload') fileInputRef.current?.click()
    if (action === 'camera') cameraInputRef.current?.click()
    if (prefixes[action]) setInput(prefixes[action])
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <strong>Peacock Codex V2</strong>
          <span>AI workspace</span>
        </div>

        <button className="new-chat" onClick={newChat} type="button">
          + محادثة جديدة
        </button>

        <div className="section-title">المحادثات</div>
        <nav className="session-list" aria-label="المحادثات">
          {sessions.map((session) => (
            <button
              className="session-item"
              key={session.id}
              onClick={() => openSessionGuarded(session.id)}
              onContextMenu={(event) => {
                event.preventDefault()
                deleteSession(session.id)
              }}
              onPointerDown={() => startLongPress(session.id)}
              onPointerLeave={cancelLongPress}
              onPointerUp={cancelLongPress}
              type="button"
            >
              {session.title || session.name || 'محادثة'}
            </button>
          ))}
        </nav>

        <div className="model-box">
          <span>النموذج النشط</span>
          <select
            aria-label="النموذج النشط"
            value={activeModel}
            onChange={(event) => setActiveModel(event.target.value)}
          >
            {availableModels.length === 0 && <option value="">الافتراضي من الإعدادات</option>}
            {availableModels.map((model) => (
              <option key={model} value={model}>{model}</option>
            ))}
          </select>
        </div>
      </aside>

      <main className="workspace">
        <header className="topbar">
          <button aria-label="عرض المحادثات" className="hamburger" onClick={() => setShowSessions((value) => !value)} type="button">
            ☰
          </button>
          <div>
            <h1>المحادثة</h1>
            <p>جلسة نشطة عبر واجهة Peacock Codex V2</p>
          </div>
          <div className="status-pill">{isSending ? 'جاري التفكير' : 'جاهز'}</div>
        </header>

        <section className="content-grid">
          {showSessions && (
            <aside className="sessions-drawer">
              <button className="new-chat drawer-new" onClick={newChat} type="button">+ محادثة جديدة</button>
              {sessions.map((session) => (
                <button
                  className="session-item drawer-session"
                  key={session.id}
                  onClick={() => openSessionGuarded(session.id)}
                  onContextMenu={(event) => {
                    event.preventDefault()
                    deleteSession(session.id)
                  }}
                  onPointerDown={() => startLongPress(session.id)}
                  onPointerLeave={cancelLongPress}
                  onPointerUp={cancelLongPress}
                  type="button"
                >
                  {session.title || 'محادثة'}
                </button>
              ))}
            </aside>
          )}
          <div className="chat-panel">
            <div className="messages">
              {messages.map((message) => (
                <article className={`message ${message.role}`} key={message.id}>
                  <div className="message-author">{message.role === 'user' ? 'أنت' : 'Peacock Codex V2'}</div>
                  <p>{message.text}</p>
                  {message.intent === 'image' && (message.result?.url || message.result?.path) && (
                    <img alt="صورة مولدة" src={message.result.url || message.result.path} style={{ maxWidth: '100%' }} />
                  )}
                  {message.intent === 'video' && (message.result?.url || message.result?.path) && (
                    <video controls src={message.result.url || message.result.path} style={{ maxWidth: '100%' }} />
                  )}
                  {message.intent === 'search' && Array.isArray(message.result?.results) && (
                    <ul>
                      {message.result.results.slice(0, 5).map((item, index) => (
                        <li key={index}>
                          <a href={item.url || item.link} target="_blank" rel="noreferrer">
                            {item.title || item.url || item.link}
                          </a>
                        </li>
                      ))}
                    </ul>
                  )}
                </article>
              ))}
              {isSending && (
                <article className="message assistant thinking">
                  <div className="message-author">PeacockAI</div>
                  <p>جاري تجهيز الرد...</p>
                </article>
              )}
            </div>

            <form className="composer" onSubmit={sendMessage}>
              <button
                className="attach-button"
                onClick={() => setShowActions((value) => !value)}
                type="button"
                aria-label="أدوات Peacock Codex V2"
                title="أدوات Peacock Codex V2"
              >
                +
              </button>
              {showActions && (
                <div className="action-menu">
                  <button onClick={() => chooseAction('upload')} type="button">رفع صورة أو ملف</button>
                  <button onClick={() => chooseAction('camera')} type="button">فتح الكاميرا</button>
                  <button onClick={() => chooseAction('image')} type="button">توليد صورة</button>
                  <button onClick={() => chooseAction('video')} type="button">توليد فيديو</button>
                  <button onClick={() => chooseAction('search')} type="button">بحث تفصيلي</button>
                  <button onClick={() => chooseAction('document')} type="button">إنشاء ملف</button>
                  <button onClick={() => chooseAction('app')} type="button">صناعة تطبيق</button>
                </div>
              )}
              <input
                hidden
                ref={fileInputRef}
                type="file"
                onChange={(event) => { uploadFile(event.target.files?.[0]); event.target.value = '' }}
              />
              <input
                accept="image/*"
                capture="environment"
                hidden
                ref={cameraInputRef}
                type="file"
                onChange={(event) => { uploadFile(event.target.files?.[0]); event.target.value = '' }}
              />
              <textarea
                aria-label="رسالتك"
                value={input}
                onChange={(event) => setInput(event.target.value)}
                placeholder="اكتب طلبك هنا..."
                rows={2}
              />
              <button aria-label="إرسال" disabled={isSending || !input.trim()} type="submit">
                ↑
              </button>
            </form>
          </div>

          <aside className="inspector">
            <div className="inspector-header">
              <h2>محرر سريع</h2>
              <span>{fileStatus}</span>
            </div>
            <pre>{latestCode || 'أي كود ينتجه النموذج سيظهر هنا للمراجعة السريعة.'}</pre>

            <div className="tool-strip">
              <button onClick={() => createDocument('readme')} type="button">README</button>
              <button onClick={() => createDocument('word')} type="button">Word</button>
              <button onClick={() => createDocument('powerpoint')} type="button">PowerPoint</button>
              <button onClick={() => createDocument('pdf')} type="button">PDF</button>
            </div>

            <form className="provider-form" onSubmit={saveProvider}>
              <h3>إضافة نموذج API</h3>
              <select
                value={providerDraft.mediaType}
                onChange={(event) => setProviderDraft((value) => ({ ...value, mediaType: event.target.value }))}
              >
                <option value="image">صور</option>
                <option value="video">فيديو</option>
              </select>
              <input
                value={providerDraft.providerId}
                onChange={(event) => setProviderDraft((value) => ({ ...value, providerId: event.target.value }))}
                placeholder="provider_id"
              />
              <input
                value={providerDraft.endpoint}
                onChange={(event) => setProviderDraft((value) => ({ ...value, endpoint: event.target.value }))}
                placeholder="API endpoint"
              />
              <select
                value={providerDraft.responseFormat}
                onChange={(event) => setProviderDraft((value) => ({ ...value, responseFormat: event.target.value }))}
              >
                <option value="url_or_base64">URL/Base64</option>
                <option value="automatic1111">Stable Diffusion WebUI</option>
              </select>
              <input
                aria-label="اسم متغير البيئة لمفتاح API"
                value={providerDraft.apiKeyEnv}
                onChange={(event) => setProviderDraft((value) => ({ ...value, apiKeyEnv: event.target.value }))}
                placeholder="API key env var (مثال: OPENROUTER_API_KEY)"
              />
              <button type="submit">حفظ النموذج</button>
              {savedProviders.length > 0 && (
                <ul aria-label="المزودون المحفوظون">
                  {savedProviders.map((row) => <li key={row}>{row}</li>)}
                </ul>
              )}
            </form>
          </aside>
        </section>
      </main>
    </div>
  )
}

export default App
