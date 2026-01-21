import os
import openai
from typing import List, Dict
import asyncio

class LLMClient:
    def __init__(self, api_key: str = None, model: str = "gpt-3.5-turbo"):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if self.api_key:
            openai.api_key = self.api_key
        self.model = model

    async def _chat(self, messages, temperature=0.2, max_tokens=512):
        if not self.api_key:
            raise RuntimeError("OPENAI_API_KEY is not set")
        # openai.ChatCompletion.create is blocking; run in threadpool
        loop = asyncio.get_event_loop()
        def call():
            return openai.ChatCompletion.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
        resp = await loop.run_in_executor(None, call)
        return resp["choices"][0]["message"]["content"].strip()

    async def generate_summary(self, resume_text: str, role: str = None, length: str = "short") -> str:
        prompt_role = f" for a {role}" if role else ""
        length_map = {"short": "1-2 sentences", "medium": "2-4 sentences", "long": "4-6 sentences"}
        messages = [
            {"role": "system", "content": "You are an assistant that creates concise professional resume summaries."},
            {"role": "user", "content": f"Write a {length_map.get(length,'1-2 sentences')} professional resume summary{prompt_role} based on the following resume text. Focus on strengths, key skills and measurable achievements. Output plain text.\n\nResume:\n{resume_text}"}
        ]
        return await self._chat(messages, temperature=0.2, max_tokens=300)

    async def tailor_bullets(self, resume_text: str, job_description: str, bullets: int = 6, tone: str = "professional") -> Dict:
        # Prompts: ask for keywords and tailored bullets, encourage quantification
        messages = [
            {"role": "system", "content": "You are an expert resume writer and ATS optimizer."},
            {"role": "user", "content":
                f"Given the resume text and the job description below, produce:\n"
                f"1) A short list (top 12) of ATS-relevant keywords/phrases to include.\n"
                f"2) {bullets} tailored resume bullets that match the job description and the candidate's experience. Use quantification when possible, start each bullet with a strong action verb, and keep each bullet concise (1 line). Use a {tone} tone.\n\n"
                f"Resume:\n{resume_text}\n\nJob Description:\n{job_description}\n\n"
                f"Return a JSON object with keys: keywords (array of strings) and bullets (array of strings)."
            }
        ]
        raw = await self._chat(messages, temperature=0.3, max_tokens=600)
        # Try to extract JSON if model returned JSON; otherwise do best-effort parsing.
        import json, re
        try:
            # find first { ... } block
            m = re.search(r'\{.*\}', raw, re.S)
            if m:
                obj = json.loads(m.group(0))
                return {"tailored_bullets": obj.get("bullets", []), "keywords": obj.get("keywords", [])}
        except Exception:
            pass
        # Fallback: naive split — assume sections labeled "Keywords:" and "Bullets:"
        keywords = []
        bullets_out = []
        if "keywords" in raw.lower():
            # simple extraction heuristics
            parts = re.split(r'(?i)keywords:|bullets:|resume:|job description:', raw)
            # find chunk containing keywords
            for part in parts:
                if len(part.strip())>0 and len(keywords)==0:
                    keywords = [k.strip("-• \t\n\r") for k in re.split(r'[,;\n]', part.strip()) if k.strip()][:12]
            # bullets
            bullets_out = [line.strip("-• \t\r") for line in raw.splitlines() if line.strip().startswith(("-", "•"))][:bullets]
        if not bullets_out:
            # fallback: create bullets by splitting by newline and taking the first `bullets` lines
            bullets_out = [b.strip() for b in raw.splitlines() if b.strip()][:bullets]
        return {"tailored_bullets": bullets_out, "keywords": keywords}