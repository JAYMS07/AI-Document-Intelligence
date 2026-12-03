
from app.services.llm import gemini_service


print("\n========== KNOWBASE GEMINI TEST ==========")

context = """
The applicant knows JavaScript, C++, and C.

The applicant has experience with:
HTML, CSS, Tailwind CSS, React.js,
Node.js, Express.js, MongoDB, and Mongoose.

The applicant has also worked with SQL,
DBMS, REST APIs, and MongoDB indexing.
"""

question = (
    "Which programming languages and database "
    "technologies does the applicant know?"
)

system_prompt = """
You are KnowBase, an enterprise document assistant.

Answer using only the supplied document context.

Do not invent information.
If the answer is not supported by the context,
say that sufficient information was not found.
"""

print("\nSending question to Gemini...")

answer = gemini_service.generate_response(
    question=question,
    context=context,
    system_prompt=system_prompt
)

print("\n========== GEMINI ANSWER ==========")
print(answer)

print("\nGemini test completed successfully!")
