from flask import Flask, render_template

app = Flask(__name__)

@app.route('/')
def home():
    return """
    <h1>Local Business Promotion Portal</h1>
    <p>Welcome to our Local Business Portal!</p>
    <p>Discover local businesses, products and offers.</p>
    """

if __name__ == '__main__':
    app.run(debug=True)