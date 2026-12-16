(function () {
  "use strict";

  const languages = new Map([
    ["en", "English"],
    ["hi", "Hindi"],
    ["ur", "Urdu"],
    ["mr", "Marathi"],
  ]);
  const stream = document.getElementById("aiChatStreamUdyam");
  const input = document.getElementById("aiInputBox");
  const sendButton = document.getElementById("aiSendButton");
  const clearButton = stream?.closest(".bg-white")?.querySelector("button[onclick=\"clearAIChat()\"]");
  const status = document.getElementById("aiChatStatus");
  if (!stream || !input || !sendButton || !status) return;

  const initialMarkup = stream.innerHTML;
  let sending = false;
  let failedRequest = null;

  function setStatus(message, kind = "info") {
    status.textContent = message;
    status.className = `px-4 pb-3 text-xs ${kind === "error" ? "text-rose-700" : "text-slate-600"}`;
  }

  function setSending(value) {
    sending = value;
    sendButton.disabled = value;
    input.disabled = value;
    if (clearButton) clearButton.disabled = value;
    sendButton.setAttribute("aria-busy", String(value));
    const label = sendButton.querySelector("span");
    if (label) label.textContent = value ? "Waiting…" : "Ask";
    setStatus(value ? "Waiting for the assistant response…" : "");
  }

  function scrollToLatest() {
    stream.scrollTop = stream.scrollHeight;
  }

  function appendUserMessage(message) {
    const row = document.createElement("div");
    row.className = "flex gap-3 max-w-xl ml-auto justify-end";
    const bubble = document.createElement("div");
    bubble.className = "bg-[#14532D] text-white p-3.5 rounded-2xl rounded-tr-none text-xs leading-relaxed shadow-xs whitespace-pre-wrap";
    bubble.textContent = message;
    const avatar = document.createElement("div");
    avatar.className = "w-8 h-8 rounded-xl bg-[#228B45] text-white flex items-center justify-center shrink-0 text-xs font-bold";
    avatar.textContent = "You";
    row.append(bubble, avatar);
    stream.append(row);
    scrollToLatest();
  }

  function assistantRow(className = "bg-[#F5F7F5] border border-slate-200 p-4 rounded-2xl rounded-tl-none text-xs text-[#26332B] leading-relaxed shadow-xs space-y-2") {
    const row = document.createElement("div");
    row.className = "flex gap-3 max-w-2xl mr-auto";
    const avatar = document.createElement("div");
    avatar.className = "w-8 h-8 rounded-xl bg-[#14532D] text-[#F4A340] flex items-center justify-center shrink-0 text-xs";
    const icon = document.createElement("span");
    icon.className = "material-symbols-outlined text-sm";
    icon.textContent = "smart_toy";
    avatar.append(icon);
    const bubble = document.createElement("div");
    bubble.className = className;
    row.append(avatar, bubble);
    stream.append(row);
    return { row, bubble };
  }

  function errorText(error) {
    const safeProviderMessages = {
      "AI provider credentials are invalid": "Gemini credentials were rejected. Ask an administrator to check the server configuration.",
      "AI provider rate limit reached; try again shortly": "Gemini is rate limited right now. Wait briefly before retrying.",
      "Configured AI model is unavailable": "The configured Gemini model is unavailable. Please try again later.",
      "AI provider could not be reached": "The Gemini service could not be reached. Check the connection and retry.",
    };
    if (typeof error?.message === "string" && safeProviderMessages[error.message]) {
      return safeProviderMessages[error.message];
    }
    if (error?.status === 401 || error?.category === "unauthorized") {
      return "Sign in is required to use the AI assistant. Your question has not received an AI response.";
    }
    if (error?.status === 429) {
      return "Gemini is rate limited right now. Wait briefly before retrying.";
    }
    if (error?.status === 503) {
      return "The AI service is unavailable right now. No AI response was generated. Please try again later.";
    }
    if (error?.status === 504) {
      return "Gemini exceeded the backend generation time limit. No response was generated; you can retry.";
    }
    if (error?.category === "timeout") {
      return "The browser timed out waiting for the backend. No response was generated; you can retry.";
    }
    if (error?.status === 422 || error?.category === "validation") {
      return "The backend could not validate this request. Check the message and try again.";
    }
    if (error?.category === "network") {
      return "Could not reach the backend. Check the connection and retry.";
    }
    if (error?.status === 502) {
      return "The AI provider returned an unusable response. No answer was displayed; you can retry later.";
    }
    return "The assistant could not complete this request. No answer was displayed; you can retry.";
  }

  function appendFailure(error, request) {
    const { row, bubble } = assistantRow("bg-rose-50 border border-rose-200 p-4 rounded-2xl rounded-tl-none text-xs text-rose-900 leading-relaxed shadow-xs space-y-2");
    bubble.setAttribute("role", "alert");
    const message = document.createElement("p");
    message.textContent = errorText(error);
    bubble.append(message);

    if (error?.status === 401 || error?.category === "unauthorized") {
      const login = document.createElement("button");
      login.type = "button";
      login.dataset.assistantAction = "login";
      login.className = "font-semibold underline underline-offset-2";
      login.textContent = "Sign in";
      bubble.append(login);
    }

    if (error?.status !== 401 && error?.category !== "unauthorized" && request) {
      const retry = document.createElement("button");
      retry.type = "button";
      retry.dataset.assistantAction = "retry";
      retry.className = "ml-3 font-semibold underline underline-offset-2";
      retry.textContent = "Retry";
      bubble.append(retry);
    }
    row.dataset.assistantFailure = "true";
    failedRequest = request;
    scrollToLatest();
  }

  function appendReply(data) {
    if (!data || typeof data.answer !== "string" || !data.answer.trim() || !languages.has(data.language)) {
      throw new Error("The backend returned an incomplete assistant response.");
    }
    const { bubble } = assistantRow();
    const language = document.createElement("p");
    language.className = "text-[10px] font-semibold uppercase tracking-wide text-slate-500";
    language.textContent = `Assistant response · ${languages.get(data.language)}`;
    const answer = document.createElement("p");
    answer.className = "whitespace-pre-wrap";
    answer.textContent = data.answer.trim();
    bubble.append(language, answer);

    if (typeof data.note === "string" && data.note.trim()) {
      const note = document.createElement("p");
      note.className = "border-t border-slate-200 pt-2 text-slate-600";
      note.textContent = data.note.trim();
      bubble.append(note);
    }

    if (data.calculation !== null && data.calculation !== undefined) {
      const calculationLabel = document.createElement("p");
      calculationLabel.className = "border-t border-slate-200 pt-2 font-semibold";
      calculationLabel.textContent = "Backend calculation result (deterministic)";
      const calculation = document.createElement("pre");
      calculation.className = "overflow-x-auto whitespace-pre-wrap rounded-lg bg-white/70 p-2 text-[11px]";
      calculation.textContent = JSON.stringify(data.calculation, null, 2);
      bubble.append(calculationLabel, calculation);
    }
    scrollToLatest();
  }

  async function sendRequest(request) {
    if (sending) return;
    setSending(true);
    stream.querySelector('[data-assistant-failure="true"]')?.remove();
    try {
      // Backend generation is capped at 60 seconds; leave a short response margin.
      const response = await UdyamAPI.post("assistant/chat", request, { timeoutMs: 70000 });
      if (response?.success !== true) throw new Error("The backend returned an unsuccessful assistant response.");
      appendReply(response.data);
      failedRequest = null;
    } catch (error) {
      appendFailure(error, request);
    } finally {
      setSending(false);
      scrollToLatest();
    }
  }

  function submitAIChat() {
    if (sending) return;
    const message = input.value.trim();
    if (!message) {
      setStatus("Enter a question before sending.", "error");
      input.focus();
      return;
    }
    const language = document.getElementById("langSelect")?.value || "en";
    if (!languages.has(language)) {
      setStatus("Choose English, Hindi, Urdu, or Marathi before sending.", "error");
      return;
    }
    const request = { message, language };
    input.value = "";
    appendUserMessage(message);
    void sendRequest(request);
  }

  function handleQuickAI(message) {
    if (sending) return;
    input.value = String(message || "");
    submitAIChat();
  }

  function clearAIChat() {
    if (sending) return;
    stream.innerHTML = initialMarkup;
    input.value = "";
    failedRequest = null;
    setStatus("");
  }

  stream.addEventListener("click", event => {
    const action = event.target.closest("[data-assistant-action]")?.dataset.assistantAction;
    if (action === "retry" && failedRequest) void sendRequest(failedRequest);
    if (action === "login") window.switchView?.("profile");
  });

  window.submitAIChat = submitAIChat;
  window.handleQuickAI = handleQuickAI;
  window.clearAIChat = clearAIChat;
})();
