
from dotenv import load_dotenv
from app.engines.llm_engine import evaluate_with_llm

load_dotenv()

result = evaluate_with_llm(
    "Our investment guarantees you a profit."
)

if result is None:
    print("Gemini API test failed. Check API key, model and quota.")
else:
    print("Gemini API connection successful!")
    print("Evaluation:", result)
