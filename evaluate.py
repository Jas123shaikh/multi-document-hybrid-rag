from agno.eval.accuracy import AccuracyEval
from main import agent

evaluation = AccuracyEval(
    model=agent.model,
    agent=agent,
    input= "What are Shaikh Nilofer Ibrahim's skills?",
    expected_output= " Phone etiquette, Customer service, Data entry, Record keeping, Scheduling, Easily adapt any work condition.",
    num_iterations=1
)

evaluation.run(print_results=True)