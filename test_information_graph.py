
from app.agents.graph import smart_city_graph

questions = [
    "Which department handles water leakage complaints?",
    "Which department handles electricity problems?",
    "Which department handles potholes?",
    "Who handles garbage collection?",
    "Which department provides bus schedule information?",
    "Which department handles civic certificates?"
]

for question in questions:

    print("\n" + "=" * 60)
    print("User:", question)

    result = smart_city_graph.invoke({
        "user_message": question
    })

    print("Agent:", result["intent"])
    print("Response:", result["response"])
