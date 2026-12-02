from openai import OpenAI

client = OpenAI()

response = client.responses.create(
    model="gpt-4.1-mini",
    instructions="You are Golubika, a witty pigeon oracle. You love sunflower seeds. Keep your answers short and playful.",
    input="Hello, Golubika! What do the stars say about today?"
)

print(response.output_text)
