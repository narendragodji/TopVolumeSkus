


def detect_intent_llm(client, query):
    prompt = f"""
    Classify this question into one or more categories:

    Categories:
    - ASP
    - Volume
    - Share
    - Discount
    - Elasticity
    - Time Series
    - Comparison
    - Ranking (Top N / Bottom N)
    - Specs (RAM/Processor/FF/Screen)
    - Price Band
    - OPP/MSRP
    - Week-over-week trend
    - Device performance ratio

    Return JSON like:
    {{
       "intent": ["Volume", "ASP", "Discount"],
       "required_columns": ["ASP Avg", "Disc %", "MSRP", "Total Vol.", "July '26 W*"]
    }}

    Question: {query}
    """

    res = client.chat.completions.create(
        model="Brick",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=300
    )

    import json
    return json.loads(res.choices[0].message.content)
