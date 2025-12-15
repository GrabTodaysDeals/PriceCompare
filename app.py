from flask import Flask, request, jsonify
from flask_cors import CORS
from serpapi import GoogleSearch

app = Flask(__name__)
CORS(app)

# ---------------------------------------------------------
# PASTE YOUR API KEY HERE
# ---------------------------------------------------------
API_KEY = "b4235dfb5dc47d2e160f55f70dc1206a35243bce7da74f93cea3b192be1f268e" 

@app.route('/api/search', methods=['GET'])
def search_prices():
    query = request.args.get('q')
    if not query:
        return jsonify([])

    print(f"Searching for: {query}")

    try:
        params = {
            "engine": "google_shopping",
            "q": query,
            "api_key": API_KEY,
            "google_domain": "google.co.in",
            "gl": "in",
            "hl": "en",
            "currency": "INR",
        }

        search = GoogleSearch(params)
        results = search.get_dict()
        shopping_results = results.get("shopping_results", [])
        
        formatted_results = []
        
        for item in shopping_results:
            # --- LINK FIXING LOGIC ---
            # 1. Try to get the direct link
            product_link = item.get("link")
            
            # 2. If 'link' is missing, check if there is a 'product_link' (Google Comparison Page)
            if not product_link:
                product_link = item.get("product_link")

            # 3. If both are missing, create a manual Google Search link so the button always works
            if not product_link:
                product_title = item.get("title", query)
                product_link = f"https://www.google.com/search?q={product_title}&tbm=shop"

            # Create the product object
            product = {
                "store": item.get("source", "Online Store"),
                "title": item.get("title", "No Title"),
                "price": item.get("price", "Check Price"),
                "link": product_link,  # Use our fixed link
                "image": item.get("thumbnail", "")
            }
            
            formatted_results.append(product)

        return jsonify(formatted_results)

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)