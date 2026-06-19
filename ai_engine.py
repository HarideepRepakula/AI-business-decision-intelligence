import ollama
from analytics import get_intelligence_report, get_churn_risk_data, get_top_performing_products

def generate_master_strategy():
    data = get_intelligence_report()
    churn_count = get_churn_risk_data()
    top_products = get_top_performing_products()
    
    prompt = f"""
    Act as a Chief Strategy Officer (CSO). 
    
    BUSINESS DATA:
    - Current Revenue: ${data['revenue']} ({data['pct_change']}% change)
    - Customers at Risk: {churn_count}
    - Top Sellers: {", ".join(top_products['category'].tolist()[:3])}
    - Failing Categories: {", ".join(data['trouble_categories'])}
    
    TASKS:
    1. EXECUTIVE SUMMARY: Explain the current state in 3 sentences.
    2. REVENUE DOUBLING PLAN: How to reach ${data['revenue'] * 2} using our Top Sellers.
    3. RISK & PRECAUTIONS: Immediate steps to stop losses in {data['trouble_categories']}.
    4. NEW TRENDS: Suggest 2 new products based on 2026 retail trends.

    Format the output with clear headers and bullet points.
    """
    
    try:
        response = ollama.generate(model='llama3.2:1b', prompt=prompt)
        return response['response']
    except Exception as e:
        return f"Error connecting to Ollama: {str(e)}. Make sure Ollama is running!"

def translate_to_sql(user_question):
    """Bulletproof NL2SQL with explicit table mapping"""
    
    schema_map = """
    TABLES & COLUMNS:
    1. products: [product_id, product_category_name]
    2. order_items: [order_id, product_id, price, freight_value]
    3. orders: [order_id, customer_id, order_status, order_purchase_timestamp]
    4. customers: [customer_id, customer_city, customer_state]
    5. product_category_name_translation: [product_category_name, product_category_name_english]

    CRITICAL JOIN RULES:
    - To get Category Names: JOIN products ON product_id, then JOIN product_category_name_translation ON product_category_name.
    - To get Sales: SUM(price) from order_items.
    - Column 'product_category_name_english' is ONLY in product_category_name_translation.

    STRATEGY FOR VAGUE QUESTIONS:
    If the user asks 'How to increase sales' or 'Why are sales down', run this SQL:
    SELECT t.product_category_name_english, SUM(oi.price) as revenue FROM order_items oi JOIN products p ON oi.product_id = p.product_id JOIN product_category_name_translation t ON p.product_category_name = t.product_category_name GROUP BY 1 ORDER BY 2 DESC;
    """

    prompt = f"{schema_map}\nUser Question: {user_question}\nSQL (Return ONLY the code):"
    
    try:
        response = ollama.generate(model='llama3.2:1b', prompt=prompt)
        sql = response['response'].strip().replace('```sql', '').replace('```', '').split(';')[0].strip()
        
        # Remove LIMIT if present
        if "LIMIT" in sql.upper():
            sql = sql[:sql.upper().rfind("LIMIT")].strip()
        
        return sql if sql.upper().startswith('SELECT') else "SELECT 'Invalid query' as error"
    except Exception as e:
        return f"Error: {str(e)}"

def analyze_sentiment(reviews, category):
    """Summarizes why customers are unhappy based on reviews"""
    if not reviews:
        return "No reviews found for this category."
    
    text_reviews = "\n- ".join(reviews)
    prompt = f"The following are customer reviews for the category '{category}':\n{text_reviews}\nSummarize the top 3 complaints in bullet points."
    try:
        response = ollama.generate(model='llama3.2:1b', prompt=prompt)
        return response['response']
    except Exception as e:
        return f"Error analyzing sentiment: {str(e)}"

def interpret_data_results(user_question, result_df):
    """Turns the SQL results into a Growth Strategy"""
    if isinstance(result_df, str):
        return result_df
    
    if result_df.empty:
        return "I found the data you asked for, but the result was empty. Perhaps try a different date range?"

    data_str = result_df.to_string(index=False)
    
    prompt = f"""
    The user asked: "{user_question}"
    Based on this data from the database:
    {data_str}
    
    Please provide:
    1. Analysis: What do these numbers tell us about the current situation?
    2. Action Plan: Give 3 specific steps to increase sales or fix the problem.
    3. Opportunity: Which specific category should we focus on?
    """
    
    try:
        response = ollama.generate(model='llama3.2:1b', prompt=prompt)
        return response['response']
    except Exception as e:
        return f"Error generating explanation: {str(e)}"

if __name__ == "__main__":
    # Test the AI reasoning
    insight = generate_business_strategy()
    print("\n--- AI GENERATED BUSINESS INSIGHT ---")
    print(insight)
