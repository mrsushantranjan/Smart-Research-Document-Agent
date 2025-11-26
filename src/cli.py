import sys
from agent import ResearchAgent, SummarizerAgent, InsightAgent, DocumentAgent
from memory import store
from exporter import export_pdf

def main():
    # Require topic input
    if len(sys.argv) < 2:
        print("Usage: python cli.py \"Your topic here\"")
        return

    topic = " ".join(sys.argv[1:])
    print(f"\n🔎 Researching topic: {topic}")

    # Initialize agents
    r = ResearchAgent()
    s = SummarizerAgent()
    i = InsightAgent()
    d = DocumentAgent()

    # Execute pipeline
    research = r.search(topic)
    print("✓ Web data collected")

    summary = s.summarize(research)
    print("✓ Summary generated")

    insights = i.extract(research)
    print("✓ Key insights extracted")

    final_doc = d.generate(topic, summary, insights)

    # Save memory
    store(topic, summary, insights)

    # Export PDF
    export_pdf("output.pdf", final_doc)
    print("📄 PDF exported: output.pdf")

    # Print on screen
    print("\n========== FINAL DOCUMENT ==========\n")
    print(final_doc)

if __name__ == "__main__":
    main()
