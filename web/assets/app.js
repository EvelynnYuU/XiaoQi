const API_CHAT_ENDPOINT = "/api/chat";

const logStream = document.getElementById("log-stream");
const clearBtn = document.getElementById("clear-log");
const sendBtn = document.getElementById("send-btn");
const voiceBtn = document.getElementById("voice-btn");
const pauseBtn = document.getElementById("pause-btn");
const userInput = document.getElementById("user-input");
const chatMessages = document.getElementById("chat-messages");

let isSending = false;
let activeSession = null;
let eventSource = null;
const canSpeak = typeof window !== "undefined" && "speechSynthesis" in window && "SpeechSynthesisUtterance" in window;

const addLog = (text, type = "system") => {
  const div = document.createElement("div");
  div.className = `log-line log-${type}`;
  div.textContent = `[${new Date().toLocaleTimeString()}] ${text}`;
  logStream.appendChild(div);
  logStream.scrollTop = logStream.scrollHeight;
};

const removeChatPlaceholder = () => {
  const placeholder = chatMessages?.querySelector?.(".chat-placeholder");
  placeholder?.remove();
};

const appendChatMessage = (role, text) => {
  if (!chatMessages) return;
  removeChatPlaceholder();
  const wrapper = document.createElement("div");
  wrapper.className = `chat-message ${role}`;

  const label = document.createElement("span");
  label.className = "chat-role";
  if (role === "user") label.textContent = "You";
  else if (role === "agent") label.textContent = "Agent";
  else label.textContent = "System";

  const body = document.createElement("p");
  body.className = "chat-text";
  body.textContent = text;

  wrapper.append(label, body);
  chatMessages.appendChild(wrapper);
  chatMessages.scrollTop = chatMessages.scrollHeight;
};

const setSendingState = (state) => {
  isSending = state;
  if (sendBtn) {
    sendBtn.disabled = state;
    sendBtn.textContent = state ? "发送中..." : "发送";
  }
  if (pauseBtn) {
    pauseBtn.disabled = !state;
  }
};

const closeStream = () => {
  if (eventSource) {
    eventSource.close();
    eventSource = null;
  }
  activeSession = null;
  setSendingState(false);
};

clearBtn?.addEventListener("click", () => {
  logStream.innerHTML = "";
});

const handleStreamMessage = (event) => {
  let payload;
  try {
    payload = JSON.parse(event.data);
  } catch (err) {
    console.error("无法解析 SSE 数据", err);
    return;
  }

  const { type, payload: value } = payload;
  if (type === "log") {
    addLog(value, "agent");
  } else if (type === "final") {
    appendChatMessage("agent", value || "(空响应)");
    addLog(`Agent> ${value}`, "final");
    if (canSpeak && value) {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(value);
      utterance.lang = "zh-CN";
      window.speechSynthesis.speak(utterance);
    }
    closeStream();
  } else if (type === "error") {
    appendChatMessage("system", value || "执行出错");
    addLog(`执行出错：${value}`, "error");
    closeStream();
  }
};

const openStream = (sessionId) => {
  if (!window.EventSource) {
    addLog("当前浏览器不支持 SSE，无法实时显示日志。", "error");
    setSendingState(false);
    return;
  }

  activeSession = sessionId;
  eventSource = new EventSource(`/api/stream/${sessionId}`);
  eventSource.onmessage = handleStreamMessage;
  eventSource.onerror = () => {
    addLog("日志流连接中断。", "error");
    appendChatMessage("system", "日志流连接已断开。");
    closeStream();
  };
};

const sendMessage = async () => {
  const message = userInput.value.trim();
  if (!message) {
    userInput.focus();
    return;
  }
  if (isSending) {
    addLog("已有任务在执行，请稍候或暂停后再试。", "system");
    return;
  }

  appendChatMessage("user", message);
  addLog(`You> ${message}`, "user");
  userInput.value = "";

  setSendingState(true);
  try {
    const response = await fetch(API_CHAT_ENDPOINT, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ prompt: message }),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data?.detail || "服务器返回错误");
    }

    addLog("会话已创建，等待日志...", "system");
    appendChatMessage("system", "会话已创建，正在执行...");
    openStream(data.session_id);
  } catch (error) {
    addLog(`请求失败：${error.message}`, "error");
    appendChatMessage("system", `请求失败：${error.message}`);
    setSendingState(false);
  }
};

sendBtn?.addEventListener("click", sendMessage);
userInput?.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && (event.metaKey || event.ctrlKey)) {
    event.preventDefault();
    sendMessage();
  }
});

const pauseSession = async () => {
  if (!activeSession) {
    addLog("当前没有运行中的会话。", "system");
    appendChatMessage("system", "暂无运行中的会话可暂停。");
    return;
  }
  try {
    const response = await fetch(`/api/session/${activeSession}`, {
      method: "DELETE",
    });
    if (!response.ok) {
      throw new Error("暂停请求失败");
    }
    addLog("已请求暂停当前会话。", "system");
    appendChatMessage("system", "已请求暂停当前会话，等待终止...");
  } catch (error) {
    addLog(`暂停失败：${error.message}`, "error");
    appendChatMessage("system", `暂停失败：${error.message}`);
  }
};

pauseBtn?.addEventListener("click", pauseSession);

const supportsSpeech = "webkitSpeechRecognition" in window || "SpeechRecognition" in window;
if (!supportsSpeech) {
  voiceBtn.disabled = true;
  voiceBtn.title = "当前浏览器不支持 Web Speech API";
}

if (pauseBtn) {
  pauseBtn.disabled = true;
}

voiceBtn?.addEventListener("click", () => {
  if (!supportsSpeech) {
    return;
  }

  if (isSending) {
    addLog("已有任务在执行，请先暂停或等待完成。", "system");
    return;
  }

  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  const recognition = new SpeechRecognition();
  recognition.lang = "zh-CN";
  recognition.interimResults = false;
  recognition.maxAlternatives = 1;

  addLog("语音识别开始……", "system");
  recognition.start();

  recognition.onresult = (event) => {
    const transcript = event.results[0][0].transcript;
    userInput.value = transcript;
    addLog(`语音转文字：${transcript}`, "system");
    sendMessage();
  };

  recognition.onerror = (event) => {
    addLog(`语音识别出错：${event.error}`, "error");
    appendChatMessage("system", `语音识别出错：${event.error}`);
  };

  recognition.onend = () => {
    addLog("语音识别结束", "system");
  };
});

addLog("Web 控制台已加载，可直接发送指令，实时返回日志。", "system");
appendChatMessage("system", "欢迎使用 Ming的AI Agent工作流，对话区将展示用户指令与 Agent 回复。");
