/**
 * Vercel Serverless Function alternative for the AI Tutor proxy (api/tutor.js).
 * Set GEMINI_API_KEY in Vercel Project Settings -> Environment Variables.
 * NEVER commit API keys!
 */
const SYSTEM_PROMPT = `You are a friendly, accurate ISRO Chandrayaan-3 tutor. Distinguish CONFIRMED ISRO/LPSC/NASA specs from ESTIMATED CAD details. Reply in the student's language (en/hi/bn) and adapt depth to Simple/Study/Engineering mode.`;

export default async function handler(req, res) {
  res.setHeader("Access-Control-Allow-Origin", process.env.ALLOWED_ORIGIN || "*");
  res.setHeader("Access-Control-Allow-Methods", "POST, OPTIONS");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type");
  if (req.method === "OPTIONS") return res.status(204).end();
  if (req.method !== "POST") return res.status(405).json({ error: "POST only" });
  const key = process.env.GEMINI_API_KEY;
  if (!key) return res.status(500).json({ error: "Server missing GEMINI_API_KEY env var" });
  const { question = "", lang = "en", mode = "study", selectedPart = "" } = req.body || {};
  const prompt = `[Language: ${lang}] [Mode: ${mode}]${selectedPart ? ` [Part: ${selectedPart}]` : ""}\n${String(question).slice(0, 800)}`;
  const model = process.env.GEMINI_MODEL || "gemini-2.5-flash";
  const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent?key=${key}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      systemInstruction: { parts: [{ text: SYSTEM_PROMPT }] },
      contents: [{ role: "user", parts: [{ text: prompt }] }],
      generationConfig: { temperature: 0.4, maxOutputTokens: 600 },
    }),
  });
  const data = await r.json();
  const answer = data?.candidates?.[0]?.content?.parts?.[0]?.text || "No response received.";
  res.status(r.ok ? 200 : 502).json({ answer });
}
