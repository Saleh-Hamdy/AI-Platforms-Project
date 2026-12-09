// Calls GET /health and POST /chat on window.API_URL (see config.js).
const API = window.API_URL.replace(/\/+$/, "");
// CPU inference is slow, so wait generously before giving up.
const TIMEOUT_MS = 10 * 60 * 1000;
const $ = (id) => document.getElementById(id);

function show(id, text) {
  $(id).textContent = text;
  $(id).hidden = false;
}

function describeError(status, body) {
  if (status === 422 && Array.isArray(body?.detail)) {
    const problems = body.detail.map((d) => `${d.loc.at(-1)}: ${d.msg}`).join("; ");
    return `The API rejected the request (422). ${problems}`;
  }
  return `The API returned an error (${status}). ${body?.detail ?? ""}`.trim();
}

async function checkHealth() {
  try {
    const response = await fetch(`${API}/health`, { signal: AbortSignal.timeout(15000) });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const info = await response.json();
    $("health").textContent = `API ready: ${info.model} (${info.quantization})`;
  } catch {
    $("health").textContent = `API not reachable at ${API}. Start it, make port 8000 public, and check config.js.`;
  }
}

async function ask(event) {
  event.preventDefault();
  const question = $("question").value.trim();
  $("error").hidden = true;
  $("result").hidden = true;
  if (!question) {
    show("error", "Type a question first.");
    return;
  }

  $("send").disabled = true;
  const started = Date.now();
  show("waiting", "Generating on CPU… 0 s");
  const timer = setInterval(() => {
    $("waiting").textContent = `Generating on CPU… ${Math.round((Date.now() - started) / 1000)} s`;
  }, 1000);

  try {
    const response = await fetch(`${API}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question,
        max_new_tokens: Number($("tokens").value),
        temperature: Number($("temperature").value),
      }),
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
    const body = await response.json().catch(() => null);
    if (!response.ok) {
      show("error", describeError(response.status, body));
    } else if (typeof body?.answer !== "string") {
      show("error", "The API sent a response without an answer. Check that API_URL points to this project's API.");
    } else {
      $("asked").textContent = question;
      $("answer").textContent = body.answer;
      $("latency").textContent = `latency_ms: ${body.latency_ms}`;
      $("result").hidden = false;
    }
  } catch (error) {
    show("error", error.name === "TimeoutError"
      ? "The API took too long to answer. Try a smaller max_new_tokens."
      : `Could not reach the API at ${API}. Check that it is running and port 8000 is public.`);
  } finally {
    clearInterval(timer);
    $("waiting").hidden = true;
    $("send").disabled = false;
  }
}

$("temperature").addEventListener("input", (e) => {
  $("temperatureValue").textContent = Number(e.target.value).toFixed(1);
});
$("form").addEventListener("submit", ask);
checkHealth();
