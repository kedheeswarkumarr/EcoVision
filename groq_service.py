import os,json
def make_recommendations(summary):
    key=os.getenv("GROQ_API_KEY")
    if not key:raise RuntimeError("Groq API key is not configured")
    from groq import Groq
    client=Groq(api_key=key)
    result=client.chat.completions.create(
        model=os.getenv("GROQ_MODEL","llama-3.3-70b-versatile"),
        messages=[
          {"role":"system","content":"You are a practical, supportive sustainability coach. Based only on the provided category totals, return exactly 4 concise actionable recommendations as a JSON array of strings. Do not calculate or claim precise emissions savings. Avoid judgment."},
          {"role":"user","content":"Estimated category totals in kg CO2e: "+json.dumps(summary)}
        ],temperature=0.4,max_tokens=350)
    content=result.choices[0].message.content.strip()
    try:
        parsed=json.loads(content)
        if isinstance(parsed,list):return [str(x) for x in parsed[:4]]
    except json.JSONDecodeError:pass
    return [line.strip("- •0123456789. ") for line in content.splitlines() if line.strip()][:4]
