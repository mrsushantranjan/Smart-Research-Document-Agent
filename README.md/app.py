from flask import Flask, render_template, request
from src.agent import ResearchAgent, SummarizerAgent, InsightAgent, DocumentAgent
from src.exporter import export_pdf
from src.memory import store

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def home():
    final_doc = None

    if request.method == "POST":
        topic = request.form.get("topic")

        r = ResearchAgent()
        s = SummarizerAgent()
        i = InsightAgent()
        d = DocumentAgent()

        research = r.search(topic)
        summary = s.summarize(research)
        insights = i.extract(research)
        final_doc = d.generate(topic, summary, insights)

        export_pdf("output.pdf", final_doc)
        store(topic, summary, insights)

    return render_template("index.html", output=final_doc)

if __name__ == "__main__":
    app.run(debug=True)
