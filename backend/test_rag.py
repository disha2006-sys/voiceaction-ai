from rag_service import create_policy_database, ask_policy

create_policy_database()

print("\nCompany Policy AI is Ready!")

question = input("\nAsk your company policy question: ")

answer = ask_policy(question)

print("\nAI Answer:", answer)