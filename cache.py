import os
from supabase import create_client, Client
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = "https://pjiicmmfalwnnmpkszfp.supabase.co"
SUPABASE_SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not SUPABASE_SECRET_KEY or not GEMINI_API_KEY:
    raise RuntimeError(
        "Set SUPABASE_SECRET_KEY and GEMINI_API_KEY environment variables "
        "before running this script."
    )

supabase: Client = create_client(SUPABASE_URL, SUPABASE_SECRET_KEY)
google_client = genai.Client(api_key=GEMINI_API_KEY)

dash = chr(45)
embedding_model = f"gemini{dash}embedding{dash}2"
chat_model = f"gemini{dash}3.5{dash}flash"


def ask_question(prompt: str):
    print(f"\nProcessing: '{prompt}'")

    embedding_response = google_client.models.embed_content(
        model=embedding_model,
        contents=prompt,
        config=types.EmbedContentConfig(output_dimensionality=768)
    )

    vector = embedding_response.embeddings[0].values

    cache_match = supabase.rpc('check_cache', {
        'query_embedding': vector,
        'max_distance': 0.1
    }).execute()

    if cache_match.data and len(cache_match.data) > 0:
        print("STATUS: CACHE HIT (Reusing cached response; generation request skipped)")
        print(f"Response: {cache_match.data[0]['response']}")
        return

    print("STATUS: CACHE MISS (Routing to Gemini...)")
    chat_response = google_client.models.generate_content(
        model=chat_model,
        contents=prompt
    )
    new_answer = chat_response.text
    print(f"Response: {new_answer}")

    supabase.table('semantic_cache').insert({
        'prompt': prompt,
        'response': new_answer,
        'embedding': vector
    }).execute()


ask_question("Explain quantum computing in one simple sentence.")
