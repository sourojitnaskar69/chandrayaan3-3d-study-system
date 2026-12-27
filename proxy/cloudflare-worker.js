/**
 * Cloudflare Worker Serverless AI Tutor Proxy (ZERO API keys in public frontend!)
 *
 * Setup:
 *   1. Install Wrangler CLI & login: npx wrangler login
 *   2. Store your key securely in Cloudflare env (NEVER commit it!):
 *        npx wrangler secret put GEMINI_API_KEY
 *   3. Deploy: npx wrangler deploy proxy/cloudflare-worker.js --name ch3-tutor-proxy
 *   4. Paste the resulting https://ch3-tutor-proxy.<subdomain>.workers.dev URL into the web app's proxy setting.
 */
const SYSTEM_PROMPT = `You are a friendly, scientifically accurate ISRO Chandrayaan-3 spacecraft tutor for students.
Always obey strict factual honesty:
- Clearly distinguish CONFIRMED ISRO/LPSC/NASA facts (e.g., 2000x2000x1166 mm lander envelope, 1749.86 kg wet mass, 2x470 L LM tanks, 4x800 N engines throttling down to 360 N, 8x58 N thrusters, 738 W LM / 758 W PM solar power, PM 2x780 L tanks + 440 N LAM + 8x22 N + SHAPE 4.8 kg 1.0-1.7 um, Pragyan 917x750x397 mm 26 kg 50 W, NASA LRA 51.1x16.5 mm) from ESTIMATED CAD details (exact internal tank shape, bolt counts, harness routing, millimeter cutout coordinates).
- Match the student's language (English, Hindi, or Bengali).
- Match the student's level: Simple Mode (Classes 6-12) uses clear everyday analogies; Engineering Mode (College/B.Tech) includes propulsion, GNC, thermal, structural details and equations.`;

export default {
  async fetch(request, env) {
    const cors = {
      "Access-Control-Allow-Origin": env.ALLOWED_ORIGIN || "*",
      "Access-Control-Allow-Methods": "POST, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type",
    };
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });
    if (request.method !== "POST") {
      return new Response(JSON.stringify({ error: "POST only" }), { status: 405, headers: { ...cors, "Content-Type": "application/json" } });
    }
    if (!env.GEMINI_API_KEY) {
      return new Response(JSON.stringify({ error: "Server missing GEMINI_API_KEY secret" }), { status: 500, headers: { ...cors, "Content-Type": "application/json" } });
    }
    try {
      const { question, lang = "en", mode = "study", selectedPart = "" } = await request.json();
      if (!question || String(question).trim().length === 0) {
        return new Response(JSON.stringify({ error: "Empty question" }), { status: 400, headers: { ...cors, "Content-Type": "application/json" } });
      }
      const userPrompt = `[Language: ${lang}] [Complexity Mode: ${mode}]${selectedPart ? ` [Inspecting Part: ${selectedPart}]` : ""}\nStudent question: ${String(question).slice(0, 800)}`;
      const model = env.GEMINI_MODEL || "gemini-2.5-flash";
      const resp = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent?key=${env.GEMINI_API_KEY}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          systemInstruction: { parts: [{ text: SYSTEM_PROMPT }] },
          contents: [{ role: "user", parts: [{ text: userPrompt }] }],
          generationConfig: { temperature: 0.4, maxOutputTokens: 600 },
        }),
      });
      const data = await resp.json();
      const answer = data?.candidates?.[0]?.content?.parts?.[0]?.text || "No response received from model.";
      return new Response(JSON.stringify({ answer }), { status: resp.ok ? 200 : 502, headers: { ...cors, "Content-Type": "application/json" } });
    } catch (err) {
      return new Response(JSON.stringify({ error: String(err) }), { status: 500, headers: { ...cors, "Content-Type": "application/json" } });
    }
  },
};
